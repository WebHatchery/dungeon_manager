//! Demo player: a keeper with the rival AI's abilities, for testing.
//!
//! The rival keeper cheats by design: it claims ground and places rooms
//! instantly and for free, conjures reinforcements, decides on a fixed beat and
//! raids on a cooldown that widens each time (`engine::rival_keeper_ai`). This
//! player gets the same toolkit on the player's side, plus a bonus that stands
//! in for the judgement a human brings: a faster beat, a bigger dig batch, a
//! bigger garrison. Its army is moved with the player's own attack and defend
//! markers, so the combat it triggers is the combat a human would trigger.
//!
//! Compare with `playtest_bot`, which plays by the human rules and is slow on
//! purpose. A mission this keeper loses is too hard even for a cheating player;
//! one it wins easily says little about a human.
//!
//! On demand only:
//! `cargo test demo_keeper -- --ignored --nocapture`
//! Optionally `DEMO_SCENARIOS=dark_beginnings,blood_and_iron`.

use crate::data::GameData;
use crate::engine::objectives;
use crate::engine::tile_types::{self, types as tt};
use crate::playtest_bot::{army_size, objective_target, Outcome};
use crate::state::entities::CreatureState;
use crate::state::faction::OwnerId;
use crate::state::game_state::GameState;
use crate::state::tile_state::{Ownership, TilePos};

const STEP: f32 = 0.1;
const MAX_SECONDS: f32 = 1500.0;
const DEFENSE_RADIUS: i32 = 7;

// The rival's numbers (`state::rival_keeper` defaults)...
const RIVAL_DECISION_INTERVAL: f32 = 10.0;
const RIVAL_DIG_BATCH: usize = 4;
const RIVAL_MIN_GARRISON: usize = 4;
const RIVAL_FIRST_ATTACK_DELAY: f32 = 180.0;
const RIVAL_ATTACK_COOLDOWN: f32 = 90.0;
const RIVAL_COOLDOWN_GROWTH: f32 = 1.25;
const RIVAL_ROOM_SIDE: usize = 3;

/// ...and the bonus on top of them, standing in for human play.
const BONUS: f32 = 1.5;
const GARRISON_GROWTH_SECONDS: f32 = 30.0;

const DESIRED_ROOMS: [&str; 4] = ["lair", "hatchery", "treasury", "training_hall"];
const PREFERRED_CREATURES: [&str; 2] = ["goblin", "orc"];

struct Keeper {
    next_decision: f32,
    next_attack: f32,
    attack_cooldown: f32,
    raiding: bool,
    raids: u32,
}

impl Keeper {
    fn new() -> Self {
        Self {
            next_decision: 1.0,
            next_attack: RIVAL_FIRST_ATTACK_DELAY / BONUS,
            attack_cooldown: RIVAL_ATTACK_COOLDOWN / BONUS,
            raiding: false,
            raids: 0,
        }
    }

    /// The rival's garrison, scaled by the bonus, then growing as a human's
    /// army does while the mission runs.
    fn garrison(elapsed: f32) -> usize {
        let base = (RIVAL_MIN_GARRISON as f32 * BONUS).round() as usize;
        base + (elapsed / GARRISON_GROWTH_SECONDS) as usize
    }

    fn dig_batch() -> usize {
        (RIVAL_DIG_BATCH as f32 * BONUS).round() as usize
    }

    fn decision_interval() -> f32 {
        RIVAL_DECISION_INTERVAL / BONUS
    }
}

pub fn play(game_data: &GameData, scenario: &str) -> Outcome {
    let mut state = GameState::new_for_scenario(game_data, scenario);
    state.tutorial.intro_dismissed = true;
    let mut keeper = Keeper::new();
    let target = objective_target(&state);

    while state.time_elapsed < MAX_SECONDS && !state.game_over {
        state.update(STEP, game_data);
        objectives::update_victory_and_defeat(&mut state, game_data);
        keeper.next_decision -= STEP;
        keeper.next_attack = (keeper.next_attack - STEP).max(0.0);
        if keeper.next_decision <= 0.0 {
            keeper.next_decision = Keeper::decision_interval();
            keeper.decide(&mut state, game_data, target);
            if (state.time_elapsed as u32) % 30 < Keeper::decision_interval() as u32 + 1 {
                eprintln!(
                    "  t={:.0} army={} heroes={} heart={:.0} raiding={} raids={}",
                    state.time_elapsed,
                    army_size(&state),
                    state.entities.heroes().count(),
                    state.dungeon_heart_health,
                    keeper.raiding,
                    keeper.raids
                );
            }
        }
    }

    let objectives_total = game_data
        .scenarios
        .get(scenario)
        .map(|scenario| scenario.objectives.len())
        .unwrap_or(0);
    Outcome {
        scenario: scenario.to_string(),
        seconds: state.time_elapsed,
        game_over: state.game_over,
        victory: state.victory,
        army: army_size(&state),
        objectives_done: state
            .scenario_runtime
            .as_ref()
            .map(|runtime| runtime.completed_objectives.len())
            .unwrap_or(0),
        objectives_total,
    }
}

impl Keeper {
    /// One beat, in the rival's priority order: defend, build or expand,
    /// reinforce, raid.
    fn decide(&mut self, state: &mut GameState, game_data: &GameData, target: Option<TilePos>) {
        // The rival drops everything to defend. This keeper keeps building
        // while it does: its own digging brings hostile units into range for
        // most of a mission, and a keeper that only defends never grows.
        let threat = nearest_threat(state);
        if let Some(threat) = threat {
            state.defend_marker = Some(threat);
        } else if !self.raiding {
            // Calm again: the army goes back to guarding the heart.
            state.defend_marker = state.find_dungeon_heart_position();
        }

        // The rival does one thing per beat. The bonus is a second: ground is
        // claimed every beat, and a conjured creature never waits on a room.
        let cooling_down = self.next_attack > 0.0;
        if let Some(room) = DESIRED_ROOMS.iter().find(|room| !owns_room(state, room)) {
            if !place_room(state, game_data, room) {
                dig_expansion(state, game_data, target, Keeper::dig_batch());
            }
        } else if cooling_down {
            dig_expansion(state, game_data, target, Keeper::dig_batch());
        }
        if army_size(state) < Keeper::garrison(state.time_elapsed) {
            spawn_reinforcement(state, game_data);
            return;
        }

        if self.raiding {
            // Recall the survivors once the raid has bled the army dry.
            if army_size(state) < Keeper::garrison(state.time_elapsed) / 2 {
                self.raiding = false;
                state.attack_marker = None;
            }
            return;
        }

        if threat.is_some()
            || cooling_down
            || DESIRED_ROOMS.iter().any(|room| !owns_room(state, room))
        {
            return;
        }

        if let Some(target) = target {
            state.attack_marker = Some(target);
            self.raiding = true;
            self.raids += 1;
            // Each raid widens the gap to the next, as it does for the rival.
            self.attack_cooldown = (self.attack_cooldown * RIVAL_COOLDOWN_GROWTH).min(600.0);
            self.next_attack = self.attack_cooldown;
        }
    }
}

fn owns_room(state: &GameState, room_id: &str) -> bool {
    state
        .dungeon
        .grid
        .iter()
        .flatten()
        .any(|tile| tile.ownership == Ownership::Player && tile.tile_type == room_id)
}

/// Instant, free placement on a square of claimed floor, like the rival's.
fn place_room(state: &mut GameState, game_data: &GameData, room_id: &str) -> bool {
    let Some(room_data) = game_data.rooms.get(room_id) else {
        return false;
    };
    let min_tiles = room_data.build.min_tiles.max(1) as usize;
    let side = RIVAL_ROOM_SIDE.max((min_tiles as f32).sqrt().ceil() as usize);
    let Some(site) = find_room_site(state, side) else {
        return false;
    };
    for pos in site {
        if let Some(tile) = state.dungeon.get_tile_mut(pos) {
            tile.tile_type = room_id.to_string();
            tile.marked_for_dig = false;
        }
    }
    state.detect_and_update_rooms(game_data);
    true
}

fn find_room_site(state: &GameState, side: usize) -> Option<Vec<TilePos>> {
    let width = state.dungeon.width as i32;
    let height = state.dungeon.height as i32;
    let heart = state.find_dungeon_heart_position()?;
    let mut best: Option<(i32, Vec<TilePos>)> = None;
    for y in 0..=(height - side as i32) {
        for x in 0..=(width - side as i32) {
            let site: Vec<TilePos> = (0..side as i32)
                .flat_map(|dy| (0..side as i32).map(move |dx| TilePos::new(x + dx, y + dy)))
                .collect();
            let free = site.iter().all(|pos| {
                state.dungeon.get_tile(*pos).is_some_and(|tile| {
                    tile.ownership == Ownership::Player
                        && tile.tile_type == tt::CLAIMED_FLOOR
                        && tile.room_id.is_none()
                })
            });
            if free {
                let distance = site[0].manhattan_distance(&heart);
                if best.as_ref().is_none_or(|(d, _)| distance < *d) {
                    best = Some((distance, site));
                }
            }
        }
    }
    best.map(|(_, site)| site)
}

/// Claim the diggable tiles bordering our ground that lie nearest the goal
/// (the objective, else our own heart), with no imps and no waiting.
fn dig_expansion(
    state: &mut GameState,
    game_data: &GameData,
    target: Option<TilePos>,
    batch: usize,
) {
    let Some(goal) = target.or_else(|| state.find_dungeon_heart_position()) else {
        return;
    };
    let mut candidates: Vec<TilePos> = Vec::new();
    for tile in state.dungeon.grid.iter().flatten() {
        if tile.ownership != Ownership::Player
            || !tile_types::is_walkable(&tile.tile_type, game_data)
        {
            continue;
        }
        for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
            let pos = TilePos::new(tile.pos.x + dx, tile.pos.y + dy);
            let diggable = state.dungeon.get_tile(pos).is_some_and(|candidate| {
                tile_types::is_diggable(&candidate.tile_type, game_data)
                    && candidate.owner == OwnerId::Neutral
                    && candidate.ownership == Ownership::Unclaimed
            });
            if diggable && !candidates.contains(&pos) {
                candidates.push(pos);
            }
        }
    }
    candidates.sort_by_key(|pos| (pos.manhattan_distance(&goal), pos.y, pos.x));
    for pos in candidates.into_iter().take(batch.max(1)) {
        if let Some(tile) = state.dungeon.get_tile_mut(pos) {
            tile.tile_type = tt::CLAIMED_FLOOR.to_string();
            tile.resources_remaining = None;
            tile.marked_for_dig = false;
            tile.room_id = None;
            tile.set_owner(OwnerId::Player);
        }
    }
}

/// A free creature appears beside the heart, as the rival's do.
fn spawn_reinforcement(state: &mut GameState, game_data: &GameData) {
    let Some(creature_id) = PREFERRED_CREATURES
        .iter()
        .find(|id| game_data.monsters.contains_key(**id))
    else {
        return;
    };
    let Some(monster) = game_data.monsters.get(*creature_id) else {
        return;
    };
    let Some(heart) = state.find_dungeon_heart_position() else {
        return;
    };
    let Some(spot) = state
        .dungeon
        .grid
        .iter()
        .flatten()
        .filter(|tile| tile.ownership == Ownership::Player && tile.tile_type == tt::CLAIMED_FLOOR)
        .map(|tile| tile.pos)
        .min_by_key(|pos| pos.manhattan_distance(&heart))
    else {
        return;
    };
    let creature = CreatureState::new(
        creature_id.to_string(),
        1,
        monster.stats.health,
        monster.stats.mana,
        macroquad_toolkit::rng::random_u64(),
    );
    state
        .entities
        .spawn_creature_for_owner(spot, creature, OwnerId::Player);
}

/// The hostile unit closest to our ground, if any is within striking range.
fn nearest_threat(state: &GameState) -> Option<TilePos> {
    let owned: Vec<TilePos> = state
        .dungeon
        .grid
        .iter()
        .flatten()
        .filter(|tile| tile.ownership == Ownership::Player)
        .map(|tile| tile.pos)
        .collect();
    state
        .entities
        .all()
        .filter(|entity| entity.owner.is_hostile_to(&OwnerId::Player))
        .filter_map(|entity| {
            let distance = owned
                .iter()
                .map(|pos| pos.manhattan_distance(&entity.pos))
                .min()?;
            (distance <= DEFENSE_RADIUS).then_some((distance, entity.pos))
        })
        .min_by_key(|(distance, _)| *distance)
        .map(|(_, pos)| pos)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    #[ignore = "on-demand balance probe; run with --ignored --nocapture"]
    fn demo_keeper() {
        let game_data = GameData::load().expect("game data should load");
        let wanted: Vec<String> = match std::env::var("DEMO_SCENARIOS") {
            Ok(list) => list.split(',').map(str::to_string).collect(),
            Err(_) => vec!["dark_beginnings".into(), "blood_and_iron".into()],
        };
        for scenario in wanted {
            let o = play(&game_data, &scenario);
            eprintln!(
                "DEMO {}: t={:.0}s over={} victory={} army={} objectives={}/{}",
                o.scenario,
                o.seconds,
                o.game_over,
                o.victory,
                o.army,
                o.objectives_done,
                o.objectives_total
            );
        }
    }
}
