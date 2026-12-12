# Deep Dominion TODO

Reviewed 2026-11-16 against the current source and project plans. Agent-only work,
ordered by priority: P1 fixes/reliability, then P2 improvements. Verification uses
local builds and agent-driven input; investigation items are not confirmed bugs.

- [ ] **P1 — Verify sleep-room execution in play.** Exercise a creature sleeping in a kennel and
  lair, checking their authored recovery rates and that kennels do not increase the lair cap.

- [ ] **P1 - Verify feeding in play.** Feeding now requires an active hatchery and charges
  fractional food in proportion to recovered need. Exercise travel, depletion, multiple creatures,
  and recovery at different frame rates; investigate any accounting or task-completion defects.

- [ ] **P1 — Correct gold-deposit semantics.** Reconcile deposit completion, carried gold,
  treasury resources, and need recovery with the task contract.

- [ ] **P1 — Finish wall reinforcement and Gatehouse rules.** Implement the player-directed
  reinforcement path and reconcile Gatehouse behaviour against `docs/ROOM_SET.md`; show valid
  targets, costs, and rejection reasons before spending.

- [ ] **P1 — Repair information leaks and inaccessible map actions.** Check scouting visibility for
  terrain, entities, minimap, and rival lairs. Share drawing/picking bounds and use release-based
  sidebar/menu controls so dragging does not issue commands.

- [ ] **P1 — Harden startup and resource failure recovery.** Replace unrecoverable asset/data errors
  with visible retry/back paths; keep missing model/texture diagnostics specific to the registry
  entry.

- [ ] **P2 — Complete roster-specific mechanics already promised by the design.** Reconcile Mentor's
  Den/Doctrine Chamber, Assassin Wisp door/trap bypass, species rivalry, and creature comfort with
  current data and `docs/monsters.md`; implement coherent existing designs and remove inaccurate
  documentation for deliberately absent behaviour.

- [ ] **P2 — Expose mutation progress and outcomes.** Add contributing rooms, remaining
  requirements, and transformation results to creature inspection without introducing a permanent
  dashboard.

- [ ] **P2 — Finish hand and settings controls.** Extend hand interactions to gold/objects, preserve
  visible cancel/drop, and complete camera/display, remapping, hold/toggle, and non-colour faction
  cues through toolkit capabilities.

- [ ] **P2 — Profile large maps before optimizing.** Measure generation, pathfinding, room
  discovery, lighting, and sidebar scans; stage generation and introduce caches/indexes only for
  measured hotspots. Derive minimap bounds from the camera.

- [ ] **P2 — Finish presentation around the current 3D assets.** Preserve the implemented mesh
  pipeline while adding combat/death/digging/trap/spell/heart feedback, room-wall rendering fixes,
  reduced motion, and procedural or repository-owned audio with persistent volume.

- [ ] **P2 — Consolidate data and deterministic simulation ownership.** Reuse game schemas in the
  balance calculator, isolate gameplay randomness from visual effects, and verify save/resume
  preserves the simulation stream.

- [ ] **P2 — Migrate retained suites and split large responsibilities.** Introduce an intentional
  library boundary, move policy-eligible tests/helpers out of `src/`, and split hero/creature AI and
  playing-input handlers. Remove broad warning suppressions and unchecked float ordering.

- [ ] **P2 — Run reproducible missions across difficulties.** Use the existing bot and
  agent-controlled local input to measure wave pacing, army sustainability, wages, yields, refunds,
  and destruction penalties; fix observed progression blockers and tune from recorded outcomes.

## Desktop resolution

- [ ] **P2 - Verify and fix the actual 1920x1080 client area.** Check the default
  window with a fresh profile and no size overrides. The reference is 1264x681. Check for a capture override before changing startup behavior.
  Correct any mismatch while preserving saved choices and smaller viewports.
  Repeat the hidden capture for `mainmenu` at 1920x1080, confirm the PNG
  dimensions and check Settings, gameplay layout and pointer alignment.

## UI Simplification

Use Carriage Run’s Routes screen as a composition reference. Give the current
choice room, show one selection in depth and leave the artwork exposed.
On dense views aim to cut roughly half the default facts and seven in ten
ornaments. Make lighter cuts on sparse views. Preserve the art, palette,
type, atmosphere, focus cues, danger signals and control sizes.

These are design findings from source and selected snapshots in
`docs/verification/`. Treat fit and input risks as checks pending live
reproduction. For each task compare before and after at desktop and minimum
size, including the embedded browser canvas. Try long translated labels and
enlarged text. Verify selection, disclosure, dismissal and recovery by touch
without hover. Reflow before shrinking anything. Leave options alone.

### P1

- [ ] **Dig, build, traps and magic** (`src/ui/sidebar_renderer.rs`, `src/ui/renderer.rs`, `src/ui/sidebar_renderer/magic.rs`, `src/ui/tooltips.rs`).
  The bottom grid shows many unavailable items and mode prose. Replace boxed
  descriptions with selectable tools in the active family. Show cost, shortage and
  valid tiles for one tool. Keep Dig, cancel and minimap clear. Check seeded
  simulation and locked tech.

- [ ] **Raid and orders** (`src/ui/sidebar_renderer/minions.rs`, `src/ui/minimap.rs`, `src/ui/mission_objectives.rs`, `src/ui/notifications.rs`).
  Remove duplicate mode strips and retire old alerts to inspection. Keep heart
  danger, incoming wave, selected minion and Attack or Defend near the map. Test
  pickup, drop and overlapping wave alerts.

### P2

- [ ] **Briefing, tutorial and outcome** (`src/ui/tutorial.rs`, `src/ui/menus.rs`, `src/ui/mission_objectives.rs`).
  Replace nested story surrounds with one goal and proceed control over the
  dungeon. Defer background and completed lessons. Retain failure reason and
  retry. Check Dark Beginnings frozen and dismissed, then loss.

### P3

- [ ] **Title, skirmish and saves** (`src/ui/menus.rs`, `src/ui/menu_layout.rs`, `src/ui/slot_browser.rs`).
  Keep the torchlit title clear. Remove subordinate button plates around setup
  guidance and expand slot details only after selection. Keep difficulty and
  launch together. Check autosave and empty slot.
