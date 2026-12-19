---
name: godot-streaming-world
description: Data-driven 50-sector streaming architecture for large Godot 4.8+ 3D worlds using reciprocal JSON sockets, SectorManager, StreamedSector, unified [E] interactables, and leak-free mount/unload verification.
---

# Godot 4.8+ 50-Sector Streaming World Architecture

Follow this pattern from Sector 2 onward so your game scales cleanly to 50+ sectors without spaghetti code, startup hitches, or cross-sector breakage.

## 1. Master Plan & Reciprocal Socket Contract
- Store the town grid in `world/master_plan.json` and per-sector data in `world/sectors/<sector_id>.json`.
- Every sector declares:
  - `id`, `bounds_xz` (`min_x`, `max_x`, `min_z`, `max_z`), `mainland: true/false`
  - `sockets`: reciprocal connection points (`id`, `kind`, `pos`, `normal`, `width`, `target_sector`, `target_socket`). Mainland-to-mainland peer sockets MUST match within `<= 0.002 m` and have opposing unit normals (`dot <= -0.999`).
  - Data-driven content arrays: `surfaces`, `meadow_surfaces`, `props`, `poles`, `signs`, `interiors`, `moorings`, `armor`, `trees`, `npcs`, `cats`, `seats`, `sound_zones`.
- Validate the entire world mathematically via `python tools/verify_seams.py` on every edit (non-overlapping mainland bounds, reciprocal sockets, minimum doorway dimensions `>= 1.30 × 2.15 m`, walkway prop clearance `>= 1.4 m`).

## 2. Zero Sector-Name Hardcoding (`SectorManager` + `StreamedSector`)
- **NEVER write `if id == "harbor":` or `if prop[0] == "ticket_booth":` in GDScript!**
- `SectorManager` indexes sector `bounds_xz` into spatial hash cells (`CELL_SIZE = 96 m`) and dynamically mounts sectors within `load_radius` (`>= 180 m`) and unloads beyond `unload_radius` (`>= 240 m`).
- Compute walkable world bounds dynamically from the union of registered `mainland` sector rectangles (`sectors.contains(pos)`).
- Every sector mounts as a single `StreamedSector` `Node3D` owning ALL of its meshes, colliders, lights, shader clones, doors, NPCs, cats, and interactables.

## 3. Clean Unload & Leak-Free Lifecycle
- Any light or `ShaderMaterial` registered with `TimeOfDayController` MUST auto-unregister on `tree_exiting` (or weak-owner cleanup).
- All `[E]` interactions inherit one `Interactable` base in group `"interactables"` with `priority`, `can_interact(player)`, `prompt_text()`, `interact(player)` — discovered dynamically from the live scene tree, never cached in stale arrays!
- If an active modal interaction (dialogue, picker, sitting) belongs to a sector that unloads, `active.tree_exiting` closes the modal cleanly and restores player control.
- Verify this contract with a headless `streaming_test.gd` that simulates a 50-sector grid and asserts O(nearby) active sectors + zero leaked nodes/lights/interactables after teleporting far away and back!

## 4. Seamless Sector Isolation
- Because every sector connects only through validated sockets and shared datums, you can revisit and polish Sector 1 (or any single sector) weeks later without touching or breaking Sectors 2–50.
- For geographically distant destinations (islands reached by ferry, amusement parks reached by train), use separate Godot scenes triggered via portal sockets instead of stretching one endless flat map.
