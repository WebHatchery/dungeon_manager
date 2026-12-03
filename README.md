# Deep Dominion

Deep Dominion is a dungeon overseer game about carving out an underground domain, attracting creatures, and defending the dungeon heart from invading heroes.

You do not directly control every minion. You shape the dungeon, provide what creatures need, and create conditions where your forces can survive.

## Gameplay

- Dig and claim space for your dungeon.
- Build rooms that support creatures, economy, and defense.
- Attract minions and keep them fed, rested, and paid.
- Mine gold and mana to fund growth.
- Place traps and doors around chokepoints.
- Survive hero invasions before they reach the heart.

## Goal

Keep the dungeon heart alive while growing a self-sustaining underground empire across the Deep Dominion campaign.

## Controls

- Tap the visible camera buttons to pan, rotate, and zoom; WASD/Q/E and the scroll wheel are keyboard/mouse shortcuts.
- Tap the sidebar to select build, magic, minion, trap, and research actions, then tap a tile to apply them.
- Tap Cancel, Unmark, or Slap above the sidebar for the common right-click actions.
- Tap Begin Mission on the intro and Return to Menu after a defeat or final victory.
- Escape cancels the current build or spell mode, otherwise opens the shared pause menu: Resume, Settings, Save Game, Load Game, Exit to Menu and Exit Game. The title has Settings, Difficulty and Exit Game.
- F5 quick-saves and F9 quick-loads the active slot; Settings can disable autosave.

## Current Scope

In-development dungeon management with digging, rooms, creatures, needs, resources, combat pressure, and defense planning.

## Art

Two generators write the art under `assets/`; both are run by hand and their output is committed.

- **Units, hero buildings and projectiles** are 3D models, built from mesh primitives by headless Blender 5.0 and drawn as real geometry in the dungeon (`src/ui/models.rs`). Models live in `scripts/blender_models/` (`monsters.py`, `heroes.py`, `buildings.py`, `projectiles.py`, on the shared `kit.py`); a new creature is one decorated function there. Each build writes `assets/models/<category>/<id>.mesh` (vertex-coloured triangles with the lighting baked in) plus a PNG portrait on the old sprite path, which the 2D UI uses and the world falls back to when a mesh is missing. New meshes must also be listed in `asset_registry.json`.

  ```powershell
  & "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" -b --factory-startup -P scripts/build_models.py
  ```

  Append `-- --only orc,knight` or `-- --category heroes` to rebuild a subset, `-- --sheet <file.png>` for a contact sheet, and `-- --glb <dir>` to also export the meshes as `.glb`.
- **Tiles, rooms, traps and the window icon** are still drawn procedurally by `cargo run --bin build_graphics` (`graphics_gen/`).

## Documentation

- `docs/gdd.md` — game design document.
- `docs/CAMPAIGN_ARC.md` — the 12-mission campaign design the shipped scenarios implement.
- `docs/ROOM_SET.md` — the commercial room set scoping decision.
- `docs/monsters.md` — monster roster reference, including designs not yet built.
- `TODO.md` — everything still open.
