"""Joint auditor: finds broken masonry corners in the exported GLBs.

It compares every pair of masonry runs in every model, so a new wall is covered
the moment it is exported. Masonry is recognised by material name, see MASONRY.

A run is a long straight box (wall stem, coping, kerb, planter side) or a course
of blocks laid in line. Two runs that end at each other form an L corner:

  NOTCH  neither run fills the outer corner square. A bite is missing.
  NUB    one run pokes out past the outer face of the other.
  LEDGE  the tops almost match. Level them or make a real step (>= MIN_STEP).
  SLIT   the ends nearly touch, with less than the structural overlap.

Overlap alone proves nothing: two boxes can overlap by 20 cm and still leave a
bite out of the corner. assets/blender/masonry.py builds a wall that turns as one
mitred sweep, so its corners cannot have any of these defects.

A corner fully enclosed by a post or quoin is hidden and passes.

Adopting this in an existing project: list the old corners in tools/joint_debt.json
as {"model": [[x, z], ...]}. The list may only shrink, never add one to get a pass.

    python tools/audit_joints.py                  every model
    python tools/audit_joints.py example_yard     selected models
    python tools/audit_joints.py --self-test      prove that it still sees each defect
"""
from __future__ import annotations
import json
import struct
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "assets/models"
DEBT = ROOT / "tools/joint_debt.json"
MASONRY = {"stone", "concrete", "brick", "plaster"}

NOTCH = .005      # smallest visible bite
NUB = .02         # smaller projections read as dressed stone
MIN_LEDGE = .008  # same clearance as the z-fighting law
MIN_STEP = .12    # anything lower reads as a mistake
MIN_LAP = .04     # structural overlap law
SLIT = .06        # ends this close were meant to meet
REACH = .12
MIN_LENGTH = .8
MIN_SLENDER = 1.8
MAX_WIDTH = 1.2    # wider boxes are slabs, not walls
MIN_HEIGHT = .04

KINDS = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def meshes(path: Path):
    """(points, triangle indices, material name) for every visible surface."""
    data = path.read_bytes()
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + length])
    base = 28 + length

    def read(index):
        acc = doc["accessors"][index]
        view = doc["bufferViews"][acc["bufferView"]]
        kind, n = np.dtype(KINDS[acc["componentType"]]), WIDTHS[acc["type"]]
        start = base + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        stride = view.get("byteStride", kind.itemsize * n)
        out = np.ndarray((acc["count"], n), kind, data, start, (stride, kind.itemsize)).astype(np.float64)
        return out / np.iinfo(kind).max if acc.get("normalized") else out

    for node in doc.get("nodes", []):
        if "mesh" not in node or node["name"].endswith("-colonly") or "skin" in node:
            continue
        for primitive in doc["meshes"][node["mesh"]]["primitives"]:
            attributes = primitive["attributes"]
            name = doc["materials"][primitive["material"]]["name"] if "material" in primitive else ""
            yield read(attributes["POSITION"]), read(primitive["indices"]).astype(int)[:, 0], name


def shells(points, indices):
    """Connected solids. Normal and UV splits duplicate vertices, so weld first."""
    welded, inverse = np.unique(np.round(points, 4), axis=0, return_inverse=True)
    inverse = inverse.reshape(-1)
    parent = list(range(len(welded)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b, c in inverse[indices].reshape(-1, 3).tolist():
        root = find(a)
        for other in (find(b), find(c)):
            if other != root:
                parent[other] = root
    groups = defaultdict(list)
    for i in range(len(welded)):
        groups[find(i)].append(i)
    for members in groups.values():
        yield welded[members]


class Box:
    """An upright box at any heading. half = (along axis, across it)."""
    def __init__(self, centre, axis, half, low, high):
        self.centre, self.axis = np.asarray(centre, float), np.asarray(axis, float)
        self.normal = np.array((-self.axis[1], self.axis[0]))
        self.half = np.asarray(half, float)
        self.low, self.high = float(low), float(high)

    @classmethod
    def fit(cls, points):
        if len(points) != 8:
            return None
        low, high = points[:, 1].min(), points[:, 1].max()
        top, foot = points[points[:, 1] > high - 1e-3], points[points[:, 1] < low + 1e-3]
        if len(top) != 4 or len(foot) != 4 or high - low < 2e-3:
            return None
        plan = top[:, [0, 2]]
        sides = plan[1:] - plan[0]
        reach = np.linalg.norm(sides, axis=1)
        a, b = np.argsort(reach)[:2]
        if reach[a] < 1e-3 or abs(sides[a] @ sides[b]) > 2e-3 * reach[a] * reach[b]:
            return None
        return cls(plan.mean(0), sides[b] / reach[b], (reach[b] / 2, reach[a] / 2), low, high)

    def is_run(self):
        along, across = self.half * 2
        return (along >= MIN_LENGTH and along >= MIN_SLENDER * across and across <= MAX_WIDTH
                and self.high - self.low >= MIN_HEIGHT)

    def holds(self, at, margin=1e-3):
        offset = at - self.centre
        return abs(offset @ self.axis) <= self.half[0] + margin and abs(offset @ self.normal) <= self.half[1] + margin

    def __str__(self):
        a, b = (self.centre + self.axis * self.half[0] * s for s in (-1, 1))
        return "(%.2f, %.2f)-(%.2f, %.2f) top %.3f" % (*a, *b, self.high)


def courses(blocks):
    """Join blocks laid in line at one height into a single run."""
    for along in (0, 1):
        rows = defaultdict(list)
        for b in blocks:
            if max(abs(b.axis)) < .9999:
                continue
            half = b.half if abs(b.axis[along]) > .5 else b.half[::-1]
            rows[(round(b.centre[1 - along], 2), round(b.low, 2), round(b.high, 2))].append(
                (b.centre[along] - half[0], b.centre[along] + half[0], half[1], b))
        for row in rows.values():
            row.sort(key=lambda item: item[0])
            chain = []
            for item in row + [None]:
                if chain and (item is None or item[0] > max(c[1] for c in chain) + .02):
                    if len(chain) > 1:
                        lo, hi = chain[0][0], max(c[1] for c in chain)
                        centre, axis = np.zeros(2), np.zeros(2)
                        centre[along], centre[1 - along] = (lo + hi) / 2, np.mean([c[3].centre[1 - along] for c in chain])
                        axis[along] = 1
                        run = Box(centre, axis, ((hi - lo) / 2, np.median([c[2] for c in chain])),
                                  min(c[3].low for c in chain), max(c[3].high for c in chain))
                        run.rough = max(c[2] for c in chain) - min(c[2] for c in chain)
                        if run.is_run():
                            yield run
                    chain = []
                if item is not None:
                    chain.append(item)


def past_face(a, b):
    """Metres by which run a passes the outer face of b. Negative falls short.

    Returns (distance, side of b) or None if a runs through b or never meets it.
    """
    slope = float(a.axis @ b.normal)
    middle = float((a.centre - b.centre) @ b.normal)
    lo, hi = sorted((middle - slope * a.half[0], middle + slope * a.half[0]))
    side = b.half[1]
    if lo < -side - REACH and -side - REACH <= hi <= side + REACH:
        return hi - side, 1
    if hi > side + REACH and -side - REACH <= lo <= side + REACH:
        return -side - lo, -1
    return None


def inspect(runs, solids):
    """Yield (corner, kind, metres, run, run) for each broken L corner."""
    for i, a in enumerate(runs):
        for b in runs[i + 1:]:
            low, high = max(a.low, b.low), min(a.high, b.high)
            if high - low < .02 or abs(float(a.axis @ b.axis)) > .94:
                continue
            if np.linalg.norm(a.centre - b.centre) > a.half.sum() + b.half.sum() + REACH:
                continue
            # Compare like with like: coping with coping, stem with stem.
            depths = a.high - a.low, b.high - b.low
            if max(depths) > 2.2 * min(depths):
                continue
            over_a, over_b = past_face(a, b), past_face(b, a)
            if over_a is None or over_b is None:
                continue
            (over_a, side_b), (over_b, side_a) = over_a, over_b
            # The outer corner is where both outer faces would intersect.
            corner = np.linalg.solve(np.array((a.normal, b.normal)), np.array((
                a.normal @ a.centre + side_a * a.half[1], b.normal @ b.centre + side_b * b.half[1])))
            inner = corner + ((a.centre - corner) @ a.axis > 0 or -1) * a.axis * .02 \
                + ((b.centre - corner) @ b.axis > 0 or -1) * b.axis * .02
            if any(s is not a and s is not b and s.holds(corner) and s.holds(inner)
                   and s.low <= low + .05 and s.high >= max(a.high, b.high) - .05 for s in solids):
                continue
            rough = max(getattr(a, "rough", 0.), getattr(b, "rough", 0.))
            lap = min(over_a + 2 * b.half[1], over_b + 2 * a.half[1])
            if lap < MIN_LAP - 1e-5:
                if lap > -SLIT:
                    yield corner, "SLIT", lap, a, b
                continue
            if max(over_a, over_b) < -NOTCH - rough:
                yield corner, "NOTCH", -max(over_a, over_b), a, b
            if max(over_a, over_b) > NUB + rough:
                yield corner, "NUB", max(over_a, over_b), a, b
            if MIN_LEDGE - 1e-5 <= abs(a.high - b.high) < MIN_STEP - 1e-5:
                yield corner, "LEDGE", abs(a.high - b.high), a, b


def audit(path: Path):
    runs, solids, blocks = [], [], []
    for vertices, indices, surface in meshes(path):
        for points in shells(vertices, indices):
            box = Box.fit(points)
            if box is None:
                continue
            solids.append(box)
            if surface in MASONRY:
                (runs if box.is_run() else blocks).append(box)
    runs.extend(courses(blocks))
    corners = defaultdict(list)
    for at, *finding in inspect(runs, solids):
        # Coping overhangs its stem, so one corner yields two nearby points.
        key = next((k for k in corners if np.hypot(*(at - k)) < .25), tuple(np.round(at, 2).tolist()))
        corners[key].append(finding)
    return len(runs), dict(corners)


def self_test():
    """Two walls that end at each other, built from boxes in the usual wrong ways."""
    def wall(x0, z0, x1, z1, top):
        along = abs(x1 - x0) > abs(z1 - z0)
        size = (x1 - x0, z1 - z0) if along else (z1 - z0, x1 - x0)
        return Box(((x0 + x1) / 2, (z0 + z1) / 2), (1, 0) if along else (0, 1), (size[0] / 2, size[1] / 2), 0, top)

    front = wall(-3, -.2, 3, .2, 1.)
    cases = {
        "NOTCH": wall(2.8, 0, 3.2, 3, 1.),       # both stop at the centre line
        "NUB": wall(2.6, -.3, 3, 3, 1.),         # the return pokes out in front
        "LEDGE": wall(2.6, -.2, 3, 3, .96),      # lowered 4 cm to dodge z-fighting
        "SLIT": wall(2.6, .21, 3, 3, 1.),        # 1 cm apart
        None: wall(2.6, -.2, 3, 3, 1.),          # flush
    }
    for expected, side in cases.items():
        found = {kind for _, kind, *_ in inspect([front, side], [front, side])}
        assert found == ({expected} if expected else set()), ("Joint auditor is blind", expected, found)
        print("  caught %s" % expected if expected else "  accepted a flush corner")
    post = Box((3, 0), (1, 0), (.35, .35), 0, 1.1)
    broken = cases["NOTCH"]
    assert not list(inspect([front, broken], [front, broken, post])), "A corner post must hide the joint"
    print("  accepted a corner inside a post\nPASS: joint auditor self-test")


def main(names) -> int:
    names = names or sorted(p.stem for p in MODELS.glob("*.glb"))
    debt = json.loads(DEBT.read_text(encoding="utf-8")) if DEBT.exists() else {}
    runs = broken = known = 0
    for name in names:
        count, corners = audit(MODELS / (name + ".glb"))
        runs += count
        for x, z in debt.get(name, []):
            if not any(np.hypot(at[0] - x, at[1] - z) < .25 for at in corners):
                print("FIXED   %s corner x=%.2f z=%.2f, delete it from joint_debt.json" % (name, x, z))
        for at, findings in sorted(corners.items()):
            if any(np.hypot(at[0] - x, at[1] - z) < .25 for x, z in debt.get(name, [])):
                known += 1
                print("KNOWN   %s corner x=%.2f z=%.2f" % (name, *at))
                continue
            broken += 1
            print("BROKEN  %s corner x=%.2f z=%.2f" % (name, *at))
            for kind, size, a, b in findings:
                print("  %-6s%5.0f mm   %s  <->  %s" % (kind, size * 1000, a, b))
    if broken:
        print("Build the wall as ONE path with masonry.run(). Do not nudge boxes or heights.")
    print(json.dumps({"pass": not broken, "models": len(names), "masonry_runs": runs,
                      "broken_corners": broken, "known_debt": known}))
    return 1 if broken else 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    else:
        sys.exit(main(sys.argv[1:]))
