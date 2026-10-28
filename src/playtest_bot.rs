//! Scripted playtest bot for campaign balance checks.
//!
//! Plays a scenario headlessly the way the tutorial teaches: dig toward the
//! objective, claim ground, build the early rooms and a spawner, then send the
//! army once it is big enough. It is deliberately simple and a little slow, so
//! a mission it wins is winnable by an unremarkable player; a mission it
//! cannot win is a prompt to look closer, not a verdict.
//!
//! On demand only:
//! `cargo test playtest_bot -- --ignored --nocapture`
//! Optionally `PLAYTEST_SCENARIOS=dark_beginnings,blood_and_iron`.

use crate::data::GameData;
use crate::engine::{input_handlers as input, objectives};
use crate::state::entities::EntityType;
use crate::state::faction::OwnerId;
use crate::state::game_state::GameState;
use crate::state::tile_state::{Ownership, TilePos};

const STEP: f32 = 0.1;
const THINK_EVERY_SECONDS: f32 = 5.0;
const MAX_SECONDS: f32 = 1500.0;
const ARMY_BEFORE_ATTACK: usize = 8;
const BUILD_ORDER: [&str; 4] = ["lair", "hatchery", "treasury", "training_hall"];

struct Bot {
    next_think: f32,
    built: Vec<&'static str>,
    spawner_placed: bool,
}

pub struct Outcome {
    pub scenario: String,
    pub seconds: f32,
    pub game_over: bool,
    pub victory: bool,
    pub army: usize,
    pub objectives_done: usize,
    pub objectives_total: usize,
}

pub fn play(game_data: &GameData, scenario: &str) -> Outcome {
    let mut state = GameState::new_for_scenario(game_data, scenario);
    state.tutorial.intro_dismissed = true;
    let mut bot = Bot {
        next_think: 1.0,
        built: Vec::new(),
        spawner_placed: false,
    };
    let target = objective_target(&state);

    while state.time_elapsed < MAX_SECONDS && !state.game_over {
        state.update(STEP, game_data);
        objectives::update_victory_and_defeat(&mut state, game_data);
        if state.time_elapsed >= bot.next_think {
            bot.next_think += THINK_EVERY_SECONDS;
            if (state.time_elapsed as u32) % 30 < THINK_EVERY_SECONDS as u32 {
                eprintln!(
                    "  t={:.0} army={} heroes={} heart={:.0} gold={}",
                    state.time_elapsed,
                    army_size(&state),
                    state.entities.heroes().count(),
                    state.dungeon_heart_health,
                    state.player.gold
                );
            }
            bot.think(&mut state, game_data, target);
        }
    }

    eprintln!(
        "  trace {scenario}: warned={:?} built={:?} spawner={} gold={} claimed_floor={} free_floor={} imps={}",
        state.player.warned_keys,
        bot.built,
        bot.spawner_placed,
        state.player.gold,
        state
            .dungeon
            .grid
            .iter()
            .flatten()
            .filter(|t| t.ownership == Ownership::Player && t.tile_type == "claimed_floor")
            .count(),
        free_floor(&state, 99).len(),
        state
            .entities
            .all()
            .filter(|e| e.as_creature().is_some_and(|c| c.creature_id == "imp"))
            .count(),
    );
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

/// Where the army should go: the hero base if there is one, else a rival heart.
pub(crate) fn objective_target(state: &GameState) -> Option<TilePos> {
    if state.hero_base.enabled {
        return Some(state.hero_base.position);
    }
    state
        .entities
        .all()
        .find(|entity| {
            entity.owner.is_dungeon_keeper()
                && !entity.owner.is_player_controlled()
                && matches!(
                    &entity.entity_type,
                    EntityType::Structure(s) if s.building_id == "dungeon_heart"
                )
        })
        .map(|entity| entity.pos)
}

pub(crate) fn army_size(state: &GameState) -> usize {
    state
        .entities
        .all()
        .filter(|entity| {
            entity.owner == OwnerId::Player
                && entity
                    .as_creature()
                    .is_some_and(|creature| creature.creature_id != "imp")
        })
        .count()
}

impl Bot {
    fn think(&mut self, state: &mut GameState, game_data: &GameData, target: Option<TilePos>) {
        self.dig(state, game_data, target);
        self.build(state, game_data);
        // Until the army is big enough to leave, it holds the heart.
        if army_size(state) >= ARMY_BEFORE_ATTACK {
            state.attack_marker = target;
        } else if state.defend_marker.is_none() {
            state.defend_marker = state.find_dungeon_heart_position();
        }
    }

    /// Mark a corridor toward the target and a few tiles around the heart.
    fn dig(&mut self, state: &mut GameState, game_data: &GameData, target: Option<TilePos>) {
        let Some(heart) = state.find_dungeon_heart_position() else {
            return;
        };
        let mut tiles = Vec::new();
        if let Some(target) = target {
            let (mut x, mut y) = (heart.x, heart.y);
            while y != target.y {
                y += (target.y - y).signum();
                tiles.push(TilePos::new(x, y));
            }
            while x != target.x {
                x += (target.x - x).signum();
                tiles.push(TilePos::new(x, y));
            }
        }
        for dy in -4..=4 {
            for dx in -4..=4 {
                tiles.push(TilePos::new(heart.x + dx, heart.y + dy));
            }
        }
        // Mark only a handful of tiles per think so imps are not buried under
        // orders they cannot reach yet.
        let pending = state
            .dungeon
            .grid
            .iter()
            .flatten()
            .filter(|tile| tile.marked_for_dig)
            .count();
        if pending > 12 {
            return;
        }
        let fresh: Vec<TilePos> = tiles
            .into_iter()
            .filter(|pos| {
                state.get_tile(*pos).is_some_and(|tile| {
                    !tile.marked_for_dig && tile.ownership == Ownership::Unclaimed
                })
            })
            .take(8)
            .collect();
        for pos in fresh {
            input::handle_dig(state, game_data, pos);
        }
    }

    fn build(&mut self, state: &mut GameState, game_data: &GameData) {
        // The spawner goes first: it is cheap, and until it exists no creature
        // arrives. The rooms follow.
        let mut order: Vec<&'static str> = BUILD_ORDER.to_vec();
        order.insert(0, "spawner");
        for room in order {
            if self.built.contains(&room) {
                continue;
            }
            if room == "spawner" {
                if let Some(spot) = free_floor(state, 1).first().copied() {
                    let gold_before = state.player.gold;
                    input::handle_place_spawner(state, game_data, spot);
                    if state.player.gold < gold_before {
                        self.built.push(room);
                        self.spawner_placed = true;
                    }
                }
                return;
            }
            let spots = free_floor(state, 9);
            if spots.len() < 9 {
                return;
            }
            let gold_before = state.player.gold;
            input::handle_build_room_multi(state, game_data, room, &spots);
            if state.player.gold < gold_before {
                self.built.push(room);
            }
            return;
        }
    }
}

/// Up to `count` player-owned floor tiles with no room on them, nearest the
/// heart first.
fn free_floor(state: &GameState, count: usize) -> Vec<TilePos> {
    let Some(heart) = state.find_dungeon_heart_position() else {
        return Vec::new();
    };
    let mut floor: Vec<TilePos> = state
        .dungeon
        .grid
        .iter()
        .flatten()
        .filter(|tile| {
            tile.ownership == Ownership::Player
                && tile.tile_type == "claimed_floor"
                && tile.room_id.is_none()
        })
        .map(|tile| tile.pos)
        .collect();
    floor.sort_by_key(|pos| (pos.manhattan_distance(&heart), pos.y, pos.x));
    floor.truncate(count);
    floor
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    #[ignore = "on-demand balance probe; run with --ignored --nocapture"]
    fn playtest_bot() {
        let game_data = GameData::load().expect("game data should load");
        let wanted: Vec<String> = match std::env::var("PLAYTEST_SCENARIOS") {
            Ok(list) => list.split(',').map(str::to_string).collect(),
            Err(_) => vec!["dark_beginnings".into(), "blood_and_iron".into()],
        };
        for scenario in wanted {
            let o = play(&game_data, &scenario);
            eprintln!(
                "BOT {}: t={:.0}s over={} victory={} army={} objectives={}/{}",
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
