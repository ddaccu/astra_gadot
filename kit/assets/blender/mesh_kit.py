"""Small mesh builder in game space: metres, Y up, front towards -Z.

No Euler angles, no cube scale and no bpy.ops per part, so the classic bugs of
half-size cubes and cylinders on the wrong axis cannot happen.

A Batch becomes one object. Every part names a SURFACE. Surfaces are glTF
materials, colours travel as vertex colours, so one material serves many tints.
tools/audit_joints.py reads the surface names to find masonry.
"""
from math import cos, pi, sin, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector as V

ROOT = Path(__file__).resolve().parents[2]
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

# name: roughness, metallic, alpha, emission. Change these to your art direction.
SURFACES = {
    'paint': (.7, 0., 1., 0.), 'wood': (.8, 0., 1., 0.), 'metal': (.4, .8, 1., 0.),
    'cloth': (1., 0., 1., 0.), 'ceramic': (.35, 0., 1., 0.), 'leaf': (.9, 0., 1., 0.),
    'glass': (.1, 0., .3, 0.), 'light': (.6, 0., 1., 1.5), 'ground': (1., 0., 1., 0.),
    # Masonry. Walls in these surfaces are covered by audit_joints.py.
    'stone': (.95, 0., 1., 0.), 'concrete': (.95, 0., 1., 0.),
    'brick': (.95, 0., 1., 0.), 'plaster': (.95, 0., 1., 0.),
}


def rgb(code):
    h = code.lstrip('#')
    srgb = (int(h[i:i+2], 16)/255 for i in (0, 2, 4))
    return (*(c/12.92 if c < .04045 else ((c+.055)/1.055)**2.4 for c in srgb), 1.)


def bounds_of(points):
    low, high = (tuple(f(p[i] for p in points) for i in range(3)) for f in (min, max))
    return low, high


def verify_overlap(a, b, axis, minimum=.005):
    """Contact on ONE axis and nothing else. It cannot see a broken corner."""
    lap = min(a[1][axis], b[1][axis])-max(a[0][axis], b[0][axis])
    assert lap >= minimum-1e-5, ('Parts do not meet', 'xyz'[axis], round(lap, 4), a, b)
    return lap


def frame(direction):
    d = V(direction).normalized()
    assert d.length > .99, 'Zero length part'
    u = (Y.cross(d) if abs(d.y) < .999 else X).normalized()
    return d, u, d.cross(u).normalized()


def circle(i, n):
    return cos(i*tau/n), sin(i*tau/n)


def arc(a, b, c, d, steps=16):
    """Bezier points from a to d. Good for handles, stems and cables."""
    a, b, c, d = map(V, (a, b, c, d))
    return [a*(1-t)**3+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3 for t in (i/steps for i in range(steps+1))]


class Batch:
    def __init__(self, name):
        self.name = name
        self.points, self.faces, self.colors, self.surfaces, self.smooth = [], [], [], [], []
        self.collision = None

    def part(self, points, faces, color, surface='paint', smooth=False):
        """Every other method ends here. Returns the bounds for verify_overlap."""
        assert surface in SURFACES, ('Unknown surface', surface, sorted(SURFACES))
        base = len(self.points)
        self.points += [tuple(p) for p in points]
        for k, f in enumerate(faces):
            self.faces.append(tuple(base+i for i in f))
            self.colors.append(rgb(color))
            self.surfaces.append(surface)
            self.smooth.append(smooth[k] if isinstance(smooth, list) else smooth)
        return bounds_of([tuple(p) for p in points])

    def box(self, center, size, color, surface='paint'):
        """size is the FULL size. For planks, posts and hidden structure only."""
        x, y, z = center
        w, h, d = (s*.5 for s in size)
        assert min(w, h, d) > 0, size
        return self.part([(x+i*w, y+j*h, z+k*d) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)],
                         [(0, 2, 3, 1), (4, 5, 7, 6), (0, 4, 6, 2), (1, 3, 7, 5), (2, 6, 7, 3), (0, 1, 5, 4)],
                         color, surface)

    def collider(self, center, size):
        return self.solid().box(center, size, 'ffffff')

    def solid(self):
        """Collision mesh. Godot turns the -colonly suffix into a static body."""
        if not self.collision:
            self.collision = Batch(self.name+'_shell-colonly')
        return self.collision

    def loft(self, points, color, surface, n, smooth=True):
        """Rings of n points each, joined in order and closed at both ends."""
        rings = len(points)//n
        faces = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(rings-1) for i in range(n)]
        faces += [tuple(reversed(range(n))), tuple(range(len(points)-n, len(points)))]
        return self.part(points, faces, color, surface, [smooth]*(len(faces)-2)+[False, False])

    def lathe(self, center, profile, color, surface='paint', n=32):
        """Turned shape from [(height, radius), ...]. Both ends are capped, so an
        open vessel goes over the rim and back down to its inner floor."""
        c = V(center)
        return self.loft([c+V((r*cos(i*tau/n), h, -r*sin(i*tau/n))) for h, r in profile for i in range(n)],
                         color, surface, n)

    def rod(self, a, b, radius, color, surface='metal', n=24, end_radius=None):
        """Straight round part from a to b. Both ends reach 8 mm further."""
        a, b = V(a), V(b)
        d, u, v = frame(b-a)
        ends = (a-d*.008, radius), (b+d*.008, radius if end_radius is None else end_radius)
        return self.loft([p+(u*x+v*y)*r for p, r in ends for x, y in (circle(i, n) for i in range(n))],
                         color, surface, n)

    def beam(self, a, b, width, depth, color, surface='wood'):
        a, b = V(a), V(b)
        d, u, v = frame(b-a)
        return self.loft([p+u*(x*width*.5)+v*(y*depth*.5) for p in (a-d*.008, b+d*.008)
                          for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], color, surface, 4, False)

    def tube(self, points, radius, color, surface='metal', n=16):
        """Bent round part. The ends reach 8 mm further: start inside a wall by
        less than its thickness or the end shows on the other side."""
        spine = [V(p) for p in points]
        d, u, _ = frame(spine[1]-spine[0])
        spine[0] = spine[0]-d*.008
        spine[-1] = spine[-1]+(spine[-1]-spine[-2]).normalized()*.008
        out = []
        for j, p in enumerate(spine):
            tangent = (spine[min(j+1, len(spine)-1)]-spine[max(0, j-1)]).normalized()
            u = d.rotation_difference(tangent) @ u
            d = tangent
            v = d.cross(u)
            out += [p+(u*x+v*y)*radius for x, y in (circle(i, n) for i in range(n))]
        return self.loft(out, color, surface, n)

    def ring(self, center, normal, radius, tube, color, surface='metal', n=32, sides=8):
        d, u, v = frame(normal)
        points, faces = [], []
        for i in range(n):
            a, b = circle(i, n)
            for j in range(sides):
                c, s = circle(j, sides)
                points.append(V(center)+(u*a+v*b)*(radius+c*tube)+d*(s*tube))
                faces.append(tuple((k % n)*sides+q % sides for k, q in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))))
        return self.part(points, faces, color, surface, True)

    def soft(self, center, size, radius, color, surface='paint', bevel=None):
        """Box with round corners and rolled edges: books, cushions, drawers."""
        w, h, d = (s*.5 for s in size)
        b = min(h*.72, radius*.82) if bevel is None else bevel
        assert 0 < b < radius <= min(w, d) and b < h, ('Radius does not fit', size, radius, b)
        out = []
        for side in (-1, 1):
            for j in range(4):
                a = (3-j if side < 0 else j)*pi/6
                r = radius-b+b*cos(a)
                for k, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                    for q in range(7):
                        t = (k+q/6)*pi/2
                        out.append(V(center)+V((sx*(w-radius)+r*cos(t), side*(h-b+b*sin(a)),
                                                -(sz*(d-radius)+r*sin(t)))))
        return self.loft(out, color, surface, 28)

    def oval(self, center, radii, color, surface='paint', n=24, rings=11):
        """Ball, pebble, petal. Use n=6, rings=3 for anything repeated often."""
        w, h, d = radii
        out = []
        for i in range(rings):
            a = (2*i/(rings-1)-1)*1.55
            for x, z in (circle(j, n) for j in range(n)):
                out.append(V(center)+V((w*x*cos(a), h*sin(a), -d*z*cos(a))))
        return self.loft(out, color, surface, n)

    def make_object(self):
        mesh = bpy.data.meshes.new(self.name)
        bm = bmesh.new()
        verts = [bm.verts.new((x, -z, y)) for x, y, z in self.points]  # Blender is Z up
        names = sorted(set(self.surfaces))
        for f, surface, smooth in zip(self.faces, self.surfaces, self.smooth):
            face = bm.faces.new([verts[i] for i in f])
            face.smooth, face.material_index = smooth, names.index(surface)
        bm.to_mesh(mesh)
        bm.free()
        if not self.name.endswith('-colonly'):
            paint = mesh.color_attributes.new(name='Color', type='FLOAT_COLOR', domain='CORNER')
            paint.data.foreach_set('color', [v for f, c in zip(self.faces, self.colors) for _ in f for v in c])
            mesh.color_attributes.active_color = paint
            for name in names:
                mesh.materials.append(material(name))
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj

    def export(self, folder=''):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.make_object()
        if self.collision:
            self.collision.make_object()
        path = ROOT/'assets/models'/folder/(self.name+'.glb')
        path.parent.mkdir(parents=True, exist_ok=True)
        done = bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', export_yup=True,
                                         export_vertex_color='ACTIVE', export_animations=False, export_apply=True)
        assert done == {'FINISHED'}, path
        print('BUILT', path.relative_to(ROOT).as_posix(), len(self.faces), 'faces')


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    roughness, metallic, alpha, emission = SURFACES[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value = (1, 1, 1, 1)
    node.inputs['Roughness'].default_value = roughness
    node.inputs['Metallic'].default_value = metallic
    node.inputs['Alpha'].default_value = alpha
    if emission:
        node.inputs['Emission Color'].default_value = (1, .68, .36, 1)
        node.inputs['Emission Strength'].default_value = emission
    return mat
