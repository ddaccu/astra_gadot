---
name: godot-3d-engineering
description: Style-agnostic PC Forward+ engineering standards for Godot 4.8+ 3D games: shadow stability, seamless textures, depth-driven fluid/contact surfaces, silky 120/165Hz camera & traversal, multi-wheel vehicle grounding, 1st-person shadows, rigging, and real audio.
---

# Godot 4.8+ 3D Engineering Laws (Style-Agnostic, PC Forward+)

Apply these universal engineering rules to EVERY 3D project regardless of art direction or genre.

## 1. Lighting, Shadows & Emissive Discipline
- **Shadow Stability Under Moving Lights:** Use `directional_shadow/size = 4096`, `soft_shadow_filter_quality = 3` (PCF16), `directional_shadow_blend_splits = true`, and tuned `shadow_bias` (`~0.05–0.07`) + `shadow_normal_bias` (`~1.4–1.8`).
- **Decouple Surface Shading From Shadow Attenuation:** In custom `light()` shaders, compute surface N·L shading first and multiply cleanly by smooth `ATTENUATION` — NEVER pass `ATTENUATION` through a sharp `smoothstep`/threshold, which amplifies shadow-map texel rotation into crawling stripes and flickering foliage.
- **Rotated Prop Lights:** Always transform local light offsets through the prop's full `Transform3D` (`pose * local_offset`) — never hardcode world-space offsets that break when props rotate. Never combine >3× HDR emissive panels + glossy glass + full-intensity point lights inches apart (prevents bloom blowout).
- **Lamps Shine Through Walls:** An `OmniLight3D` without shadows lights the other side of every wall in its range. Keep the range inside the room, or turn its shadows on. Make the light a child of the prop, so it moves and unloads with it.

## 2. Seamless Repeating Textures
- **Periodic Atlas Generation:** Every repeating texture tile (concrete, stone, plaster, wood, metal, asphalt, terrain) MUST wrap seamlessly/toroidally across `[0, N)` BEFORE computing normal/relief maps so large surfaces never show repeating grid seams.
- Layer subtle low-frequency world-space macro breakup on large flat surfaces (plazas, floors, walls) to eliminate visible tiling repetition.

## 3. Coherent Fluid & Depth-Driven Contact Surfaces
- **Unified Advection:** Move all surface/wave octaves along ONE coherent flow or wind vector — never opposing X/Z velocities that cause adjacent patches to slide against each other.
- **Depth-Driven Contact (`hint_depth_texture`):** Pair water/fluid meshes with a continuous gently sloping underwater seabed mesh (`seabed.glb`) extending smoothly past all openings and shorelines, deriving depth and shoreline/object contact dynamically via depth difference instead of hardcoded world coordinates.

## 4. Traversal, 120/165Hz Camera & Grounding
- **Zero Camera Stutter:** Enable `physics/common/physics_interpolation = true`. Run the display `Camera3D` with `top_level = true`, `PHYSICS_INTERPOLATION_MODE_OFF`, reading `get_global_transform_interpolated()` in `_process(delta)` through critically damped springs. Verify smooth uphill movement at both `120 Hz` and `165 Hz` (`stalls == 0`).
- **Real Player Shadow in 1st-Person:** Keep the player character mesh `visible = true` and switch its `MeshInstance3D` nodes to `GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY` in 1st-person (and when a 3rd-person `SpringArm3D` collapses near the head) so the player always casts a real animated shadow without clipping the camera.
- **Multi-Wheel Vehicle Grounding:** Raycast all wheel contact points (`±wheelbase/2` along the vehicle forward axis), align chassis pitch to actual ground slope `atan2(front.y - rear.y, wheelbase)`, and lift to `max(center.y, mid_wheel_y)` so tires never sink into curbs, ramps, or slope seams.
- **Local Safe-Edge Recovery:** Record a short delayed buffer (`~0.4 s`) of dry, inset-checked grounded transforms (`_last_safe_pos`) and smoothly fade-recover the player (and vehicle) onto the nearest safe edge after falling into water or out of bounds — never yank them across the map to initial world spawn.

## 5. Character Rigging & Real Audio
- **Velocity-Matched Skeletal Locomotion:** Export clean `Skeleton3D` + smooth skin weights + baked glTF clips (`Idle`, `Walk`, `Run`, `Sit`, etc.), blend with `~0.2 s` crossfades, and scale playback rate from actual ground displacement (`travel / stride_length`) to prevent foot sliding. Keep actor `.glb` paths decoupled so models can be swapped from any external DCC tool without changing code.
- **Real Audio & Volume Controls:** NEVER synthesize organic ambience (water, wind, insects, footsteps, crowds, engines) with raw `sin()` waves — use real `.ogg`/`.wav` recordings (with silent graceful fallback when missing), reserving short procedural PCM strictly for tonal bells/chimes/UI clicks. Always expose a **Master Volume Slider (`0–100%`)** + mute hotkey (`M`) in-game.
