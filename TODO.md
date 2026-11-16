# Deep Dominion TODO

Reviewed 2026-11-16 against the current source and project plans. Agent-only work,
ordered by priority: P1 fixes/reliability, then P2 improvements. Verification uses
local builds and agent-driven input; investigation items are not confirmed bugs.

- [ ] **P1 — Complete sleep, feeding, and deposit semantics.** Resolve the lair-only restriction
  documented in `src/engine/task_system.rs` without accidentally changing population caps; make
  kennel sleep, authored recovery rates, food consumption, and gold deposit each follow their
  room/task contract.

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
