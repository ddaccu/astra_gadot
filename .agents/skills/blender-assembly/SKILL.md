---
name: blender-assembly
description: "Use this skill whenever building, assembling, or creating any 3D model in Blender Python (bpy/bmesh). Prevents cube half-extent bugs, broken cylinder Euler rotations, invisible hairline gaps, interior Z-fighting, and unapplied scales across architecture, furniture, vehicles, props, and characters."
---

# Blender Assembly Skill

Prevents the most common procedural 3D geometry bugs in Blender Python:
1. **Cube size math** — `primitive_cube_add(size=1)` creates vertices at ±0.5, silently halving dimensions if scale is treated as half-extent. Always use `size=2` (or explicit `bmesh` boxes).
2. **Euler rotation on cylinders** — rotating cylinders with Euler angles frequently points along the wrong axis. Build directional beams/rods with explicit `bmesh` endpoints.
3. **Invisible hairline gaps** — parts placed at `0 mm` tolerance show cracks under lighting or post-processing. Always plan explicit overlaps and verify bounds programmatically.

## Phase 1: Connection Map (Before Any Geometry Code)
Write a concise comment block listing every joint and its overlap before any `bpy`/`bmesh` calls:
```text
Connection Map:
  wall_stem   <-> wall_cap        overlap: >= 0.04m on Y
  wall_return <-> facade_wall     overlap: >= 0.08m on Z
  leg_top     <-> tabletop        overlap: >= 0.01m on Y
```

## Phase 2: Universal Geometry & Collider Rules
1. **Explicit `bmesh` Boxes / `size=2` Cubes:** Prefer a clean `Batch` builder using explicit `(center, full_size)` in Y-up meters (converted to Blender Z-up on export) or `size=2` cubes where `scale = half-extent`.
2. **Zero Euler Rotations for Point-to-Point Geometry:** Build beams, rails, struts, cables, and pipes directly from `start` to `end` in `bmesh` using orthonormal basis vectors.
3. **Call `transform_apply(scale=True)` Immediately Inside Loops** whenever using `bpy.ops`.
4. **Derive Spanning Dimensions From Verified Bounds:** Call `verify_bounds()` on neighbors instead of guessing spans.
5. **Smooth Foreground Resolution (PC-First):** Use **24–32 smooth-shaded segments + subtle bevels** on foreground curved props (posts, barrels, wheels, pipes, railings, furniture) instead of chunky 8–10 sided cylinders.
6. **Zero Hairline Gaps (`>= 4 cm` Structural Overlap):** Repeated modular walls, parapets, curbs, guardrails, fences, and bridges MUST either be single welded extrusions OR overlap neighbors by `>= 0.04 m`.
7. **Zero Interior Z-Fighting (`>= 8 mm` Separation):** Keep `>= 0.008 m` separation (or non-overlapping horizontal bounds) between subfloors, floor coverings, border strips, baseboards, and sills.
8. **Smooth Sloped Stair Colliders & Godot `-colonly` Export:** Export simplified static collision meshes suffixed `-colonly` inside the same `.glb` (`export_yup=True`, applied scale `(1,1,1)`, ground origin `Y=0`). Under every visual staircase, export ONE continuous smooth sloped `-colonly` ramp collider passing through the stair nosings.
9. **Continuous Terrain & Tunnel Portals:** Use `shade_smooth` on all slopes/hills/rocks. Embed tunnel portals into continuous deep terrain with a deep matte-dark interior bore (never freestanding thin walls or visible dead-end backs).

## Phase 3: Programmatic Verification Helpers
- `verify_overlap(part_a, part_b, axis, min_overlap=0.04)` for every structural joint.
- `audit_all()` before export: confirm `rotation == (0,0,0)` and `scale == (1,1,1)` on every mesh object.
