"""Walls that turn. One path, one mitred sweep, no separate boxes at corners.

Connection map
  stem <-> coping     65 mm vertical lap, coping overhangs both faces equally
  leg  <-> next leg   shared mitre section, same vertices, one level top
  open end <-> bank   carry the path at least 120 mm into the wall or slope
  closed path         last section is the first, no seam
  post  <-> walls     post covers the full thickness of every wall that meets it

Never lay two boxes so that they meet at a corner, and never lower one of them by
a few centimetres to hide z-fighting. Both leave a bite or a ledge at eye level.
If the height must change, end the path in a post or make a step of 120 mm or more.
"""
from mesh_kit import V, Y


def clean(path, closed):
    points = [V((p[0], 0., p[-1])) for p in path]
    if closed and (points[0]-points[-1]).length < 1e-6:
        points.pop()
    assert len(points) >= (3 if closed else 2), path
    legs = list(zip(points, points[1:]+points[:1]))[:None if closed else -1]
    for a, b in legs:
        assert (b-a).length > .05, ('Degenerate wall leg', tuple(a), tuple(b))
    return points, legs


def left(a, b):
    d = (b-a).normalized()
    return V((d.z, 0., -d.x))


def sections(points, legs, closed):
    """Offset direction at each station. Its length keeps the wall's thickness."""
    normals = [left(a, b) for a, b in legs]
    out = []
    for i in range(len(points)):
        before = normals[i-1] if i or closed else normals[0]
        after = normals[i] if i < len(normals) else normals[-1]
        total = before+after
        assert total.length > .5, ('Wall doubles back on itself', tuple(points[i]))
        out.append(total*(2./total.length_squared))
    return out


def sweep(meshes, path, low, high, width, color, surface='stone', closed=False):
    """Rectangular section along a polyline [(x, z), ...], welded at every bend."""
    assert high > low, (low, high)
    points, legs = clean(path, closed)
    offsets = sections(points, legs, closed)
    verts = [p+n*(side*width*.5)+Y*y for p, n in zip(points, offsets)
             for side, y in ((1, low), (1, high), (-1, high), (-1, low))]
    faces = []
    for i in range(len(legs)):
        a, b = 4*i, 4*((i+1) % len(points))
        faces.extend((a+k, a+(k+1) % 4, b+(k+1) % 4, b+k) for k in range(4))
    if not closed:
        e = len(verts)-4
        faces.extend([(0, 3, 2, 1), (e, e+1, e+2, e+3)])
    bounds = None
    for mesh in meshes:
        bounds = mesh.part(verts, faces, color, surface)
    return bounds


def run(m, path, top, width=.4, foot=-.2, stem='a8a498', cap='d6cdb0',
        overhang=.045, closed=False, surface='stone'):
    """Retaining wall, planter or parapet with a coping, and its collision."""
    solid = (m, m.solid())
    body = sweep(solid, path, foot, top-.11, width, stem, surface, closed)
    lid = sweep(solid, path, body[1][1]-.065, top, width+2*overhang, cap, surface, closed)
    return body, lid


def post(m, x, z, low, top, width, stem='b0a78f', cap='e0cba9', overhang=.035, lid=.09, surface='stone'):
    """Corner stone for walls of unequal height or rough drystone.

    width must exceed the thickest wall that ends here, and top must stand at
    least 80 mm above the tallest, so the change of level reads as intended.
    """
    body = m.box((x, (low+top-lid*.5)*.5, z), (width, top-lid*.5-low, width), stem, surface)
    m.box((x, top-lid*.5, z), (width+2*overhang, lid, width+2*overhang), cap, surface)
    m.collider((x, (low+top)*.5, z), (width+2*overhang, top-low, width+2*overhang))
    return body
