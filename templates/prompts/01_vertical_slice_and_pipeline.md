# Phase 1 — Vertical Slice, Asset Pipeline & Traversal Baseline

Read `AGENTS.md`, `.agents/skills/blender-assembly/SKILL.md`, and `.agents/skills/godot-3d-engineering/SKILL.md` first.
Inspect your project's visual references under `docs/refs/`.

**Goal:** Build ONE compact, high-craft vertical slice (`~80×80 m` test area) in **Godot 4.8+ (`Forward Plus`, PC-first)** + **Blender 5.0+** to prove the asset pipeline, seamless textures, shadow stability, and silky 120/165Hz movement BEFORE scaling to multiple sectors.

## 1. Modular Blender -> Godot Pipeline (`assets/blender/`)
- Create a clean Python/Blender generator suite (`build.py`, texture generator, modular architecture/prop builders):
  - **100% Seamless Repeating Textures:** Every repeating material tile wraps seamlessly/toroidally across `[0, N)` before computing normal maps (zero checkerboard floor/wall squares!).
  - **Zero Hairline Gaps & Zero Z-Fighting:** Weld continuous structural surfaces or overlap modular segments by `>= 0.04 m`; keep interior floor/trim planes separated by `>= 0.008 m`.
  - **Smooth Foreground Geometry:** Use 24–32 smooth-shaded segments + bevels on close-up curved props; export simplified `-colonly` auto-colliders (`export_yup=True`, scale `(1,1,1)`, ground origin `Y=0`). Export ONE continuous smooth sloped `-colonly` ramp under every staircase.

## 2. Rendering & Lighting Baseline (`shaders/`, `scenes/`)
- Configure PC `Forward+` lighting according to your art direction (`docs/refs/`).
- Enable 4096 PCF16 directional shadows (`directional_shadow_blend_splits = true`, tuned `shadow_bias` / `shadow_normal_bias`). If using custom lighting shaders, decouple N·L shading from `ATTENUATION` so moving lights never produce crawling shadow stripes or flickering foliage.
- If the scene includes water/fluids, pair with a continuous underwater `seabed.glb`, use ONE unified flow/wind advection vector, and drive depth/contact via `hint_depth_texture`.

## 3. Silky 120/165Hz Traversal & Automated Proof Rig
- `CharacterBody3D` controller with `physics_interpolation = true`, critically damped display-rate camera (`top_level = true`, reading `get_global_transform_interpolated()`), local delayed safe-edge hazard recovery (`_last_safe_pos`), and multi-wheel ground raycasting if a vehicle is included.
- Automated GPU Proof Camera Rig (`scripts/tools/proof_camera_rig.gd` + `tools/capture_proofs.ps1`) capturing 6–10 fixed PC Forward+ proof shots covering all key lighting states and geometry seams.

## Verification
1. `powershell -File tools/verify_project.ps1` — 0 errors (headless import, scene boot, movement/collision test, 120Hz & 165Hz uphill jitter test with `stalls == 0`).
2. `powershell -File tools/capture_proofs.ps1` — visually inspect EVERY rendered PNG in `captures/` and fix any visible seam, tiling, shadow, or alignment issue before finishing!
