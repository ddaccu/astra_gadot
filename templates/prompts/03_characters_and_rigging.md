# Dedicated Character Modeling, Rigging & Camera Pass

Read `AGENTS.md`, `.agents/skills/blender-assembly/SKILL.md`, and `.agents/skills/godot-3d-engineering/SKILL.md` first.
Follow your project's art direction references under `docs/refs/`.

**Scope Discipline:** Dedicate 100% of this pass to **character/creature meshes, facial textures/UVs, layered outfits/gear, Blender skeletal rigging (`Skeleton3D`), baked glTF animations, and 1st/3rd-person camera (`V`)**. Do NOT bundle audio, dialogue UI, or new level geometry into this pass!

## 1. Modular Character Pipeline (`assets/blender/characters.py`, `scripts/world/character_model.gd`)
- **Mesh & Proportions:** Build smooth subdivision-sculpted organic forms matching your art direction (`docs/refs/`), with clean limb contours, sculpted hands, real layered 3D clothing/armor/gear thickness (collars, cuffs, straps, footwear), and clean front-face UVs.
- **Armature & Skinning:** Clean humanoid/creature `Skeleton3D` with smooth weight painting (zero collapsed joints or mesh tearing across full motion range).
- **Baked glTF Clips:** Export smooth looping & one-shot clips (`Idle`, `Walk`, `Run`, `Sit`, `Interact/Wave`, plus vehicle pose if applicable) played via `AnimationPlayer` with `~0.2 s` crossfades and velocity-matched stride (`travel / stride_length`, zero ice-skating!).
- **Clean Swappability:** Load every actor cleanly by path (`assets/models/<actor>.glb`) so any procedural character can later be swapped for an external sculpted/DCC `.glb` with zero code changes.

## 2. Playable Hero + Seamless `V` 1st/3rd-Person Camera
- Hero model (`assets/models/hero.glb`) with `V` key toggle between:
  - **1st-Person:** Keep `hero.visible = true` and switch hero meshes to `GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY` so the player casts a real animated shadow without clipping the camera!
  - **3rd-Person:** Collision-aware `SpringArm3D` over-the-shoulder camera with critically damped follow (smooth at 120/165Hz, zero wall clipping, clean `SHADOWS_ONLY` fallback if boom collapses close to head).

## 3. Data-Driven World Actors
- Declare `<list your NPCs / creatures>` in `world/sectors/*.json`, mounted & unloaded generically by `SectorManager` / `StreamedSector` with lightweight cylinder/capsule colliders, idle animations, and proximity head-look/reaction.

## Verification (Mandatory Close-Up Portrait & Rig Audit!)
1. `powershell -File tools/verify_project.ps1` (add `character_test.gd` validating `Skeleton3D` bones, animation clips, `V` toggle, 1st-person shadow mode, vehicle sync if applicable, and leak-free sector unload).
2. Capture dedicated **close-up daylight portrait & action GPU proofs** of EVERY actor (front/3/4 face, full body, walking/running/sitting poses, 1st vs 3rd person).
3. **Visually inspect EVERY close-up PNG** and refine any distorted joint, proportion, silhouette, or UV defect before closing!
