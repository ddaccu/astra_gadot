# Dedicated Character Craft Pass — Playable Hero, Town NPCs & Companions

Read `AGENTS.md`, `.agents/skills/stylized-3d-lookdev/SKILL.md`, and `.agents/skills/blender-assembly/SKILL.md` first.

**Scope Discipline:** Dedicate 100% of this pass to **character modeling, face craft, hair, layered outfits, skeletal rigging, smooth animations, and 1st/3rd-person camera (`V`)**. Do NOT bundle audio, dialogue UI, or new map geometry into this pass!

## 1. High-Craft Stylized Character Pipeline (`assets/blender/characters.py`, `paint_faces.py`, `shaders/painterly_character.gdshader`)
- **Proportions & Sculpting:** Warm Studio Ghibli / *Europa* / *Natsumon* stylized proportions (`4.8–5.3` heads tall), smooth subdivision-sculpted organic limbs, tapered jawline & chin (NEVER round egg-balloon heads!), **delicate real 3D sculpted nose** (NO flat 2D nose comma!), subtle eye-socket contour, sculpted hands with clear thumb + finger silhouette, natural sloped shoulders (NO balloon-puffed sleeves!).
- **Expressive Painted Face Atlas (`assets/textures/faces.png`):**
  - Open + blink eye states per character.
  - Eyes spaced `~1.0×` eye-width apart (never drifted wide toward the ears).
  - Large warm dark irises filling **75–85% of visible eye height** with upper lash arc overlapping the top ~15% (ZERO white sclera gap above the iris = prevents uncanny staring!).
  - Relaxed natural eyebrows close to the upper lid; ultra-soft peach cheek gradient (NO cheesy `///` hatch lines or dotted-marker beard stubble!).
- **Multi-Layered Hair & Real 3D Outfits:** Sculpt individual tapered bangs/strands/volume (NEVER helmet spheres!), real 3D garment collars, cuffs, hems, straps, bags, hats, shoes/boots.
- **Character Shader (`painterly_character.gdshader`):** Clean luminous skin ramp with soft shadow terminator & warm rim light, zero muddy dark gouache blotches across faces, eye-blink shader parameter, synced with `TimeOfDayController`.
- **Blender Armatures & Baked glTF Clips:** Export clean `Skeleton3D` + smooth skin weights + baked `Idle`, `Walk`, `Run`, `Sit`, `Wave` (and vehicle ride clip if applicable) played via `AnimationPlayer` with `0.2 s` crossfades and velocity-matched stride (zero ice-skating!).

## 2. Playable Hero + Seamless `V` 1st/3rd-Person Camera
- Hero model (`hero.glb`) with `V` toggle between:
  - **1st-Person:** Keep `hero.visible = true` with `SHADOW_CASTING_SETTING_SHADOWS_ONLY` so the Hero casts a real animated shadow without clipping the camera!
  - **3rd-Person:** Collision-aware `SpringArm3D` over-the-shoulder camera with critically damped follow; real vehicle pose (hands on grips, feet pedaling in sync with wheels!).

## 3. Data-Driven Town NPCs & Animals
- Declare `<list your 3–5 unique NPCs & 1–2 animals>` in `world/sectors/*.json`, mounted/unloaded cleanly by `SectorManager` / `StreamedSector` with lightweight cylinder colliders, idle breathing/blinking, proximity head-look, and friendly wave reaction.

## Verification (Mandatory Close-Up Portrait Audit!)
1. `powershell -File tools/verify_project.ps1` (add `character_test.gd` validating valid `Skeleton3D` bones, animation clips, `V` toggle, vehicle sync, and clean sector unload).
2. Capture dedicated **close-up daylight face portraits** of EVERY human character + 3rd-person action shot + animal close-ups (`proof_XX_hero_portrait`, `proof_XX_npcs`, `proof_XX_bike`, `proof_XX_animals`).
3. **Visually inspect EVERY single face close-up** — if any eye, nose, jaw, shoulder, or joint looks derpy or distorted, fix in Blender and re-verify before closing!
