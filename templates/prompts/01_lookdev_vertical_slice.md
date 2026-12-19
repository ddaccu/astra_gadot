# Phase 1 — Look-Dev Vertical Slice (Lock Visual Quality First!)

Read `AGENTS.md`, `.agents/skills/stylized-3d-lookdev/SKILL.md`, and `.agents/skills/blender-assembly/SKILL.md` first.
Inspect the visual key art references under `docs/refs/`.

**Goal:** Build ONE compact, postcard-worthy 3D vertical slice (`~90×90 m` hero district) in **Godot 4.8+ (`Forward Plus`, PC-first)** + **Blender 5.0** so we lock in our studio-grade visual look, shaders, and silky 120/165Hz traversal BEFORE expanding the world.

## 1. Modular Asset Pipeline (`assets/blender/`)
- Create a clean Python/Blender generator suite (`build.py`, `paint.py`, `billow_field.py`, `canopy.py`, `seabed.py`, `world_kit.py`):
  - **100% Seamless Painterly Atlas (`paint.py`):** Every repeating material tile (`0..14`) wraps seamlessly across `[0, N)` before deriving normal/relief maps (ZERO checkerboard floor/wall squares!).
  - **Zero Single-Asset Cloning:** Build at least 4–5 distinct building variants, 5 alpha-cutout transferred-normal tree variants (`canopy.py`), and smooth high-poly foreground props (24–32 segments with bevels).
  - **Zero Hairline Gaps:** All modular parapets, railings, curbs, and walls either weld continuously or overlap `>= 0.04 m`. Every staircase exports ONE smooth sloped `-colonly` ramp collider underneath the visual steps.
  - Export clean `.glb` files (`export_yup=True`, scale `(1,1,1)`, ground origin `Y=0`, `-colonly` auto-colliders).

## 2. Signature Look-Dev Shaders (`shaders/`)
- **Painterly Toon Shader:** Crisp sunlit warm highlights + cool cobalt/indigo shadows, world-space macro painterly wash variation, 4096 PCF16 shadows (`directional_shadow_blend_splits = true`) with **N·L toon stepping decoupled from `ATTENUATION`** (zero crawling shadow stripes when the sun moves!).
- **3D Depth+Normal Sobel Ink Outlines (`F9` toggle):** Delicate colored ink contours fading gently with distance, excluding sky, clouds, and fine grass blades. Never add dusty fullscreen film grain overlays.
- **Raymarched 3D Voxel SDF Clouds:** Pre-bake 5–6 sculpted cumulus clusters (`R`=SDF, `G`=volumetric sun shadow, `B`=sky AO) rendered on simple `BoxMesh` volumes with `height >= 0.45 * width`, base altitude `>= 40 m`, leaving 60%+ open sky.
- **Coherent Depth-Driven Anime Water:** Continuous underwater `seabed.glb` + `hint_depth_texture` / `hint_screen_texture`, ONE unified onshore breeze wave vector (zero opposing left/right shear), translucent emerald shallows + Voronoi seabed caustics → vivid turquoise → cobalt deep water, crisp cel-shaded shoreline foam, sharp painterly wave ribbons + delicate anime star sparkles (`✦`).

## 3. Silky Traversal, Day/Night Cycle & Automated Proof Rig
- Player controller (`CharacterBody3D`) with `physics_interpolation = true`, smooth critically damped display-rate camera (verified at 120Hz & 165Hz with zero uphill jitter/stalls!), smooth vehicle/sprint traversal with 2-wheel ground raycasting, and gentle local safe-shore recovery if falling into water.
- 20-minute real-time day/night cycle (`T` key to jump Morning / Afternoon / Sunset / Night).
- Automated GPU Proof Camera Rig (`scripts/tools/proof_camera_rig.gd` + `tools/capture_proofs.ps1`) capturing 8–10 fixed PC Forward+ proof shots (morning vista, close-up architecture, sunset, night lights, water/shoreline foam, foliage/grass slope, clouds, road).

## Verification
1. `powershell -File tools/verify_project.ps1` — 0 errors (boot, traversal, 120/165Hz uphill check).
2. `powershell -File tools/capture_proofs.ps1` — visually inspect EVERY rendered PNG in `captures/` and iterate until every frame feels genuinely hand-crafted before finishing!
