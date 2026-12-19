# Real Production Lessons Learned (Misaki Europa Postmortem)

Every item below was a real bug or breakthrough encountered while building a stylized 3D town in **Godot 4.8 + Blender 5.0** with **GPT-6.3 Astra**. Keeping these in your skills prevents wasting hours re-discovering them.

---

## 1. Visual Breakthroughs Worth Reusing Everywhere

### A. Raymarched 3D Voxel SDF Clouds (12 Triangles per Cloud Bank!)
- **How it works:** Pre-bake 6 sculpted cloud volumes into a `192 × 128 × 192` 3D atlas PNG using Python/NumPy smooth-min SDF spheres (`boil()`), storing:
  - `R` = signed distance (SDF) for fast sphere tracing (`<= 40` steps),
  - `G` = pre-baked 7-step volumetric sun self-shadowing,
  - `B` = sky ambient occlusion inside folds.
- Render on simple `BoxMesh` cubes with a painterly paper-noise edge erosion shader + 3-stop gouache ramp.
- **Pitfall we hit:** Flattening a box to `width:height = 4:1` (`220 × 54`) creates ugly dark cigar/worm ribbons behind mountains at night!
- **Permanent Law:** Keep `height >= 0.45 * width`, base altitude `>= 40 m`, and soften night moonlit blending.

### B. Depth-Driven Stylized Anime Water (Works Across 50+ Curved-Coast Sectors!)
- **Pitfall 1 (Opposing shear currents):** Driving two wave octaves with opposite X velocities (`+0.14` vs `-0.28`) makes adjacent water patches slide left and right against each other unnaturally.
  - **Fix:** Advect ALL wave layers along ONE unified onshore breeze vector (`q = p - BREEZE * TIME`).
- **Pitfall 2 (Hardcoded shoreline / opaque sheet):** Using `abs(p.y + 36.)` or a single baked tide PNG breaks as soon as the coast curves or scales past 2 sectors.
  - **Fix:** Use a continuous gently sloping underwater `seabed.glb` + `hint_depth_texture` + `hint_screen_texture`! Depth automatically drives translucent emerald shallows, Voronoi seabed caustics, and crisp cel-shaded foam around **every** rock, pier piling, tetrapod, and boat hull automatically!
- **Pitfall 3 (Blurry airbrushed water glints):** Wide `smoothstep(0.26, 0.51)` on low-frequency noise looks like muddy low-res smudges.
  - **Fix:** Use tight crisp cel-shaded wave ribbons (`0.015–0.045` transition width) + delicate 4-pointed anime star sparkles (`✦`) + smooth `fwidth` damping only at far distance.
- **Pitfall 4 (Harbor mouth seabed cliff):** Always extend seabed geometry smoothly beyond all harbor entrances & headlands; inspect from eye-level on breakwaters looking out to sea!

### C. 100% Seamless Painterly Texture Atlas (`gouache.png` / `relief.png`)
- **Pitfall:** Applying `seamless()` ONLY to grass tile `12` leaves stark repeating `2m × 2m` checkerboard squares on every concrete pier, plaster wall, and road!
- **Fix:** Make ALL repeating tiles (`0..14`) natively periodic/wrapped BEFORE deriving normal maps (`relief.png`), and layer subtle low-frequency world-space macro painterly wash variation in the toon shader.

### D. Zero Moving-Sun Shadow Striping & Tree Flicker
- **Pitfall:** Passing soft PCF `ATTENUATION` through a sharp high-contrast toon `smoothstep` (`smoothstep(.068, .82, lit * ATTENUATION)`) amplifies tiny frame-to-frame shadow-map texel rotation into crawling zebra stripes across walls and jittering foliage!
- **Fix:**
  1. Enable PC `4096` PCF16 shadows (`directional_shadow/size=4096`, `soft_shadow_filter_quality=3`), `directional_shadow_blend_splits=true`, `shadow_bias=0.06`, `shadow_normal_bias=1.65`, `shadow_blur=1.8`.
  2. **Decouple toon N·L stepping from `ATTENUATION`** — compute the stylized N·L ramp first, then multiply by smooth `ATTENUATION` cleanly!

### E. Vibrant Daylight Color (No Faded Film Veil)
- **Pitfall:** Fullscreen dusty grain/film post-process shaders wash out contrast and saturation.
- **Fix:** Use crisp 3D Depth+Normal Sobel ink contours (`F9` toggle, excluding sky/clouds/fine grass), rich cool-cobalt shadows paired with sunlit warm highlights (`sun_light.light_energy ~ 1.35`, `adjustment_saturation ~ 1.22`), and clean daytime fog (`~0.0011`).

---

## 2. Geometry, Physics & Traversal Laws

- **Zero Hairline Gaps (`>= 4 cm` overlap):** Never place modular wall/parapet/coping/railing segments edge-to-edge at 0 mm tolerance — 3D ink contours will draw black cracks between them. Either weld as one continuous extrusion or overlap by `>= 0.04 m`.
- **Zero Interior Z-Fighting (`>= 8 mm` separation):** Tatami mats, wooden floor borders, subfloors, and window baseboards MUST NEVER overlap at the same Y height.
- **Silky 120/165Hz Uphill Camera & Stairs:** Enable `physics/common/physics_interpolation=true`, put ONE smooth sloped `-colonly` ramp collider underneath visual stair steps, and run the display camera with critically damped springs on `get_global_transform_interpolated()`.
- **Universal 2-Wheel Grounding (Bicycles / Vehicles):** Never snap a vehicle to the single center point under the player capsule — raycast **both** front and rear tire contacts (`±wheelbase/2`) to compute true slope & ground height so tires never sink into curbs or ramps.
- **1st-Person Real Hero Shadow:** Never set `hero.visible = false` in 1st-person (kills the player's shadow!). Switch hero meshes to `GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY` instead.
- **Local Safe-Edge Water Recovery:** Track a short delayed history buffer (`~0.4 s`) of dry grounded positions (`_last_safe_pos`) and gently fade-recover the player (and vehicle) onto the nearest dry shore/quay — never teleport them 100 m back to Sector 1 spawn!
- **Vending / Rotated Props Lights:** Always rotate `OmniLight3D` offsets by the prop's `yaw` (`pose * local_offset`), and NEVER put `5×` HDR `'light'` bars directly behind glossy display glass with a full-power streetlamp OmniLight right in front of it (causes nuclear white bloom!).

---

## 3. Architecture & Scaling to 50+ Sectors

- **No Sector-Name Hardcoding:** Never write `if id == "harbor": ...` or `if prop[0] == "ticket_booth": ...`. Put `surfaces`, `meadow_surfaces`, `props`, `signs`, `interiors`, `moorings`, `npcs`, `cats`, `seats`, `bounds_xz`, and `sockets` in sector JSON loaded by one generic `SectorManager` + `StreamedSector`.
- **Clean Unload Discipline:** Every dynamically created light, shader material, door, NPC, and interactable MUST register with its sector and unregister cleanly on `tree_exiting` / `queue_free()`. Verify this with a dedicated `streaming_test.gd` simulating a 50-sector grid!
- **Real Coastal Geography for Railways + Harbors:** Never dead-end a straight railway into a tiny 12 m grassy lump behind a house. Keep the railway straight through a continuous mountain ridge and sweep reclaimed-land harbors smoothly seaward (`埋立地`) — zero risk to neighboring sectors and way more authentic!

---

## 4. Characters & Audio (Hard Truths!)

- **Stylized Characters:**
  - Always give characters their own dedicated pass.
  - For procedural Blender anime faces: **keep eyes closer together (~1 eye width gap), make dark irises fill 75–85% of eye height with the upper lid overlapping the top edge (zero white sclera above the iris = kills the "crazy staring doll" look!), sculpt a real subtle 3D nose + tapered jaw, lower eyebrows, and skip cheesy `///` cheek dashes.**
  - Know the ceiling: procedural Python/Blender characters reach solid indie quality (*Natsumon* / *Europa*), while cinema-grade anime faces (*Genshin* / Shinkai) are fastest via **VRoid Studio (free, `.vrm` → `.glb`)** dropped straight into the exact same rig/shader slot!
- **Audio:**
  - **NEVER synthesize nature ambience (waves, cicadas, crickets, seagulls, tire noise) with raw `sin()` waves in GDScript** — it produces unbearable high-pitched whistling and fan-like droning!
  - Reserve short procedural `AudioStreamWAV` ONLY for clean tonal chimes/bells/clicks (crossing bell, bike bell, wind chime, wooden sliding track).
  - Use **real CC0 `.ogg` field recordings** (Freesound / Pixabay / Kenney) for ocean, insects, birds, footsteps, and animal sounds — and ship a **Master Volume Slider (`0–100%`)** in your HUD/Controls panel from Day 1!
