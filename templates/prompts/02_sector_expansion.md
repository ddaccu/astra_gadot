# Sector Expansion Pass — <SECTOR_ID>

Read `AGENTS.md`, `docs/ARCHITECTURE.md`, `.agents/skills/blender-assembly/SKILL.md`, `.agents/skills/godot-3d-engineering/SKILL.md`, and `.agents/skills/godot-streaming-world/SKILL.md` first.

**Locked Wins (DO NOT REGRESS):**
- Do NOT alter existing Sector 1..N geometry, lighting, textures, or actors unless explicitly required below.

## 1. Sector Manifest & Reciprocal Sockets (`world/master_plan.json`, `world/sectors/<sector_id>.json`)
- Register `<sector_id>` with non-overlapping mainland `bounds_xz` and exact reciprocal `sockets` connecting seamlessly (`<= 0.002 m` position gap, `<= 0.001 m` Y elevation match, opposing unit normals `dot <= -0.999`, `>= 0.04 m` surface/collider overlap) to `<neighbor_sector>:<neighbor_socket>`.
- Load EVERYTHING declaratively via `SectorManager` / `StreamedSector` (ZERO `if id == "<sector_id>"` hardcoding in GDScript!): `surfaces`, `foliage_surfaces`, `props`, `signs`, `interiors`, `actors`, `interactables`, `bounds_xz`, `sockets`.

## 2. Architecture, Geography & Clearance (`assets/blender/`)
- **Layout & Landmarks:** <Describe the new sector's layout, road/path continuity, terrain/tunnel transitions, and 1–2 hero landmarks.>
- **Enterable Interiors (if applicable):** Clear doorway `>= 1.30 × 2.15 m`, animated door (`EnterableDoor`), real openings to the live world, `>= 0.008 m` separation between all floors/mats/baseboards (zero Z-fighting!).
- **Strict Clearance:** NEVER place props/poles/furniture within `1.4 m` of walkway centerlines or intersecting counters/walls. Transform every prop light offset by the prop's full `Transform3D`.
- **Continuous Terrain & Seamless Surfaces:** Use `shade_smooth`, periodic textures, and spatial chunked ground cover on all visible terrain (zero naked plastic slopes or abrupt underwater seabed drop-offs!).

## 3. Automated Verification & Visual Proofs
1. Rebuild affected Blender assets cleanly (`assets/blender/build.py`) with zero orphan files.
2. Run `python tools/verify_seams.py` — MUST PASS (`pass: true`) including reciprocal socket & walkway clearance checks.
3. Run `powershell -File tools/verify_project.ps1` (add a focused headless traversal/interaction test for `<sector_id>` + verify `streaming_test.gd` cleanly unloads `<sector_id>` with zero leaked nodes, lights, materials, or interactables!).
4. Run `powershell -File tools/capture_proofs.ps1` including 4+ new eye-level & overview proof shots (socket seam, hero landmark, interior seam, night/alternate lighting) and **visually inspect every PNG** before finishing.
