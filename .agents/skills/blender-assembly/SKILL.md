---
name: blender-assembly
description: Geometry rules for every procedural Blender model, from town walls to teacups. Read before writing any code that creates vertices, through generators or Blender MCP. Covers joints, wall corners, shape quality, library props, colliders and verification.
---

# Blender Assembly Skill

Six bugs are easy to make and hard to see until the player walks up to them:

1. **Broken corners.** Two walls that meet at an angle overlap, so every overlap check passes, yet the outer corner has a bite missing and the copings sit at different heights.
2. **Invisible gaps.** Parts placed "near" each other look exploded. A 5 mm gap is visible.
3. **Parts that poke through.** A handle that starts inside a wall comes out on the other side.
4. **Wrong axis or half size.** Euler-rotated cylinders and `primitive_cube_add(size=1)`.
5. **Toy shapes.** Everything fits together and it still looks like a box with a lid.
6. **Z-fighting.** Two faces in one plane flicker.

## Draw with `Batch`, not with primitives

`kit/assets/blender/mesh_kit.py` works in game metres, Y up, front towards `-Z`. It has no Euler angles and no cube scale, so bug 4 cannot happen.

| Need | Use | Watch out |
|---|---|---|
| wall, coping, curb, plinth, rail that turns | `masonry.run`, `masonry.sweep(closed=)` | never two boxes |
| walls of different height | `masonry.post` at the corner | wider than the thickest wall, `>= 80 mm` above the tallest |
| turned shape: cup, pot, lamp, wheel | `m.lathe(p, [(height, radius), ...], n=24..48)` | both ends are capped. An open vessel goes over the rim and back down to its inner floor |
| straight part from A to B | `m.rod(a, b, r)`, `m.beam(a, b, w, d)` | no rotation needed, ends reach 8 mm further |
| bent tube: handle, stem, cable | `m.tube(arc(a, b, c, d), r)` | start inside the wall by less than its thickness |
| soft block: cushion, book, crate | `m.soft(p, size, radius)` | radius smaller than half the thinnest side |
| ball, petal, pebble | `m.oval(..., n=, rings=)` | `n=6, rings=3` for anything repeated more than 50 times |

`m.box` is for planks, posts and hidden structure. A visible box the size of a hand or larger needs softened edges, a joint or a surface detail.

In ad-hoc MCP scenes without the kit: cubes with `size=2` so that `scale` is the half extent, `transform_apply(scale=True)` immediately inside the loop, and `bmesh` with explicit end points instead of rotated cylinders.

## Connection map, before any code

Write every joint as a comment block: the two parts, the faces, the overlap. Name the type, because each type has its own proof.

| Joint | Where it occurs | What proves it |
|---|---|---|
| inline | same line, wall continues | overlap `>= 0.04 m`, same height and section |
| **L corner** | two runs END at each other | **one mitred path, never two boxes** |
| T | a run ends inside the side of another | end buried `>= 0.04 m`, not poking out of the far side |
| stack | coping on stem, post on sill | vertical overlap, equal overhang on both faces |

```python
# WRONG: overlaps by 20 cm, passes every overlap check, still leaves a 14 cm bite
# in the outer corner and a 4 cm ledge between the copings
wall((a, z), (b, z), top=2.30)
wall((a, z - .12), (a, back), top=2.26)

# CORRECT: one path, shared mitre vertices, one level top
masonry.run(m, [(a, back), (a, z), (b, z), (b, back)], top=2.30)
```

Two habits cause the corner bug. Stop when you catch yourself doing either:
- **Typing a small offset at a joint** (`z - .12`, `x + .05`). Build the path instead.
- **Shifting a height by 1 to 11 cm so faces are not coplanar.** Coplanar faces at a corner mean the two parts should be one part.

Other joints:
- Parts that span two neighbours take their size from the neighbours' real bounds, never from a guess.
- Interior floors, mats, skirting and sills keep `>= 0.008 m` between parallel faces.
- Subdivision pulls geometry inward by 10 to 15%. Use bevels for structure, or build past the target and measure.

## Shape recipe

Work from a photo. Write these five lines before the code, then model every one of them.

1. **Silhouette.** What makes it recognisable as a black shape? Get the curve right first, with 24 to 48 segments for anything larger than 5 cm.
2. **Construction.** Which parts is the real thing made of, and how is each held? Rims, feet, hinges, seams, handles that enter the wall.
3. **Thickness.** Cloth, paper, glass and ceramic show an edge. Nothing is a flat card.
4. **Five small details.** Stitching, screws, a label, a worn edge, a stain, a crease, a maker's mark.
5. **Something uneven.** A leaning book, a turned handle, a wrinkled corner. Not random noise.

Look real sizes up. A mug is 8 to 10 cm, a chair seat 42 to 46 cm.

## Library props

A thing that can be picked up or moved is drawn in `assets/blender/props/`, never in a room or sector file. It gets one GLB, one passport in `world/library/props.json`, and is placed by a JSON row `[id, x, y, z, yaw]`.

```python
@prop('mug_red', 'mug', 'table', .06, args=('c54e32',))
@prop('mug_blue', 'mug', 'table', .06, args=('3d6f94',))
def mug(m, color):
    ...
```

- Pivot in the middle of the contact area, underside at `Y = 0` and at most 12 mm below.
- `foot` is the contact radius or a rectangle. Overhanging leaves and cables are outside it.
- Lights belong to the passport, so they turn with the prop. Keep the range inside the room: a lamp without shadows shines through walls.
- What grows out of a prop is part of it: bread in a basket, a fern in a pot.
- A colour or length is a variant, another `@prop` line.
- Triangle budgets are in `tools/verify_library.py`. The lower limit rules out toy blocks, the upper one hidden detail.

## Colliders and terrain

- `m.collider(center, size)` exports a `-colonly` shell that Godot turns into a static body. Only for things a person would bump into.
- Under every staircase one continuous sloped collider through the nosings. Never individual steps.
- Slopes, hills and rocks are smooth shaded and dressed. Tunnels sit in continuous terrain with a deep dark bore.

## Verify

1. `verify_overlap()` on every joint of the connection map. It proves contact on one axis and nothing else.
2. `python tools/audit_joints.py` reads every exported `.glb` and finds NOTCH, NUB, LEDGE and SLIT at L corners.
3. `python tools/verify_library.py` for models, passports and budgets.
4. `audit_props.py` in Blender for props that float, cross something or are buried.
5. `tools/prop_sheet.ps1` for props, `tools/closeups.ps1` for places, from eye height 1.57 m at 1.5 to 2 m. Look at outer corners from outside and into cups, baskets and drawers.
6. Write three differences from the photo down and repair them.
