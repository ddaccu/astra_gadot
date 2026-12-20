"""Placement auditor: library props must stand on something and cross nothing.

    blender -b --factory-startup --python-exit-code 1 -P tools/audit_props.py
    ... -- example_yard       only that sector or room
    ... -- --self-test        prove that the auditor still catches each defect

  FLOATING  less than 60% of the contact area rests on a surface within 15 mm.
            Also reported for a prop that is sunk, or hangs over an edge.
  IN ROOM   the prop crosses a wall, shelf or piece of built-in furniture.
  IN PROP   the prop crosses another prop.
  BURIED    the prop is hidden inside something solid.

The contact area is the `foot` in the prop's passport. Crossings inside the
15 mm contact band are normal and ignored. Fix the row in the sector JSON.
"""
import json
import sys
from math import cos, radians, sin
from pathlib import Path

from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_joints import MODELS, ROOT, meshes  # noqa: E402

CONTACT = .015     # a support this close counts as touching
SOLE = .0125        # vertices this near the pivot plane are the underside
RESTING = .6
CROSSING = .005    # share of a prop's triangles that may graze a neighbour
NEIGHBOURS = 6.    # outdoors: world models within this distance are obstacles

PASSPORTS = json.loads((ROOT/'world/library/props.json').read_text(encoding='utf-8'))
SIDEWAYS = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))]
_models = {}


def model(name):
    if name not in _models:
        points, faces = [], []
        for xyz, index, _ in meshes(MODELS/f'{name}.glb'):
            base = len(points)
            points += [tuple(p) for p in xyz.tolist()]
            faces += [tuple(base+i for i in f) for f in index.reshape(-1, 3).tolist()]
        _models[name] = points, faces
    return _models[name]


def pose(points, x, y, z, yaw):
    c, s = cos(radians(yaw)), sin(radians(yaw))
    return [Vector((x+a*c+b*s, y+h, z-a*s+b*c)) for a, h, b in points]


class Item:
    def __init__(self, row):
        self.id, x, self.y, z, yaw = row
        local, self.faces = model('props/'+self.id)
        self.points = pose(local, x, self.y, z, yaw)
        self.tree = BVHTree.FromPolygons(self.points, self.faces)
        foot = PASSPORTS[self.id]['foot']
        box = foot if isinstance(foot, list) else None
        under = [i for i, (a, h, b) in enumerate(local) if abs(h) < SOLE and
                 (box[0] <= a <= box[2] and box[1] <= b <= box[3] if box else a*a+b*b <= foot*foot)]
        self.sole = [self.points[i] for i in under[::max(1, len(under)//64)]]

    def rests(self, trees):
        """Supported share of the foot and the typical distance to the surface."""
        touching, drops = 0, []
        for p in self.sole:
            start = Vector((p.x, self.y+.03, p.z))
            gaps = [self.y-hit[0].y for hit in (t.ray_cast(start, Vector((0, -1, 0)), .6) for t in trees) if hit[0]]
            drops.append(min(gaps, key=abs) if gaps else None)
            touching += bool(gaps) and abs(drops[-1]) < CONTACT
        found = sorted(d for d in drops if d is not None)
        where = f'surface {found[len(found)//2]*100:+.1f} cm below' if found else 'nothing within 60 cm below'
        return touching/max(1, len(self.sole)), where

    def crosses(self, tree, other=None):
        def solid(f):
            heights = [self.points[k].y for k in self.faces[f]]
            low, high = min(heights), max(heights)
            return low > self.y+CONTACT and (other is None or low >= other+CONTACT or high <= other-CONTACT)
        return sum(map(solid, {a for a, _ in self.tree.overlap(tree)}))/len(self.faces)


    def buried(self, tree):
        """A prop swallowed whole crosses no surface. From inside a solid every
        sideways ray meets the back of a face first."""
        probes = self.points[::max(1, len(self.points)//24)]
        def inside(p):
            hits = [(tree.ray_cast(p, d), d) for d in SIDEWAYS]
            return all(hit[0] and hit[1].dot(d) > 0 for hit, d in hits)
        return sum(map(inside, probes)) > len(probes)*.5


def audit(shells, rows):
    """Problems as (row index, text) for props standing among fixed shells."""
    items, bad = [Item(row) for row in rows], []
    for i, item in enumerate(items):
        others = [o for j, o in enumerate(items) if j != i]
        rest, where = item.rests(shells+[o.tree for o in others])
        if rest < RESTING:
            bad.append((i, f'FLOATING, {rest:.0%} of its foot is supported, {where}'))
        share = max((item.crosses(s) for s in shells), default=0)
        if share > CROSSING:
            bad.append((i, f'IN ROOM, {share:.1%} crosses fixed geometry'))
        if any(item.buried(t) for t in shells+[o.tree for o in others]):
            bad.append((i, 'BURIED inside something solid'))
        for o in others:
            share = item.crosses(o.tree, o.y)
            if share > CROSSING:
                bad.append((i, f'IN PROP {o.id}, {share:.1%} crosses it'))
    return bad


def places():
    """Every room and sector that uses the library as (id, fixed shells, rows)."""
    for path in sorted((ROOT/'world/sectors').glob('*.json')):
        sector = json.loads(path.read_text(encoding='utf-8'))
        for room in sector.get('interiors', []):
            if room.get('props'):
                yield room['id'], [BVHTree.FromPolygons(*model(room['model']))], room['props']
        rows = [r for r in sector.get('props', []) if r[0] in PASSPORTS]
        if rows:
            yield sector['id'], outdoors(sector, rows), rows


def outdoors(sector, rows):
    fixed = [(name, 0, 0, 0, 0) for name in sector.get('surfaces', [])]
    fixed += [(r['model'], *r['door_pos'], r.get('yaw', 0)) for r in sector.get('interiors', [])]
    fixed += [r for r in sector.get('props', []) if r[0] not in PASSPORTS and
              any((r[1]-q[1])**2+(r[3]-q[3])**2 < NEIGHBOURS**2 for q in rows)]
    trees = []
    for name, *at in fixed:
        points, faces = model(name)
        trees.append(BVHTree.FromPolygons(pose(points, *at), faces))
    return trees


def self_test():
    """Break a clean placement on purpose. Uses the example props and yard."""
    sector = json.loads((ROOT/'world/sectors/example_yard.json').read_text(encoding='utf-8'))
    rows = [r for r in sector['props'] if r[0] in PASSPORTS]
    shells = outdoors(sector, rows)
    clean = audit(shells, rows)
    assert not clean, ('Repair the example before testing the auditor', clean)
    at = {row[0]: i for i, row in enumerate(rows)}
    wrecks = {
        'lifted 4 cm': ('mug_red', (0, .04, 0), 'FLOATING'),
        'sunk 5 cm': ('stool', (0, -.05, 0), 'FLOATING'),
        'over the table edge': ('mug_red', (0, 0, -.22), 'FLOATING'),
        'pushed into the wall': ('stool', (0, 0, -1.8), 'IN ROOM'),
        'swallowed by the wall': ('stool', (0, 0, -2.), 'BURIED'),
        'inside a neighbour': ('mug_blue', (-.12, 0, -.2), 'IN PROP'),
    }
    for title, (prop, shift, expected) in wrecks.items():
        i, test = at[prop], [list(r) for r in rows]
        for axis, d in enumerate(shift):
            test[i][axis+1] += d
        found = [text for j, text in audit(shells, test) if j == i]
        assert any(expected in text for text in found), ('Missed defect', title, found)
        print(f'  caught {prop} {title}: {"; ".join(found)}')


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if '--self-test' in args:
        self_test()
        print('PASS: prop auditor self-test')
    else:
        count = problems = 0
        for id, shells, rows in places():
            if args and id not in args:
                continue
            count += len(rows)
            for i, text in audit(shells, rows):
                problems += 1
                print(f'  {id}: {rows[i]} {text}')
        print(json.dumps({'pass': not problems, 'placed': count, 'problems': problems}))
        if problems:
            raise SystemExit(1)
