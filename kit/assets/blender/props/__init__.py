"""Prop library. One movable object, one GLB, one passport.

    blender -b --factory-startup --python-exit-code 1 -P assets/blender/build.py -- props [id ...]

Draw at the origin: pivot in the middle of the contact area, underside at Y=0,
at most 12 mm below it, front towards -Z, metres.
The export writes world/library/props.json. Never edit that file by hand.

@prop(id, label, place, foot)
    label   what the game calls it, shared by all variants
    place   floor, table or shelf
    foot    contact radius in metres, or (min_x, min_z, max_x, max_z)
    args    extra arguments for the draw function, one set per variant
    light   pos, color, range, energy. Travels with the prop when it turns.
"""
import importlib
import json
import pkgutil
import re

from mesh_kit import ROOT, Batch, bounds_of

CATALOG = {}
PLACES = ('floor', 'table', 'shelf')


def prop(id, label, place, foot, args=(), light=None):
    assert re.fullmatch(r'[a-z][a-z0-9_]*', id) and place in PLACES, id
    def register(draw):
        assert id not in CATALOG, ('Prop id used twice', id)
        CATALOG[id] = dict(draw=draw, label=label, place=place, foot=foot, args=args, light=light)
        return draw
    return register


def _touches(foot, x, z):
    if isinstance(foot, (int, float)):
        return x*x+z*z <= foot*foot
    return foot[0] <= x <= foot[2] and foot[1] <= z <= foot[3]


def _export(id):
    entry = CATALOG[id]
    m = Batch(id)
    entry['draw'](m, *entry['args'])
    soles = [y for x, y, z in m.points if _touches(entry['foot'], x, z)]
    assert soles and -.0125 <= min(soles) <= .002, (id, 'must stand at Y=0', min(soles, default=None))
    m.export('props')
    low, high = bounds_of(m.points)
    passport = dict(label=entry['label'], place=entry['place'], foot=entry['foot'],
                    size=[round(b-a, 3) for a, b in zip(low, high)],
                    triangles=sum(len(f)-2 for f in m.faces))
    if entry['light']:
        passport['light'] = entry['light']
    return passport


def build(ids=()):
    unknown = [i for i in ids if i not in CATALOG]
    assert not unknown, ('Not in the prop library', unknown, sorted(CATALOG))
    path = ROOT/'world/library/props.json'
    book = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    for id in ids or CATALOG:
        book[id] = _export(id)
    for gone in set(book)-set(CATALOG):
        del book[gone]
        (ROOT/'assets/models/props'/(gone+'.glb')).unlink(missing_ok=True)
    rows = [f'  {json.dumps(id)}: {json.dumps(book[id])}' for id in sorted(book)]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('{\n'+',\n'.join(rows)+'\n}\n', encoding='utf-8', newline='\n')


# Every file in this folder registers its own props. Nothing to list here.
for _file in sorted(f.name for f in pkgutil.iter_modules(__path__)):
    importlib.import_module(f'{__name__}.{_file}')
