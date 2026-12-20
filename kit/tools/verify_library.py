"""Prop library contract: every prop has a model and an honest passport.

    python tools/verify_library.py

Fails on a model without a passport (or the reverse), a stale size or triangle
count, a prop outside its triangle budget, a missing label, and a sector or room
row with an unknown id.
Rebuild with build.py -- props. Never edit props.json by hand.
"""
from __future__ import annotations
import json
import math
import sys

from audit_joints import MODELS, ROOT, meshes

LIBRARY = ROOT / "world/library"
PLACES = {"floor", "table", "shelf"}
# Largest dimension in metres, then the allowed triangles. The floor rules out
# toy blocks, the ceiling rules out hidden detail nobody can see.
BUDGETS = ((.30, 500, 8000), (1.2, 500, 14000), (math.inf, 500, 22000))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def placements():
    """Every [id, x, y, z, yaw] row in the world as (place name, row)."""
    for path in sorted((ROOT / "world/sectors").glob("*.json")):
        sector = read(path)
        for place in [sector, *sector.get("interiors", [])]:
            for row in place.get("props", []):
                yield place["id"], row


def check() -> list[str]:
    props, bad = read(LIBRARY / "props.json"), []
    models = {p.stem for p in (MODELS / "props").glob("*.glb")}
    bad += [f"{i}: model without a passport" for i in sorted(models - set(props))]
    bad += [f"{i}: passport without a model" for i in sorted(set(props) - models)]
    bad += [f"{i}: the same name is already a world model" for i in props if (MODELS / f"{i}.glb").exists()]
    for id in sorted(models & set(props)):
        p = props[id]
        if not p.get("label"):
            bad.append(f"{id}: needs a label")
        if p.get("place") not in PLACES:
            bad.append(f"{id}: place must be one of {sorted(PLACES)}")
        low, high, triangles = [math.inf]*3, [-math.inf]*3, 0
        for points, indices, _ in meshes(MODELS / "props" / f"{id}.glb"):
            low = [min(a, b) for a, b in zip(low, points.min(0))]
            high = [max(a, b) for a, b in zip(high, points.max(0))]
            triangles += len(indices)//3
        size = [b-a for a, b in zip(low, high)]
        if any(abs(a-b) > .01 for a, b in zip(size, p["size"])):
            bad.append(f"{id}: passport says {p['size']} m, the model is {[round(v, 3) for v in size]} m")
        if triangles != p["triangles"]:
            bad.append(f"{id}: passport says {p['triangles']} triangles, the model has {triangles}")
        _, least, most = next(b for b in BUDGETS if max(size) <= b[0])
        if not least <= triangles <= most:
            bad.append(f"{id}: {triangles} triangles, a prop this size needs {least}-{most}")
    for place, row in placements():
        if row[0] not in props and not (MODELS / f"{row[0]}.glb").exists():
            bad.append(f"{place}: '{row[0]}' is neither a library prop nor a world model")
        elif len(row) != 5 or not all(isinstance(v, (int, float)) for v in row[1:]):
            bad.append(f"{place}: {row} must be [id, x, y, z, yaw]")
    return bad


if __name__ == "__main__":
    problems = check()
    for line in problems:
        print("  " + line)
    print(json.dumps({"pass": not problems, "props": len(read(LIBRARY / "props.json")),
                      "placed": sum(1 for _ in placements()), "problems": len(problems)}))
    sys.exit(bool(problems))
