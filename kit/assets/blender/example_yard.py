"""Example town model: paving, a garden wall that turns three times, a table."""
import masonry


def yard(m):
    m.box((0, -.1, 0), (8, .2, 7), 'b7ae9c', 'ground')
    m.collider((0, -.1, 0), (8, .2, 7))
    # One path for the whole wall. Both corners share their mitre vertices.
    masonry.run(m, [(-3.2, 2.4), (-3.2, -2.4), (3.2, -2.4), (3.2, .6)], top=1.1)
    # A low rough wall ends in a post, so the change of height looks intended.
    masonry.run(m, [(3.2, .55), (3.2, 2.4)], top=.6)
    masonry.post(m, 3.2, .58, -.2, 1.22, .56)
    # A closed planter.
    masonry.run(m, [(-2.5, -1.8), (-.6, -1.8), (-.6, -1.1), (-2.5, -1.1)], top=.48, width=.16, overhang=.02, closed=True)
    m.box((-1.55, .2, -1.45), (1.76, .4, .56), '5b4433', 'ground')


def table(m):
    m.soft((0, .715, 0), (1.3, .05, .75), .05, 'a86f3f', 'wood')
    for x in (-1, 1):
        for z in (-1, 1):
            m.rod((x*.55, .008, z*.28), (x*.5, .69, z*.25), .022, '84552f', 'wood', 24, .03)
    m.collider((0, .37, 0), (1.3, .74, .75))
