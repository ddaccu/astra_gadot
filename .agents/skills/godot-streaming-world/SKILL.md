---
name: godot-streaming-world
description: Data-driven 50+ sector streaming architecture for large Godot 4.8+ 3D worlds using reciprocal JSON sockets, SectorManager, StreamedSector, unified interactables, and leak-free mount/unload verification.
---

# Godot 4.8+ 50+ Sector Streaming World Architecture

Apply this architecture before scaling past 1–2 sectors so your game grows cleanly to 50+ modular areas without spaghetti code, startup hitches, or cross-sector breakage.

## 1. Master Plan & Reciprocal Socket Contract
- Maintain a global grid in `world/master_plan.json` and per-sector manifests in `world/sectors/<sector_id>.json`.
- Every sector declares:
  - `id`, `bounds_xz` (`min_x`, `max_x`, `min_z`, `max_z`), `mainland: true/false`
  - `sockets`: reciprocal connection points (`id`, `kind`, `pos`, `normal`, `width`, `target_sector`, `target_socket`). Mainland-to-mainland peer sockets MUST match within `<= 0.002 m` (same `Y` elevation within `<= 0.001 m`), have opposing unit normals (`dot <= -0.999`), matching widths, and `>= 0.04 m` physical surface/collider overlap across the seam.
  - Data-driven content arrays: `surfaces`, `foliage_surfaces`, `props`, `signs`, `interiors`, `actors`, `interactables`, `sound_zones`.
- Validate the plan via `python tools/verify_seams.py` on every change (non-overlapping mainland bounds, reciprocal sockets, doorway clearances `>= 1.30 × 2.15 m`). It checks numbers, not geometry. Keep `1.4 m` around walkway centerlines free of props and prove it with a walking test.
- **`props` rows are `[id, x, y, z, yaw]`.** An id is a library prop (`world/library/props.json`) or a model in `assets/models/`. Rooms carry their own `props` array in `interiors`. Never draw a movable object inside a room model: it cannot be reused, picked up or checked. `audit_props.py` proves that every row stands on something, crosses nothing and is not buried.

## 2. Zero Sector-Name Hardcoding (`SectorManager` + `StreamedSector`)
- **NEVER write `if sector_id == "...":` or `if prop_name == "...":` in core GDScript loaders.**
- `SectorManager` indexes sector `bounds_xz` into spatial hash cells (`CELL_SIZE = 96 m`), mounting sectors within `load_radius` (`>= 180 m`) and unloading beyond `unload_radius` (`>= 240 m` — keep `>= 60 m` hysteresis to prevent boundary thrashing).
- Compute walkable world boundaries dynamically from the union of registered `mainland` sector `Rect2` footprints (`sectors.contains(pos)`).
- Every mounted sector is a single self-contained `StreamedSector` `Node3D` owning ALL of its meshes, colliders, lights, cloned materials, doors, actors, and interactables.

## 3. Unified Interactables & Leak-Free Unload Discipline
- Any light or cloned `ShaderMaterial` registered with global controllers (time-of-day, lighting, audio) MUST auto-unregister on `tree_exiting`.
- All world interactions inherit one `Interactable` base in group `"interactables"` (`priority`, `can_interact(player)`, `prompt_text()`, `interact(player)`, occlusion raycast) discovered from the live scene tree — never cached in stale external lists.
- When an active modal interaction's target streams out, `active.tree_exiting` closes the modal cleanly and restores player control.
- Prove leak-free scaling with a headless `streaming_test.gd` simulating a 50-sector manifest grid, asserting O(nearby) active sectors and zero leaked nodes, lights, materials, or interactables across far teleports and remounts!

## 4. Sector Isolation & Separate Portal Scenes
- Because sectors interact strictly through validated sockets and shared datums, any single sector can be revised or bug-fixed months later without risking neighboring sectors.
- For distant destinations reached by vehicle, portal, elevator, or transit, load a separate Godot scene via portal sockets rather than stretching empty void geometry.
