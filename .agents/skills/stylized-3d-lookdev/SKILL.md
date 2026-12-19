---
name: stylized-3d-lookdev
description: Battle-tested PC Forward+ visual, shader, seamless texture, anime water, voxel cloud, foliage, shadow, and character craft standards for stylized Studio Ghibli / Europa / Natsumon 3D games in Godot 4.8+ and Blender 5.0+.
---

# Stylized 3D Look-Dev & Craft Laws (PC Forward+)

Apply these locked standards to EVERY sector, shader, texture, prop, and character so quality never regresses across a 50-sector game.

## 1. Color, Lighting & Shadow Stability
- **Vibrant Sunlit Palette:** Warm sunlit highlights paired with rich cool cobalt/indigo-violet shadows (`adjustment_saturation ~ 1.20–1.24`, crisp daytime haze, `sun_light.light_energy ~ 1.35`). NEVER add dusty/faded fullscreen film grain overlays that wash out contrast.
- **3D Stylized Ink Outlines (`F9`):** Delicate colored Depth+Normal Sobel contours on architecture, vehicles, railings, and props — fading gently with distance and excluding sky, clouds, and fine grass blades.
- **Zero Moving-Sun Shadow Striping:** Use PC `4096` PCF16 soft directional shadows (`directional_shadow_blend_splits = true`, `shadow_bias = 0.06`, `shadow_normal_bias = 1.65`, `shadow_blur = 1.8`). In custom toon shaders (`light()`), **ALWAYS decouple the stylized N·L toon ramp from `ATTENUATION`** — never pass PCF `ATTENUATION` through a high-contrast `smoothstep`, which turns sub-texel sun movement into crawling zebra stripes and twitching foliage!

## 2. 100% Seamless Painterly Textures (`paint.py`)
- **NEVER leave non-seamless tiles in repeating atlases:** Every repeating material tile (concrete, plaster, stone, wood, asphalt, turf, gravel) MUST wrap periodically/toroidally across `[0, N)` BEFORE generating normal/relief maps!
- Layer subtle low-frequency world-space macro painterly wash variation in the toon shader so large concrete piers, plazas, and walls never show repeating checkerboard squares.

## 3. Raymarched Voxel SDF Clouds
- Bake sculpted smooth-min SDF cumulus clusters into a 3D volume texture (`R` = SDF, `G` = volumetric sun self-shadowing, `B` = sky AO) and raymarch inside simple `BoxMesh` volumes with paper-noise edge erosion.
- **Proportions:** Keep 5–7 asymmetric cloud banks leaving 60%+ open sky, `height >= 0.45 * width`, base altitude `>= 40 m` (NEVER flat 4:1 cigar/worm boxes behind mountain ridges!), and gentle moonlit sky blending at night.

## 4. Stylized Depth-Driven Anime Water
- **Single Coherent Wave Direction:** Advect all wave & ripple octaves along ONE unified onshore breeze vector (NEVER opposing left/right X drift speeds!).
- **Depth-Driven Everything (`hint_depth_texture` + `hint_screen_texture`):** Pair water with a continuous gently sloping underwater seabed mesh (`seabed.glb`) extending smoothly past all harbor mouths and bays.
- **Graphic Anime Polish:** Translucent emerald shallows (`0–2.4 m`) revealing submerged pilings/rocks + Voronoi seabed caustics → vivid turquoise → deep sapphire offshore; crisp cel-shaded shoreline foam (`depth < 0.75 m`) wrapping ANY coastline or boat automatically; sharp painterly wave highlight ribbons (`0.015–0.045` edge width, NOT blurry airbrushed ovals!) + delicate anime star sparkles (`✦`) and broken lamp reflections at night.

## 5. Lush Foliage & Dressed Terrain
- **Trees & Shrubs:** Alpha-cutout hand-painted leaf/blossom cards with smooth transferred spherical normals (`DataTransfer` from guide ellipsoids) — never flat-shaded icosphere blobs or single-tree cloning.
- **Hillsides:** All slopes use `shade_smooth` + spatially chunked `MultiMesh` meadow grass/wildflowers across EVERY visible sector (zero artificial X/Z cutoffs leaving naked plastic green hills!). Cluster ornamental flowers naturally along walls/doorways instead of uniform polka-dot scatters.

## 6. Stylized Characters & Audio Rules
- **Characters (Dedicated Pass Only!):** Soft tapered anime jaw/chin + real subtle 3D nose (never flat 2D nose commas on an egg sphere); eyes spaced ~1 eye-width apart with dark irises filling 75–85% of eye height and upper lashes overlapping the top edge (zero white sclera above the iris!); relaxed lower brows; no cheesy `///` cheek dashes; layered 3D clothing & sculpted hair locks; smooth Blender Armatures with baked `Idle`, `Walk`, `Run`, `Sit`, `Wave`, vehicle clips. For cinema-grade anime faces, swap in **VRoid Studio (`.vrm` → `.glb`)** models on the same pipeline.
- **Hero 1st-Person Shadow & 2-Wheel Grounding:** Use `SHADOW_CASTING_SETTING_SHADOWS_ONLY` in 1st-person (never `visible = false`), and raycast both front & rear wheel contacts for bicycles/vehicles.
- **Audio:** NEVER synthesize ambient nature (waves/cicadas/crickets/birds) with raw `sin()` waves — use real CC0 `.ogg` field recordings and always expose an in-game Master Volume Slider.
