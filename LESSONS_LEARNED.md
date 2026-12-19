# Universal 3D Game Engineering Lessons Learned (Godot 4.8 + Blender 5.0 + Astra)

Hard-won, **100% style-agnostic** engineering rules derived from real production bugs. Every rule here solves a failure mode that breaks large 3D games regardless of art style or genre.

---

## 1. Geometry, Seams & Assembly (Blender -> Godot)

- **Zero Hairline Gaps (`>= 4 cm` Overlap Law):**
  - Never place modular walls, parapets, curbs, railings, bridges, or floor panels edge-to-edge at `0 mm` tolerance. Floating-point error, shadow biases, or post-process edge detectors will expose black hairline cracks between segments.
  - **Fix:** Either sweep/extrude as one continuous welded mesh OR overlap adjacent segments by `>= 0.04 m` and enforce it programmatically with `verify_overlap()` + `verify_seams.py`.
- **Zero Interior Z-Fighting (`>= 8 mm` Separation Law):**
  - Coplanar or sub-2mm overlapping planes between structural subfloors, floor coverings, border strips, baseboards, and window sills always produce flickering jagged Z-fighting.
  - **Fix:** Enforce non-overlapping horizontal bounds OR `>= 0.008 m` vertical separation across every interior assembly.
- **Smooth Sloped `-colonly` Colliders Under Visual Stairs:**
  - Colliding a `CharacterBody3D` directly against individual 15–20 cm visual stair steps causes vertical micro-stuttering and camera jitter at 120/165Hz.
  - **Fix:** Export ONE continuous smooth sloped `-colonly` ramp collider passing cleanly through the stair nosings while keeping the crisp visual steps non-colliding.
- **No Premature Low-Poly Faceting on PC:**
  - 8–10 sided cylinders look visibly polygonal up close on foreground props (posts, barrels, wheels, pillars, pipes, railings).
  - **Fix:** Build foreground curved meshes with **24–32 smooth-shaded segments + subtle bevels** while keeping `-colonly` colliders simple boxes/cylinders.
- **Walkway & Prop Clearance Assertions:**
  - AI models frequently drop lamps, benches, or crates directly into walkways or intersecting shop counters/walls.
  - **Fix:** Assert clearance programmatically in `verify_seams.py` (no prop within `1.4 m` of walkway centerlines; no prop bounding boxes intersecting neighboring props/counters).
- **World-Space Structural Continuity Across Sector Borders:**
  - Align adjoining roads, paths, and rail/bridge surfaces across sector boundaries to the **exact same Y elevation** (`<= 1 mm` delta) and matching tangent slope — even a `2 mm` height mismatch causes visible transverse seam lines and collision bumps.
  - Never dead-end a straight road/track into a thin freestanding hill wedge or hollow facade; embed tunnel portals seamlessly into continuous deep terrain with a deep dark interior bore.

---

## 2. Textures, Shaders & Lighting Stability

- **100% Periodic/Seamless Repeating Tiles (`paint.py` / Atlas Generation):**
  - Making only *one* atlas tile (e.g. terrain) seamless while leaving concrete, stone, plaster, wood, or asphalt non-periodic creates glaring checkerboard squares on every large floor or wall.
  - **Fix:** Wrap ALL repeating procedural textures toroidally/periodically across `[0, N)` BEFORE computing normal/relief gradients, and layer low-frequency world-space macro variation in your surface shader to break up repetition over large plazas and walls.
- **Eliminating Moving-Sun Shadow Striping & Foliage Shimmer:**
  - Continuously rotating a `DirectionalLight3D` causes sub-texel shadow-map crawl. If a custom shader passes soft PCF `ATTENUATION` through a steep high-contrast `smoothstep` or threshold, that tiny crawl turns into moving zebra stripes across walls and violently flickering foliage.
  - **Fix:**
    1. Use `directional_shadow/size = 4096`, `soft_shadow_filter_quality = 3` (PCF16), `directional_shadow_blend_splits = true`, and tuned `shadow_bias` (`~0.05–0.07`) + `shadow_normal_bias` (`~1.4–1.8`).
    2. **Decouple surface N·L shading from shadow `ATTENUATION`** — compute your surface lighting curve first, then multiply cleanly by smooth `ATTENUATION`.
- **Rotated Prop Lights & Emissive Blowout:**
  - Hardcoding a local `OmniLight3D` offset in world space (ignoring the prop's `yaw`) places lights on the wrong side of rotated props or right against glass surfaces.
  - **Fix:** Always transform local light offsets through the prop's full `Transform3D` (`pose * local_offset`), and never combine ultra-high HDR emissive surfaces (`> 3×`) + glossy glass + full-intensity point lights inches from the same face (causes blinding bloom blowout).
- **Depth-Driven Surface Contact & Coherent Fluid Motion:**
  - Hardcoding shoreline/water contact to fixed world coordinates (e.g. `abs(z + 36)`) breaks as soon as coastlines curve or expand across sectors.
  - **Fix:** Pair fluid planes with a continuous gently sloping underwater seabed mesh (`seabed.glb`) extending smoothly past all openings, and compute contact/depth dynamically via `hint_depth_texture`!
  - Advect all wave/surface noise layers along **one coherent flow/wind direction** — opposing X/Z velocity vectors make adjacent patches slide against each other unnaturally.

---

## 3. Traversal, Camera & Vehicle Physics

- **Silky 120/165Hz Camera Without Stutter:**
  - Enable `physics/common/physics_interpolation = true`.
  - Set the display `Camera3D` to `top_level = true` with `PHYSICS_INTERPOLATION_MODE_OFF`, read `get_global_transform_interpolated()` in `_process(delta)`, and smooth height/horizon pitch with critically damped springs (`exp(-omega * delta)`).
  - Verify programmatically with a fixed-FPS uphill test at both `120 Hz` and `165 Hz` (`stalls == 0`).
- **Real Player Shadow in First-Person Mode:**
  - Setting `character_mesh.visible = false` in 1st-person kills the player's shadow on the ground!
  - **Fix:** Keep `visible = true` and switch character `MeshInstance3D` nodes to `GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY` when in 1st-person (or when a 3rd-person `SpringArm3D` collapses close to the head).
- **Multi-Point Vehicle Grounding (Prevent Sinking Into Curbs & Slopes):**
  - Snapping a vehicle (`bike`, `car`, `cart`) to a single center point under the player capsule causes wheels to clip into curbs, ramps, and slope transitions.
  - **Fix:** Raycast **each wheel contact point** (`±wheelbase/2` along the vehicle's forward axis), derive exact pitch slope from `atan2(front.y - rear.y, wheelbase)`, and seat the chassis on `max(center.y, mid_wheel_y)`.
- **Local Safe-Edge Recovery (Never Cross-Map Respawn):**
  - Continuously sample a short delayed history buffer (`~0.4 s`) of verified dry, flat, inset-checked floor positions (`_last_safe_pos`). On hazard/water fall (`y < threshold`), smoothly fade and return the player (and vehicle) onto their nearest recent safe ledge instead of teleporting back to world spawn.

---

## 4. Scaling Architecture (50+ Streaming Sectors)

- **Zero Sector-Name Hardcoding:**
  - Never write `if sector_id == "foo":` or `if prop_name == "bar":` in core world builders. Describe `surfaces`, `foliage_surfaces`, `props`, `signs`, `interiors`, `npcs`, `interactables`, `bounds_xz`, and `sockets` in sector JSON loaded by one generic `SectorManager` + `StreamedSector`.
- **Spatial Hash Streaming & Leak-Free Unloading:**
  - Index sector `bounds_xz` in spatial grid cells, load within `load_radius`, unload beyond `unload_radius` (with hysteresis gap `>= 60 m` to avoid boundary thrashing).
  - Compute walkable world bounds dynamically from the union of active/registered mainland `Rect2` bounds.
  - Auto-unregister every light, cloned `ShaderMaterial`, door, NPC, and interactable on `tree_exiting` — and prove zero leaks with a headless 50-sector grid simulation test (`streaming_test.gd`)!
- **Unified `[E]` Interactable System:**
  - One `Interactable` base class in group `"interactables"` with `priority`, `can_interact(player)`, `prompt_text()`, `interact(player)`, and line-of-sight occlusion raycast. Never cache interactables outside the live scene tree; if an active modal's target streams out, close the modal cleanly via `tree_exiting`.

---

## 5. Characters & Audio Engineering

- **Dedicated Character Passes & Velocity-Matched Locomotion:**
  - Always build character meshes, skeletons (`Skeleton3D`), skin weights, and baked glTF clips (`Idle`, `Walk`, `Run`, `Sit`, etc.) in a **dedicated pass** separate from audio/UI/level building.
  - Drive animation playback speed directly from real ground displacement (`travel / stride_length`) to eliminate foot-sliding / ice-skating, and blend transitions with `~0.2 s` crossfades.
  - Keep character models cleanly swappable by asset path (`assets/models/<actor>.glb`) so procedural placeholders can be upgraded anytime to external DCC/sculpted assets with zero code changes.
- **Real Audio & Day-1 Volume Controls:**
  - **NEVER synthesize organic ambient beds** (water, wind, insects, animals, footsteps, crowds) with raw `sin()` oscillators in code — it reliably produces harsh whistling and mechanical droning.
  - Use **real CC0/licensed `.ogg` or `.wav` recordings** for ambience and Foley; reserve short procedural PCM buffers strictly for crisp tonal chimes/bells/UI clicks.
  - Always include a **Master Volume Slider (`0–100%`)** in the in-game Controls/Pause panel + a mute hotkey (`M`), and auto-show the mouse cursor when the settings panel opens.
