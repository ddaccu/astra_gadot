---
name: blender-assembly
description: "Use this skill whenever building, assembling, or creating any 3D model in Blender Python (bpy/bmesh). Prevents cube half-extent bugs, broken cylinder Euler rotations, invisible hairline gaps, and unapplied scales across architecture, furniture, vehicles, props, and characters."
---

# Blender Assembly Skill

Prevents the three most common procedural 3D geometry bugs in Blender Python:
1. **Cube size math** — `primitive_cube_add(size=1)` creates vertices at ±0.5, silently halving dimensions if scale is read as half-extent. Always use `size=2` (or explicit `bmesh` boxes).
2. **Euler rotation on cylinders** — rotating cylinders with Euler angles frequently points along the wrong axis. Build directional beams/rods with explicit `bmesh` endpoints.
3. **Invisible hairline gaps** — parts placed at 0 mm tolerance show black cracks under 3D Sobel ink outlines or lighting. Always plan overlaps (`>= 0.04 m` structural, `>= 0.005 m` furniture/props) and verify bounds!

## Phase 1: Connection Map (Before Any Geometry Code)
Write a short comment block listing every joint and its overlap before any `bpy`/`bmesh` calls:
```text
Connection Map:
  parapet_stem <-> parapet_cap    overlap: >= 0.04m on Y
  wall_return  <-> facade_wall    overlap: >= 0.08m on Z
  leg_top      <-> tabletop       overlap: >= 0.01m on Y
```

## Phase 2: Geometry Creation Rules
1. **Explicit `bmesh` Boxes / `size=2` Cubes:** Prefer a clean `Batch` builder using explicit `(center, full_size)` in Y-up meters (converted cleanly to Blender Z-up on export) or `size=2` cubes where `scale = half-extent`.
2. **Never Rotate Cylinders With Euler Angles for Point-to-Point Beams:** Build any beam, rail, cable, strut, or pipe from `start` to `end` using orthonormal basis vectors in `bmesh`.
3. **Call `transform_apply(scale=True)` Immediately Inside Loops** whenever using `bpy.ops`.
4. **Derive Spanning Dimensions From Verified Bounds:** Call `verify_bounds()` on neighbors instead of guessing span lengths.
5. **High-Poly PC Smoothness:** For foreground hero props (bollards, barrels, lamps, wheels, postboxes, pottery, railings), use **24–32 smooth-shaded segments** with subtle bevels — never chunky 8-sided low-poly cylinders on PC Forward+.
6. **Zero Interior Coplanar Z-Fighting:** Keep `>= 0.008 m` (8 mm) separation between subfloors, floor mats/tatami, wooden border strips, baseboards, and sills.
7. **Auto-Colliders for Godot 4:** Export matching simplified static collision meshes named `*-colonly` inside the same `.glb` (`export_yup=True`, scale `(1,1,1)`). For stairs, always export ONE continuous smooth sloped `-colonly` ramp collider underneath the visual treads!

## Phase 3: Programmatic Verification Helpers
- `verify_overlap(part_a, part_b, axis, min_overlap=0.04)` for every structural joint.
- `audit_all()` before export: verify `rotation == (0,0,0)` and `scale == (1,1,1)` on every mesh object.
- Ground origin at `Y = 0` for all buildings, props, and characters.
