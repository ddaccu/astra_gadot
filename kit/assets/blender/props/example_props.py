"""Three examples that pass every gate. Delete this file when you have your own."""
from mesh_kit import V, X, Y, arc, verify_overlap
from . import prop


@prop('mug_red', 'mug', 'table', .06, args=('c54e32',))
@prop('mug_blue', 'mug', 'table', .06, args=('3d6f94',))
def mug(m, color):
    # Over the rim and back down to an inner floor, so the mug is really hollow.
    body = m.lathe((0, 0, 0), [(0, .034), (.004, .039), (.012, .041), (.05, .043), (.092, .044), (.097, .043),
                               (.098, .041), (.095, .039), (.02, .037), (.012, .02)], color, 'ceramic', 40)
    # The wall is 5 mm thick, so the handle starts 4 mm inside its outer face.
    grip = m.tube(arc((.0475, .078, 0), (.083, .084, 0), (.083, .026, 0), (.0465, .03, 0)), .0055, color, 'ceramic')
    verify_overlap(body, grip, 0, .002)
    m.lathe((0, 0, 0), [(.079, .0385), (.082, .0388)], '3a2018', 'ceramic', 40)
    m.ring((0, .086, 0), Y, .0437, .0012, 'f2e3c4', 'ceramic', 40, 6)


@prop('stool', 'stool', 'floor', .19)
def stool(m):
    seat = m.lathe((0, 0, 0), [(.415, .15), (.418, .165), (.43, .176), (.447, .176), (.455, .168), (.457, .12),
                               (.453, .05)], 'b07a45', 'wood', 40)
    for x, z in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        foot, head = V((x*.124, .008, z*.124)), V((x*.086, .424, z*.086))
        leg = m.rod(foot, head, .0145, '8f5c31', 'wood', 24, .019)
        verify_overlap(seat, leg, 1, .008)
        # Wedged tenon, visible in the seat as on a real stool.
        m.oval((x*.086, .4565, z*.086), (.017, .0025, .017), '7a4b27', 'wood', 20, 5)
    for a, b, y in (((1, 1), (-1, 1), .17), ((1, -1), (-1, -1), .17), ((1, 1), (1, -1), .22), ((-1, 1), (-1, -1), .22)):
        k = .124-.038*(y-.008)/.416
        m.rod((a[0]*k, y, a[1]*k), (b[0]*k, y, b[1]*k), .0095, '9a6537', 'wood', 20)
    m.collider((0, .23, 0), (.3, .46, .3))


@prop('table_lamp', 'table lamp', 'table', .085, light=dict(pos=[0, .31, 0], color='ffb45f', range=1.5, energy=.8))
def table_lamp(m):
    base = m.lathe((0, 0, 0), [(0, .08), (.005, .085), (.016, .084), (.024, .07), (.03, .03), (.036, .014)], '2f4a4f', 'metal', 40)
    stem = m.rod((0, .03, 0), (0, .29, 0), .007, 'c79a4b', 'metal')
    verify_overlap(base, stem, 1)
    m.oval((0, .31, 0), (.03, .036, .03), 'ffe2ac', 'light')
    # The shade has thickness: down the outside, under the hem, up the inside.
    shade = m.lathe((0, 0, 0), [(.405, .02), (.405, .062), (.402, .066), (.25, .118), (.246, .118), (.247, .114),
                                (.396, .062), (.398, .02)], 'efd9ab', 'cloth', 48)
    verify_overlap(shade, stem, 1)
    m.rod((0, .28, 0), (0, .4, 0), .004, 'c79a4b', 'metal', 16)
    for y, r in ((.2505, .1178), (.4025, .0655)):
        m.ring((0, y, 0), Y, r, .0035, 'a9713b', 'cloth', 48, 8)
    m.tube(arc((.055, .3, 0), (.055, .28, 0), (.056, .22, 0), (.056, .19, 0)), .0012, 'c79a4b', 'metal', 8)
    m.oval((.056, .18, 0), (.006, .009, .006), 'a9713b', 'wood', 12, 7)
    m.tube(arc((0, .012, .075), (0, .004, .12), (.04, .004, .15), (.09, .004, .16)), .003, '2b2b2b', 'cloth', 10)
