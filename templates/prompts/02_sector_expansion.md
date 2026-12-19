# Sector Expansion Pass — <SECTOR_ID: e.g. Sector 3 Station & Shopping Street>

Read `AGENTS.md`, `docs/ARCHITECTURE.md`, `.agents/skills/stylized-3d-lookdev/SKILL.md`, `.agents/skills/godot-streaming-world/SKILL.md`, and `.agents/skills/blender-assembly/SKILL.md` first.

**Locked Wins (DO NOT REGRESS):**
- Do NOT break or alter existing Sector 1..N geometry, water shader, clouds, seamless texture atlas, or existing characters unless explicitly listed below.

## 1. Sector Contract & Sockets (`world/master_plan.json`, `world/sectors/<sector_id>.json`)
- Register `<sector_id>` with non-overlapping mainland `bounds_xz` and exact reciprocal `sockets` connecting seamlessly (`<= 0.002 m` gap, opposing unit normals, `>= 0.04 m` surface/collider overlap) to `<neighbor_sector>:<neighbor_socket>`.
- Load EVERYTHING declaratively through `SectorManager` / `StreamedSector` (ZERO `if id == "<sector_id>"` hardcoding in GDScript!): `surfaces`, `meadow_surfaces`, `props`, `signs`, `interiors`, `npcs`, `seats`, `trees`, `bounds_xz`, `sockets`.

## 2. Hero Architecture, Geography & Reusable Kitbash (`assets/blender/`)
- **District Theme & Layout:** <Describe exact layout, road alignment, coastal/mountain continuity, and 1–2 hero landmarks — e.g. station platform, enterable shop, plaza, torii stairway.>
- **Enterable Interiors (if any):** Clear doorway `>= 1.30 × 2.15 m`, animated sliding/swinging door (`EnterableDoor`), real open windows looking out onto the live world, `>= 0.008 m` separation between all floors/mats/baseboards (zero Z-fighting!).
- **Walkway Clearance:** NEVER place lamps, poles, signs, or benches within `1.4 m` of any walkway centerline. Verify all props sit flush on dry ground (zero clipping benches/counters!).
- **Dressed Terrain:** Run chunked `kit.meadow()` on all visible hillsides in this sector + terraced retaining walls, shrubs, and varied trees (zero bald plastic mounds, zero uniform flower polka-dots!).

## 3. Automated Verification & Visual Proofs
1. Rebuild affected Blender assets cleanly (`assets/blender/build.py`).
2. Run `python tools/verify_seams.py` — MUST PASS (`pass: true`) including reciprocal socket & walkway clearance checks.
3. Run `powershell -File tools/verify_project.ps1` (add a focused headless traversal/interaction check for `<sector_id>` + verify `streaming_test.gd` cleanly unloads `<sector_id>` with zero leaked nodes/lights/interactables!).
4. Run `powershell -File tools/capture_proofs.ps1` including 4+ new eye-level & overview proof shots of `<sector_id>` (socket seam, hero landmark, interior seam, dusk/night lighting) and **visually inspect every PNG** before finishing.
