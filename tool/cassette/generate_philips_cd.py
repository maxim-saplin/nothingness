# /// script
# dependencies = ["fonttools"]
# ///
"""Vector layers of the "Philips CD One 90" cassette: clear smoked shell, side B, gold print.

All geometry is in the 928x586 space of the rectified photo. Shapes inside
`zoom(x, y, k)` use the pixels of that k-times view with its origin at (x, y).

Stacking: shell (back of the clear shell and the rollers), tape, packs, bore (what
is seen through the spool holes), hubs, hub light (the raised lips, which sit a
little above the flange centre and so must not turn), front (mouldings, glare, print).
"""
import math
import random

from fontTools.misc.transform import Transform
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from art import H, W, arc, build, circle, group, line, path, rect, sliver, svg, zoom
from svg_util import FONTS, lin, rad

HUBS = ((268, 272), (659, 272))
HUB_R = 103
PACK_MAX_R = 254
LEFT_FILL = 0.62
DRUMS = ((93, 525.5), (831.5, 525.5))
DRUM_R = 39

OUTLINE = ('M21 1 H907 Q927 1 927 22 L927.5 562 Q927 585.5 903 585.5 H25 Q1 585.5 1 562 '
           'L0.5 22 Q1 1 21 1 Z')


def poly(points, fill, op=None, **kw):
    return path('M' + ' L'.join(f'{x} {y}' for x, y in points) + ' Z', fill, op=op, **kw)


def ell(x, y, rx, ry, fill, op=None):
    a = f' opacity="{op}"' if op is not None else ''
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}"{a}/>'


def glow(prefix):
    return (rad(f'{prefix}_light', [(0, '#e4e4dc', 1), (1, '#e4e4dc', 0)])
            + rad(f'{prefix}_dim', [(0, '#0c0c0a', 1), (1, '#0c0c0a', 0)]))


def soft(d, color, op, widths=(9, 6, 3), fill=True):
    """A feathered shape or line: translucent strokes of shrinking width."""
    each = round(1 - (1 - op) ** (1 / (len(widths) + 1)), 3)
    s = [path(d, stroke=color, sw=w, sop=each, cap='round') for w in widths]
    if fill:
        s.append(path(d, color, fop=each))
    return s


def feathered(top, bottom, fill, spread=3.5, layers=10):
    """A horizontal band whose long edges fade out over 2 * spread units.

    top and bottom run left to right. The fill's opacity is per layer, see per_layer.
    """
    s = []
    for i in range(layers):
        d = spread - 2 * spread * i / (layers - 1)
        pts = ([(top[0][0] - d, top[0][1] - d)] + list(top[1:-1]) + [(top[-1][0] + d, top[-1][1] - d),
               (bottom[-1][0] + d, bottom[-1][1] + d)] + list(bottom[-2:0:-1]) + [(bottom[0][0] - d, bottom[0][1] + d)])
        s.append(path('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z', fill))
    return s


def per_layer(op, layers=10):
    return round(1 - (1 - op) ** (1 / layers), 4)


# ---------------------------------------------------------------- back of the shell
def shell():
    defs = (
        f'<clipPath id="sh_body"><path d="{OUTLINE}"/></clipPath>'
        + lin('sh_base', [(0, '#77777a', 1), (0.07, '#85848a', 1), (0.15, '#8c8a8d', 1), (0.33, '#87868a', 1),
                          (0.55, '#87847f', 1), (0.68, '#807b74', 1), (0.75, '#6b6664', 1), (0.86, '#6a6562', 1),
                          (1, '#5c5859', 1)])
        + lin('sh_left', [(0, '#1c1d1f', 0.42), (0.55, '#26262a', 0.18), (1, '#26262a', 0)], 0, 0, 1, 0)
        + glow('sh')
        + lin('sh_violet', [(0, '#3d3956', 0), (0.3, '#3d3956', 0.18), (1, '#3d3956', 0.18)])
        + lin('sh_notch', [(0, '#4f4b58', 0), (0.45, '#4f4b58', 0.24), (1, '#4f4b58', 0.42)])
        + lin('sh_wing', [(0, '#dedcd2', 0.2), (1, '#dedcd2', 0.02)], 1, 0, 0, 1)
    )
    s = [rect(0, 0, W, H, 'url(#sh_base)'),
         rect(0, 10, 130, 420, 'url(#sh_left)'),
         # the window zone of the back shell is clearer: the white table shows through
         *[path(f'M{110 - d} {89 - d} H{822 + d} L{842 + d} {141 + d} L{62 - d} {149 + d} Q{92 - d} 122 {110 - d} {89 - d} Z',
                '#dcddd4', op=op) for d, op in ((0, 0.2), (3.5, 0.05), (2, 0.07), (1, 0.08), (-1.5, 0.07), (-3, 0.07))],
         # between the packs and beside them
         *soft('M422 62 H510 L478 110 Q462 114 446 110 Z', '#4f4b58', 0.17, (7, 4, 2)),
         poly(((420, 60), (512, 60), (478, 111), (446, 111)), 'url(#sh_notch)', 0.6),
         # a second, narrower clear strip of the back shell
         *feathered(((90, 165), (846, 162)), ((82, 180), (850, 178)), '#dcdbd2" fill-opacity="0.085', 4, 8),
         ell(640, 55, 230, 55, 'url(#sh_light)', 0.17),
         poly(((84, 147), (842, 141), (850, 186), (78, 190)), '#55545c', 0.08),
         poly(((440, 186), (488, 186), (500, 330), (430, 330)), '#d9d9d0', 0.08),
         ell(464, 245, 40, 70, 'url(#sh_dim)', 0.35),
         ell(190, 55, 190, 60, 'url(#sh_dim)', 0.1),
         ell(760, 50, 170, 70, 'url(#sh_dim)', 0.16),
         ell(880, 60, 60, 60, 'url(#sh_dim)', 0.35),
         ell(45, 40, 60, 70, 'url(#sh_dim)', 0.45),
         ]
    # right-hand side: lighter brushed plastic outside the frame wall
    s += soft('M815 190 L910 186 L912 432 L884 398 Z', '#c9c9c2', 0.15, (6, 3))
    for x, y0, y1, op in ((838, 215, 300, 0.12), (850, 225, 400, 0.08), (862, 120, 380, 0.07), (874, 200, 420, 0.1),
                          (886, 240, 430, 0.07), (897, 120, 300, 0.08), (868, 300, 430, 0.06)):
        s.append(line(x, y0, x + 2, y1, '#d8d8d0', 3, op))
    # bay behind the rollers: translucent wings
    s += [path('M24 400 Q70 430 170 500 L140 580 H22 Z', '#d2d2cc', fop=0.04),
          path('M760 506 Q830 470 884 396 L906 420 V580 H786 Z', 'url(#sh_wing)'),
          ell(70, 430, 90, 60, 'url(#sh_dim)', 0.12), ell(815, 485, 70, 45, 'url(#sh_light)', 0.28),
          ell(890, 425, 45, 60, 'url(#sh_dim)', 0.25), ell(110, 545, 90, 40, 'url(#sh_light)', 0.08),
          path('M62 398 Q92 452 172 496', stroke='#d8d9d2', sw=1.4, sop=0.3),
          path('M64 402 Q96 456 174 500', stroke='#1d1d1b', sw=1.6, sop=0.25),
          path('M808 466 Q842 440 868 404', stroke='#e4e4dc', sw=1.2, sop=0.3),
          ]
    s += [poly(((16, 404), (178, 410), (140, 582), (16, 582)), 'url(#sh_violet)'),
          poly(((750, 410), (912, 404), (912, 582), (786, 582)), 'url(#sh_violet)'),
          # broad curved reflections sweeping up out of each corner
          path('M752 506 Q836 466 884 390 L904 404 Q880 470 786 520 Z', '#d9d8d0', fop=0.1),
          path('M762 500 Q836 462 882 392', stroke='#ecece4', sw=1.4, sop=0.3),
          path('M30 398 Q80 470 168 512 L160 530 Q66 490 24 420 Z', '#d9d8d0', fop=0.05)]
    for cx, cy in DRUMS:
        s += roller(cx, cy)
    return svg(defs, [group(s, clip='sh_body')])


def roller(cx, cy):
    s = [circle(cx, cy, 47, stroke='#2b2a2a', sw=3.4, sop=0.35),
         path(arc(cx, cy, 45, 35, 165), stroke='#d2d0c8', sw=1.3, sop=0.4),
         circle(cx, cy, 40, '#86847b'),
         circle(cx, cy, 39.3, stroke='#3a3936', sw=1.4, sop=0.8),
         circle(cx, cy, 36, stroke='#b5b3a7', sw=5, sop=0.45)]
    # spokes catching light
    for a, w, color in ((200, 15, '#aaa89d'), (262, 10, '#a09e94'), (330, 13, '#72706a'), (20, 14, '#9c9a90'),
                        (95, 12, '#a6a499'), (145, 16, '#6e6c66')):
        p = [(cx + r * math.cos(math.radians(a + d)), cy + r * math.sin(math.radians(a + d)))
             for r, d in ((15, -w * 0.7), (34, -w / 2), (34, w / 2), (15, w * 0.7))]
        s.append(poly([(round(x, 1), round(y, 1)) for x, y in p], color, 0.55))
    s += [circle(cx, cy, 15.5, '#807e74', stroke='#3c3b37', sw=2.2),
          path(arc(cx, cy, 13.6, 20, 160), stroke='#c9c7bc', sw=1.1, sop=0.6),
          circle(cx + 1, cy - 1, 5.2, '#55534c'),
          circle(cx + 1.6, cy - 2, 2.8, '#bdb9a8'),
          path(arc(cx, cy, 38, 190, 260), stroke='#dedcd2', sw=1.3, sop=0.5, cap='round')]
    return s


# ---------------------------------------------------------------- tape pack
def pack():
    """Wound tape: flat brown-black with soft angular sheen and a thin lit rim."""
    defs = (rad('pk_face', [(0, '#2a2823', 1), (0.9, '#2c2a25', 1), (0.975, '#292722', 1), (1, '#312f29', 1)])
            + lin('pk_light', [(0, '#8a877a', 0.08), (0.4, '#8a877a', 0), (0.7, '#000000', 0),
                               (1, '#000000', 0.12)], 0, 0, 0.35, 1))
    s = [circle(100, 100, 100, 'url(#pk_face)'), circle(100, 100, 100, 'url(#pk_light)')]
    for mid, half, color, op in ((222, 30, '#bdb6a2', 0.017), (248, 9, '#c9c3b0', 0.014), (42, 24, '#bdb6a2', 0.012),
                                 (140, 20, '#000000', 0.04), (325, 16, '#000000', 0.035), (12, 7, '#bdb6a2', 0.01)):
        for k in (1, 0.78, 0.56, 0.36, 0.18):
            a0, a1 = (math.radians(mid + sign * half * k) for sign in (-1, 1))
            s.append(path(f'M100 100 L{100 + 99 * math.cos(a0):.2f} {100 + 99 * math.sin(a0):.2f} '
                          f'A99 99 0 0 1 {100 + 99 * math.cos(a1):.2f} {100 + 99 * math.sin(a1):.2f} Z',
                          color, fop=op))
    s += [circle(100, 100, 99.4, stroke='#d9d6c8', sw=0.7, sop=0.09),
          path(arc(100, 100, 99, 190, 300), stroke='#e6e3d6', sw=0.8, sop=0.15)]
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- hubs
def bore():
    """The table seen through the spool holes."""
    defs = (lin('br_seen', [(0, '#625d5d', 1), (0.25, '#807d7b', 1), (0.6, '#b9bab7', 1), (1, '#d3d4d0', 1)])
            + rad('br_glow', [(0, '#e4e5e1', 0.75), (1, '#e4e5e1', 0)], '0.5', '0.72', '0.55'))
    s = []
    for cx, cy in HUBS:
        s += [circle(cx, cy, 48.5, 'url(#br_seen)'), circle(cx, cy, 48.5, 'url(#br_glow)')]
    return svg(defs, s)


def ring(r0, r1, fill, op):
    """Annulus around the hub sprite's centre."""
    d = ''.join(f'M{100 - r} 100 a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0 Z' for r in (r1, r0))
    return path(d, fill, fop=op, extra='fill-rule="evenodd"')


def sector(r0, r1, a0, a1, fill, op=None, **kw):
    pts = [(100 + r * math.cos(math.radians(a)), 100 + r * math.sin(math.radians(a)))
           for r, angles in ((r1, (a0, a1)), (r0, (a1, a0))) for a in angles]
    p = [f'{x:.2f} {y:.2f}' for x, y in pts]
    return path(f'M{p[0]} A{r1} {r1} 0 0 1 {p[1]} L{p[2]} A{r0} {r0} 0 0 0 {p[3]} Z', fill, op=op, **kw)


def hub():
    """Rotating sprite: translucent flange, tape-clip slot and the six drive teeth."""
    c = (100, 100)
    s = [ring(45, 100, '#b3b4a9', 0.72),
         circle(*c, 95.5, stroke='#bebfb6', sw=8, sop=0.28),
         circle(*c, 99.4, stroke='#3b3b36', sw=1.2, sop=0.65),
         circle(*c, 91.5, stroke='#d4d5cd', sw=0.9, sop=0.3),
         circle(*c, 82, stroke='#72736c', sw=12, sop=0.14),
         circle(*c, 74.5, stroke='#cbccc4', sw=1.4, sop=0.4),
         circle(*c, 72.5, stroke='#62635c', sw=1, sop=0.3),
         ring(45, 66, '#8c8d86', 0.6),
         ring(45, 54, '#9b9c94', 0.75)]
    # clip slot: a window onto the tape, with the clip's thin walls round it
    s += [sector(77, 91, 17, 53, '#33322d', 0.82),
          circle(100 + 90.5 * math.cos(math.radians(36)), 100 + 90.5 * math.sin(math.radians(36)), 3.4, '#a4a59c'),
          path(arc(*c, 75, 14, 58), stroke='#d3d4cc', sw=1.6, sop=0.5),
          path(arc(*c, 72, 20, 52), stroke='#55564f', sw=1.4, sop=0.5)]
    for a in (10, 60):
        x0, y0, x1, y1 = (100 + r * f(math.radians(a)) for r, f in
                          ((72, math.cos), (72, math.sin), (98, math.cos), (98, math.sin)))
        s.append(line(round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1), '#d0d1c9', 5.4, 0.45))
    for k in range(6):
        tooth = [path('M93 54 L107 54 L106 66 Q106 67.5 104.5 67.5 L95.5 67.5 Q94 67.5 94 66 Z', '#b4b5ac',
                      stroke='#72736c', sw=0.8),
                 line(95.2, 56, 95.8, 65.5, '#d6d7cf', 1.8, 0.75),
                 line(95, 68.6, 105.4, 68.6, '#4d4b48', 1.6, 0.4)]
        s.append(group(tooth, f'rotate({6 + 60 * k + 90} 100 100)'))
    s.append(circle(*c, 45.4, stroke='#b9bab2', sw=1.4, sop=0.75))
    return svg('', s, '0 0 200 200')


def hub_light():
    """The clear raised lips, off-centre by perspective, and their highlights."""
    c = (100.8, 94.2)
    defs = (lin('hl_lip', [(0, '#eeefe8', 0.9), (0.35, '#eeefe8', 0.35), (0.65, '#eeefe8', 0.3),
                           (1, '#eeefe8', 0.82)])
            + rad('hl_warm', [(0, '#dcd9c6', 1), (1, '#dcd9c6', 0)])
            + rad('hl_cool', [(0, '#2d2a33', 1), (1, '#2d2a33', 0)]))
    glint = lambda r, a0, a1, sw, op: [path(arc(*c, r, a0 - 6, a1 + 6), stroke='#f4f5ee', sw=sw * 2.6,
                                            sop=round(op * 0.16, 2), cap='round'),
                                       path(arc(*c, r, a0, a1), stroke='#f4f5ee', sw=sw, sop=op, cap='round')]
    s = [ell(128, 166, 52, 26, 'url(#hl_warm)', 0.24), ell(40, 118, 24, 46, 'url(#hl_cool)', 0.08),
         ell(150, 74, 30, 40, 'url(#hl_warm)', 0.14), ell(70, 42, 40, 22, 'url(#hl_cool)', 0.16),
         circle(*c, 63, stroke='#55564f', sw=3.4, sop=0.16),
         circle(*c, 61.6, stroke='#55564f', sw=1.6, sop=0.4),
         circle(*c, 59.4, stroke='url(#hl_lip)', sw=4.4, sop=0.25),
         circle(*c, 59.4, stroke='url(#hl_lip)', sw=2.2),
         circle(*c, 56.6, stroke='#73746d', sw=3.4, sop=0.24),
         circle(*c, 56.6, stroke='#73746d', sw=2, sop=0.34),
         circle(*c, 54, stroke='url(#hl_lip)', sw=1.5, sop=0.75),
         circle(*c, 52.2, stroke='#66675f', sw=2, sop=0.28),
         *glint(59.4, 205, 335, 1.5, 0.7),
         *glint(59.4, 55, 125, 1.3, 0.6),
         *glint(70, 190, 262, 1.2, 0.2),
         *glint(96, 196, 244, 1.2, 0.24),
         *glint(87, 20, 70, 0.8, 0.12),
         line(38, 40, 66, 64, '#f0f1ea', 0.9, 0.3)]
    rng = random.Random(12)
    for tone, op, n in (('#efeee0', 0.2, 260), ('#14120e', 0.16, 260)):
        d = ''
        for _ in range(n):
            r, a = rng.uniform(47, 98), rng.uniform(0, 2 * math.pi)
            d += f'M{100 + r * math.cos(a):.1f} {100 + r * math.sin(a):.1f}h{rng.choice((0.8, 1.2, 1.8))}'
        s.append(path(d, stroke=tone, sw=1, sop=op))
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- front: mouldings
def moulding(d, dark=2.6, light=1.1, dy=2.2, op=0.75, lop=0.4):
    """A moulded edge: blurred shadow line with its lit face beside it."""
    return [path(d, stroke='#23221f', sw=round(dark * 2.6, 1), sop=round(op * 0.16, 2)),
            path(d, stroke='#23221f', sw=dark, sop=round(op * 0.72, 2)),
            path(d, stroke='#e2e2da', sw=round(light * 2.8, 1), sop=round(lop * 0.24, 2),
                 extra=f'transform="translate(1 {dy})"'),
            path(d, stroke='#e2e2da', sw=light, sop=lop, extra=f'transform="translate(1 {dy})"')]


def walls():
    s = [path(OUTLINE, stroke='#55565a', sw=3)]
    # violet haze deepening towards the sides, where the eye looks through more plastic
    s += [rect(2, 190, 70, 390, 'url(#fr_violet_l)'), rect(856, 190, 70, 390, 'url(#fr_violet_r)'),
          # thick walls seen edge on: soft columns, not ruled lines
          rect(1, 12, 20, 562, 'url(#fr_wall_l)'), rect(904, 12, 23, 562, 'url(#fr_wall_r)')]
    rng = random.Random(21)
    for x, color, sw, op in ((5.8, '#c3c5c4', 1.3, 0.55), (11.8, '#cbc8b6', 1.5, 0.55), (15.5, '#222229', 1.4, 0.45),
                             (19, '#d2d2ca', 1, 0.3), (911.5, '#d4d3ca', 1.2, 0.5), (917, '#262a42', 2.4, 0.5),
                             (925, '#d6d2c0', 1.4, 0.55), (908, '#33333a', 1, 0.3)):
        y = rng.uniform(16, 40)
        while y < 560:
            n = rng.uniform(25, 120)
            wobble = rng.uniform(-0.6, 0.6)
            s += [sliver(x + wobble, y, x + rng.uniform(-0.8, 0.8), min(y + n, 570), sw * rng.uniform(0.9, 1.6),
                         color, op * rng.uniform(0.45, 1)),
                  line(x, round(y, 1), x, round(min(y + n, 570), 1), color, sw * 0.7, round(op * 0.35, 2))]
            y += n * rng.uniform(0.6, 1.1)
    s += [rect(910, 100, 3, 76, '#b9bab2', 1, op=0.2), rect(1.5, 300, 3, 60, '#b9bab2', 1, op=0.2)]
    # frame walls slanting down beside the window, doubled by their thickness
    for d, inner in (('M100 174 L78 198 L23 428 L22 500', 'M106 177 L85 201 L31 424'),
                     ('M838 168 L818 192 L885 396 L897 470', 'M831 171 L811 195 L876 398')):
        s += soft(d, '#1f1e22', 0.2, (7, 4), fill=False)
        s += moulding(d, 1.8, 1.4, 0.5, 0.36, 0.34)
        s += [path(inner, stroke='#e2e2da', sw=3, sop=0.06), path(inner, stroke='#e2e2da', sw=0.9, sop=0.2)]
    s += [path('M826 104 L866 140 L880 190', stroke='#e2e2da', sw=1, sop=0.18),
          path('M58 142 L108 90', stroke='#e2e2da', sw=1, sop=0.18),
          path('M18 161 Q38 162 46 172 L62 200', stroke='#e2e2da', sw=1, sop=0.25)]
    return s


def top_edge():
    s = [rect(6, 2, 916, 7.6, '#33353a', 2, op=0.75), line(10, 9.4, 918, 9.4, '#23262c', 1.6, 0.8),
         line(40, 12.6, 890, 12.6, '#ecebe4', 3, 0.72), line(40, 16.4, 890, 16.4, '#5a5c55', 1.4, 0.45),
         line(60, 21, 872, 21, '#d9d9d1', 1, 0.28), line(60, 24, 872, 24, '#4a4a46', 1, 0.18)]
    # the row of tiny code marks along the edge
    rng = random.Random(7)
    x = 168.0
    while x < 752:
        w = rng.uniform(1, 5)
        if rng.random() < 0.6 and not 226 < x < 250 and not 380 < x < 392:
            s.append(rect(round(x, 1), 4.4, round(w, 1), 2.6, rng.choice(('#0f1012', '#b9bab4', '#0f1012')),
                          op=round(rng.uniform(0.35, 0.8), 2)))
        x += w + rng.uniform(0.8, 3.5)
    # pale tabs breaking the top wall
    s += [path('M66 1 H119 V10.5 H66 Z', '#d6d7d2', fop=0.94), line(68, 2.5, 117, 2.5, '#f6f6f2', 1.6, 0.8),
          path('M808 1 H864 V10 H808 Z', '#bdbdb6', fop=0.85), rect(814, 2.5, 44, 5, '#77776f', 1, op=0.5),
          path('M808 1 h5 v9 h-5 Z', '#eeeee9', fop=0.9)]

    # stepped mouldings in both top corners
    left = 'M43 11 H161 V33 L128 33.5 L125 47 L49 47.5 L43 40 Z'
    s += [*soft(left, '#14141a', 0.18, (11, 7, 4), fill=False),
          path(left, 'url(#fr_plate)'), path('M50 12 H157 V29 L126 30 L121 43 L54 44 Z', '#d6d6d2', fop=0.07),
          ell(96, 20, 66, 13, 'url(#fr_light)', 0.5), ell(60, 38, 22, 16, 'url(#fr_light)', 0.25)]
    s += moulding(left, 2.8, 1.3, 2.4, 0.72, 0.5)
    s += moulding('M41 9 L41 30 L53 53 L131 52.5 L136 41 L167 40.5 L168 10', 2.2, 1.1, 2.2, 0.65, 0.38)
    s += moulding('M17 58.5 L131 60', 2, 1, 2.4, 0.55, 0.35)
    right = 'M768 14 V37 L796 37.5 L801 49.5 L873 48.5 L876 22 L868 13 Z'
    s += [*soft(right, '#14141a', 0.18, (11, 7, 4), fill=False),
          path(right, 'url(#fr_plate)'), path(right, '#e8e8e4', fop=0.08),
          path('M806 17 H868 V44 L807 45 Z', '#d6d6d2', fop=0.16),
          ell(830, 24, 62, 17, 'url(#fr_light)', 0.45), ell(866, 36, 20, 22, 'url(#fr_light)', 0.2),
          ell(815, 55, 90, 20, 'url(#fr_light)', 0.16)]
    s += moulding(right, 2.8, 1.3, 2.4, 0.72, 0.5)
    s += moulding('M762 10 L761 44 L792 44.5 L796 61 L873 60 L884 47 L886 12', 2.2, 1.1, 2.2, 0.65, 0.38)
    s += moulding('M796 62 L873 61', 1.8, 1, 2.4, 0.5, 0.35)
    s += moulding('M170 66 L760 66', 1.2, 0.9, 2, 0.07, 0.08)
    s += moulding('M886 46 L894 52 L912 52', 2, 1, 2, 0.6, 0.35)
    s += [path('M121 55 L133 59 M54 52 L64 58', stroke='#e2e2da', sw=1, sop=0.35)]

    # gloss on the raised corner plates
    for x0, y0, x1, y1, w, op in ((52, 13.5, 158, 13, 2.4, 0.85), (63, 45.5, 122, 45, 2, 0.5), (49, 16, 49, 38, 1.6, 0.4),
                                  (805, 19, 866, 17.5, 3.4, 0.85), (780, 35.5, 795, 35.5, 2, 0.6),
                                  (803, 47, 868, 46.5, 2, 0.45), (869, 18, 871, 44, 2.2, 0.5)):
        s.append(sliver(x0, y0, x1, y1, w, '#f6f6f0', op))
    s += soft('M809 21 H869 V28 L812 30 Z', '#f2f2ec', 0.3, (6, 3))
    # screw bosses
    for x, y, a in ((27.5, 27.5, 20), (899.5, 28, 130)):
        s += [circle(x, y, 22, stroke='#16171b', sw=5, sop=0.16), circle(x, y, 22, stroke='#16171b', sw=2, sop=0.3),
              path(arc(x, y, 23.5, a, a + 110), stroke='#eeeee8', sw=4, sop=0.14, cap='round'),
              path(arc(x, y, 23, a + 12, a + 96), stroke='#eeeee8', sw=1.4, sop=0.55, cap='round')]

    # ejector-pin dimples
    for x, y, r, op in ((91.5, 29, 11.5, 0.9), (33.5, 71.5, 12.5, 0.8), (464, 31, 12, 1.0), (836, 29.5, 11.5, 0.7),
                        (893.5, 71.5, 12, 0.8)):
        s += [circle(x, y, r, '#dcdcd6', fop=0.07 * op),
              path(arc(x, y, r, 180, 300), stroke='#eeeee8', sw=1.5, sop=round(0.5 * op, 2), cap='round'),
              path(arc(x, y, r, 0, 130), stroke='#e4e4de', sw=1.1, sop=round(0.4 * op, 2), cap='round'),
              path(arc(x, y, r, 130, 180), stroke='#3a3a37', sw=1.4, sop=round(0.4 * op, 2)),
              path(arc(x, y, r + 1.4, 190, 290), stroke='#3a3a37', sw=1.2, sop=round(0.3 * op, 2))]
    s += [path('M26 92 Q40 84 38 66', stroke='#3a3a37', sw=1.2, sop=0.3),
          line(24, 60, 40, 78, '#e2e2da', 1, 0.2)]
    return s


def screw(cx, cy, head):
    s = [circle(cx, cy, 17, '#1b1d1a'),
         circle(cx, cy, 17.8, stroke='#55564f', sw=1.4, sop=0.65),
         circle(cx, cy, 13.4, stroke='#0a0b09', sw=3.4),
         circle(cx + 0.6, cy - 0.8, 9.8, 'url(#fr_head)', stroke='#55564e', sw=1, sop=0.7),
         path(arc(cx, cy, 8.4, 200, 310), stroke='#9a9c90', sw=1.5, sop=0.55, cap='round'),
         path(arc(cx, cy, 15.6, 40, 110), stroke='#8a8c82', sw=0.9, sop=0.4, cap='round')]
    if head == 'hex':
        s.append(path(f'M{cx - 4} {cy - 1} l2.5 -3.5 h4.5 l2.5 3.8 l-2.5 3.8 h-4.6 Z', '#0d0e0b', op=0.85))
    elif head == 'slot':
        s += [line(cx - 8.5, cy + 0.5, cx + 9, cy - 0.5, '#0a0b09', 3, 0.9, 'round'),
              line(cx - 7, cy + 3, cx + 7, cy + 2.2, '#8f9186', 1, 0.5, 'round')]
    elif head == 'ring':
        s += [circle(cx, cy, 6.4, '#1c1e19', stroke='#6a6c62', sw=1.3, sop=0.6)]
    else:
        s += [path(f'M{cx - 5} {cy - 4} l6 -2 l5 4 l-1 6 l-6 3 l-5 -5 Z', '#46483f', stroke='#0c0d0a', sw=1.4),
              path(f'M{cx - 1} {cy + 2} q5 -1 5 4 q-1 3 -5 2', stroke='#a9ab9f', sw=1.3, sop=0.7)]
    return s


# ---------------------------------------------------------------- front: bay
def capstan(cx, cy, dash):
    s = [circle(cx, cy, 26, '#d8d8d2', fop=0.07),
         circle(cx, cy, 26, stroke='#33322f', sw=2.2, sop=0.5),
         path(arc(cx, cy, 24, 20, 170), stroke='#e0e0d8', sw=1.5, sop=0.55),
         path(arc(cx, cy, 24, 190, 330), stroke='#d0d0c8', sw=1, sop=0.3),
         circle(cx, cy, 17, stroke='#2f2e2b', sw=1.6, sop=0.45),
         circle(cx, cy, 15.4, stroke='#dadad2', sw=1, sop=0.4),
         circle(cx + 1, cy, 10, '#2c2a2e', op=0.88),
         path(arc(cx + 1, cy, 10, 10, 120), stroke='#c9c8c0', sw=1, sop=0.5)]
    x = cx + dash * 29
    s += [line(x, cy + 2.5, x + dash * 15, cy + 2.5, '#e4e4dc', 2.6, 0.5, 'round'),
          line(x, cy + 0.2, x + dash * 15, cy + 0.2, '#2c2b28', 1.4, 0.5)]
    return s


def bay():
    s = [line(17, 437.5, 171, 437.5, '#d0d0c8', 1, 0.07), line(756, 437.5, 912, 437.5, '#d0d0c8', 1, 0.07)]
    s += [line(19, 440, 171, 440, '#1c1b1a', 2.4, 0.16), line(757, 440, 884, 440, '#1c1b1a', 2.4, 0.08),
          # rounded outline of the recess in the right wing, and the light it catches
          *soft('M808 467 Q866 432 890 377 Q899 355 914 352 L914 420 Q884 470 830 486 Z', '#dcdbd0', 0.13, (7, 4)),
          path('M808 467 Q866 432 890 377 Q899 355 914 352', stroke='#efeee6', sw=4, sop=0.1),
          path('M808 467 Q866 432 890 377 Q899 355 914 352', stroke='#efeee6', sw=1.2, sop=0.42)]
    s += capstan(38, 471.5, 1) + capstan(885.5, 472, -1)
    # moulded side letter
    b = ('M119 441 H139 Q151 442 151 452 Q151 458 145 461 Q153 464 153 472 Q152 482 140 483 H119 Z '
         'M127 448 V458 H137 Q143 457 143 453 Q143 448 137 448 Z M127 465 V476 H138 Q144 475 144 470 '
         'Q144 465 138 465 Z')
    s += [path(b, stroke='#2b2a27', sw=1.6, sop=0.45, extra='transform="translate(-1.2 -1.2)"'),
          path(b, '#d6d6ce', fop=0.17, stroke='#e6e6de', sw=0.9, sop=0.4, extra='fill-rule="evenodd"')]

    # raised trapezoid in front of the heads
    trap = 'M185 442 H742 Q754 442 756 452 L786 585 H139 L170 452 Q172 442 185 442 Z'
    s += soft(trap, '#0f0f12', 0.12, (13, 8, 4), fill=False)
    s.append(path(trap, '#1c1b1c', fop=0.12))
    s.append(path('M188 458 H740 L752 500 H176 Z', 'url(#fr_upper)'))
    s.append(path('M164 522 H764 L784 578 H142 Z', 'url(#fr_lower)'))
    # haze in the thick clear plastic
    s += [ell(x, y, rx, ry, f'url(#fr_{kind})', op) for x, y, rx, ry, kind, op in (
        (330, 478, 90, 24, 'dim', 0.3), (620, 476, 120, 22, 'light', 0.13), (210, 545, 60, 34, 'light', 0.17),
        (730, 540, 70, 36, 'light', 0.12), (465, 538, 120, 30, 'dim', 0.18), (260, 490, 70, 16, 'light', 0.1),
        (700, 492, 60, 20, 'dim', 0.24), (400, 570, 150, 10, 'light', 0.2))]
    s += [line(183, 444, 744, 444, '#d6d4cc', 4, 0.12), line(183, 444, 744, 444, '#d6d4cc', 1.3, 0.4),
          *soft('M178 449.5 H750 V457.5 H178 Z', '#17181b', 0.6, (5, 2.5)),
          line(178, 459.5, 750, 459.5, '#d8d6ce', 1.1, 0.3),
          line(200, 446.4, 600, 446.4, '#b78f9c', 1, 0.28), line(420, 441.8, 720, 441.8, '#93a6b4', 1, 0.22)]
    # the dark slot, and the step below it
    s += [*soft('M162 520 Q200 506 232 500 Q300 495 394 497 H576 Q600 498 622 511 L768 513 L770 520 L612 521 '
                'L584 515 H312 L258 518 Z', '#141518', 0.68, (7, 4.5, 2)),
          *soft('M354 499 H568 V507 H354 Z', '#141518', 0.34, (6, 3)),
          line(168, 522.5, 310, 522.5, '#d4d2c8', 1.2, 0.35), line(622, 524, 768, 524, '#d4d2c8', 1.2, 0.35)]

    # fine horizontal ribs moulded over the whole trapezoid, each catching light unevenly
    rng = random.Random(31)
    lights, darks = {0.1: '', 0.18: '', 0.29: ''}, {0.12: '', 0.2: '', 0.3: ''}
    y = 463.0
    while y < 583:
        x, x1 = 184 - (y - 463) * 0.35, 746 + (y - 463) * 0.31
        faint = 498 < y < 512
        while x < x1:
            n = min(rng.uniform(18, 110), x1 - x)
            dy = rng.uniform(-0.25, 0.25)
            lights[rng.choice((0.1, 0.1) if faint else (0.1, 0.18, 0.18, 0.29))] += f'M{x:.0f} {y + dy:.1f}h{n:.0f}'
            if not faint:
                darks[rng.choice((0.12, 0.2, 0.2, 0.3))] += f'M{x:.0f} {y + 2.2 + dy:.1f}h{n:.0f}'
            x += n
        y += 4.8
    s += [path(d, stroke='#dedbd0', sw=1.2, sop=op) for op, d in lights.items()]
    s += [path(d, stroke='#0d0d0f', sw=1.9, sop=op) for op, d in darks.items()]
    s += [path(d, stroke='#dedbd0', sw=3.4, sop=0.03) for d in lights.values()]
    # the two round pin holes
    for cx in (240, 683.5):
        s += [path(f'M{cx - 27} 522 H{cx + 27} L{cx + 19} 537 H{cx - 19} Z', '#151513', fop=0.6),
              circle(cx, 550, 22, '#8a8684', fop=0.6), ell(cx - 5, 543, 15, 13, 'url(#fr_light)', 0.2),
              circle(cx, 550, 22, stroke='#201f1d', sw=2, sop=0.55),
              path(arc(cx, 550, 21, 20, 150), stroke='#dbd8d0', sw=1.4, sop=0.55),
              path(arc(cx, 550, 21, 190, 320), stroke='#c9c6be', sw=1, sop=0.35)]
    # square openings either side of the head window
    for x, ix in ((310, 319.5), (557.5, 574)):
        s += [rect(x, 512, 61.5, 53, '#cfccc4', 10, op=0.08, stroke='#dedbd3', sw=1.2, sop=0.35),
              rect(ix - 4, 518.5, 40, 39.5, '#2b2a28', 12, op=0.22),
              rect(ix - 2, 520.5, 36, 35.5, '#2b2a28', 10, op=0.65),
              rect(ix, 522.5, 32, 31.5, '#8a8785', 9), ell(ix + 18, 541, 14, 14, 'url(#fr_light)', 0.35),
              path(f'M{x + 5} 556 Q{x + 8} 566 {x + 19} 565.5 H{x + 44}', stroke='#f6f0d8', sw=5, sop=0.18,
                   cap='round'),
              path(f'M{x + 7} 559 Q{x + 11} 565.5 {x + 21} 565 H{x + 36}', stroke='#fbf6e0', sw=1.6, sop=0.85,
                   cap='round'),
              path(f'M{x + 3} 552 Q{x + 5} 565 {x + 17} 565 H{x + 46} Q{x + 58} 564 {x + 60} 552',
                   stroke='#eeebe2', sw=2, sop=0.65)]
    s += [rect(322, 528, 4, 24, '#2a2927', 2, op=0.65)]
    # posts and the head window itself
    for x, w in ((366, 14), (384.5, 11), (529, 13), (544.5, 13)):
        s += [rect(x - 2.5, 511, w + 5, 59, '#131311', 4, op=0.16), rect(x, 513, w, 55, '#131311', 2, op=0.45),
              line(x + w + 0.8, 515, x + w + 0.8, 566, '#cfccc2', 0.9, 0.3)]
    s += [rect(396, 520, 133, 48, '#191916', 3, op=0.33),
          line(384, 516, 545, 516, '#dcd9cf', 1.6, 0.4), line(396, 564, 529, 564, '#c9c6bc', 1, 0.3)]
    for x in (405, 499):
        s += [rect(x, 509, 18, 10, '#2a2825', 3, op=0.6), rect(x + 2, 511, 13, 5, '#c9c5b8', 2, op=0.75)]
    # spring pad holder seen end on
    s += [path('M460 462 Q465 458 470 462 L472 470 L479 478 L480 494 L474 499 H455 L443 494 L444 478 L457 470 Z',
               '#181816', fop=0.88),
          ell(464, 484, 8.4, 11, '#77736c'),
          path(arc(464, 484, 7, 20, 150), stroke='#bfbbb0', sw=1.2, sop=0.6)]
    # arch over it, on the edge of the window
    s += [path('M445 439 Q452 421 466 421 Q478 422 486 439', stroke='#d5d2c9', sw=1.4, sop=0.55),
          line(442, 440.5, 490, 440.5, '#7c4a50', 2, 0.45)]

    # toothed ends of the ribs
    for x0, x1, y0, y1 in ((178, 158, 466, 512), (163, 147, 522, 572), (744, 756, 466, 512), (757, 772, 522, 572)):
        y = y0 + 0.5
        while y < y1:
            x = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
            s += [rect(round(x - 6.5, 1), round(y - 0.9, 1), 14, 4.7, '#121210', 2, op=0.18),
                  rect(round(x - 5, 1), round(y, 1), 11, 2.9, '#121210', 1, op=0.55)]
            y += 4.8
    for d in ('M185 443 Q173 443 171 453 L140 585', 'M742 443 Q754 443 756 453 L785 585'):
        s += [path(d, stroke='#d8d6cc', sw=1.5, sop=0.5),
              path(d, stroke='#161613', sw=3, sop=0.6, extra=f'transform="translate({4 if d[1] == "1" else -4} 2)"')]
    # lower edge
    s += [line(30, 569.5, 898, 569.5, '#d6d3c8', 1.4, 0.38), line(24, 574.5, 904, 574.5, '#24252a', 3, 0.6),
          line(22, 581.5, 906, 581.5, '#d0cdc4', 1.6, 0.45),
          line(150, 578, 776, 578, '#201f22', 4, 0.45),
          rect(136, 571, 12, 13, '#131311', 1, op=0.7), rect(776, 571, 12, 13, '#131311', 1, op=0.7),
          rect(352, 570, 44, 10, '#151513', op=0.6), rect(527, 570, 34, 10, '#151513', op=0.6),
          rect(396, 572, 131, 3, '#e8e5da', op=0.4),
          # the bottom edge turns blue-grey
          rect(20, 570.5, 888, 12, '#3a4666', op=0.2), line(34, 583.5, 894, 583.5, '#e6e4da', 1.2, 0.35),
          *[sliver(x, y, x + n, y, 1.8, '#fbf8ea', op) for x, y, n, op in (
              (150, 581, 130, 0.5), (352, 569.5, 90, 0.4), (560, 581.5, 160, 0.55), (420, 523, 90, 0.35))]]
    # faint moulded marks
    for x, y, w, op in ((722, 541, 6, 0.45), (727, 537, 5, 0.25), (718, 545, 4, 0.3)):
        s.append(path(f'M{x} {y} l{w * 0.6:.1f} -3 l{w * 0.5:.1f} 2 l-{w * 0.4:.1f} 3 Z', '#dedbd0', op=op))
    return s


# ---------------------------------------------------------------- front: glare
def glare_fill(name, color, stops):
    return lin(name, [(o, color, per_layer(a)) for o, a in stops], 19, 0, 909, 0).replace(
        '<linearGradient ', '<linearGradient gradientUnits="userSpaceOnUse" ')


def glare():
    s = []
    s += feathered(((108, 113), (420, 112.5), (838, 110.5)),
                   ((68, 147), (92, 148), (210, 145), (330, 144), (470, 141), (640, 138), (760, 136), (862, 136)),
                   'url(#fr_band_a)', 3.2)
    s += feathered(((20, 190.5), (300, 190), (640, 188.5), (908, 188)),
                   ((20, 207), (260, 208), (560, 206), (908, 205.5)), 'url(#fr_band_b)', 3.6)
    s += feathered(((20, 358), (500, 357), (908, 355)), ((20, 373), (500, 374), (908, 371)), 'url(#fr_band_c)', 5)
    # uneven strength along each band, and the faint lines that border them
    for x, y, rx, ry, kind, op in (
            (180, 124, 70, 11, 'light', 0.18), (352, 134, 90, 9, 'dim', 0.1), (520, 120, 120, 10, 'light', 0.2),
            (720, 129, 80, 9, 'dim', 0.12), (90, 199, 60, 9, 'light', 0.2), (300, 201, 90, 8, 'dim', 0.12),
            (620, 196, 130, 8, 'light', 0.17), (820, 200, 70, 9, 'dim', 0.1), (470, 366, 70, 9, 'light', 0.22),
            (330, 367, 80, 8, 'dim', 0.18), (800, 363, 60, 9, 'light', 0.25)):
        s.append(ell(x, y, rx, ry, f'url(#fr_{kind})', op))
    for d, color, sw, op in (('M112 111.5 Q300 111 446 112 L480 112 Q640 109 836 108.5', '#3b3a36', 1.5, 0.16),
                             ('M96 150 Q330 146 560 142 L858 139', '#3b3a36', 2, 0.15),
                             ('M22 211 Q300 212 906 209', '#3b3a36', 1.6, 0.12),
                             ('M20 353 Q500 351 908 350', '#dcdad0', 1.2, 0.14),
                             ('M60 378 Q300 381 620 377', '#dcdad0', 2.2, 0.08)):
        s += soft(d, color, op * 1.6, (sw * 3, sw), fill=False)
    # broad soft sheen
    s += [line(30, 367, 900, 365, '#d6d6ce', 20, 0.03),
          ell(470, 128, 150, 22, 'url(#fr_light)', 0.14),
          ell(600, 366, 110, 14, 'url(#fr_light)', 0.16),
          ell(864, 120, 40, 26, 'url(#fr_dim)', 0.14)]
    brush = random.Random(5)
    for _ in range(30):
        x, y = brush.uniform(784, 902), brush.uniform(180, 330)
        n, sw = brush.uniform(80, 190), brush.uniform(3, 11)
        color = brush.choice(('#e6e7df', '#e6e7df', '#222226'))
        d = f'M{x:.0f} {y:.0f}l{brush.uniform(0, 6):.0f} {n:.0f}'
        s += [path(d, stroke=color, sw=round(sw * k, 1), sop=0.022, cap='round') for k in (1, 0.62, 0.3)]
    for _ in range(40):
        x, y = brush.uniform(790, 906), brush.uniform(190, 400)
        s.append(line(round(x), round(y), round(x + 2), round(y + brush.uniform(8, 40)), '#e6e7df', 0.6,
                      round(brush.uniform(0.07, 0.16), 2)))
    # window shapes mirrored in the clear plastic
    s += [path('M150 341 Q190 408 268 430', stroke='#d8d8d0', sw=1, sop=0.1),
          path('M152 352 Q200 420 300 436', stroke='#0f0f0c', sw=2, sop=0.16),
          path('M455 150 C440 240 450 330 400 425', stroke='#d8d8d0', sw=16, sop=0.035),
          path(arc(268, 272, 150, 40, 130), stroke='#0f0f0c', sw=2, sop=0.18),
          path(arc(659, 272, 142, 50, 125), stroke='#0f0f0c', sw=2, sop=0.14)]
    # mirrored print, too blurred to read
    rng = random.Random(3)
    for x0, x1, y, op in ((430, 560, 423, 0.42), (772, 858, 421, 0.34), (100, 150, 424, 0.14)):
        x = x0
        while x < x1:
            w = rng.uniform(4, 10)
            if rng.random() < 0.85:
                parts = (f'M{x:.1f} {y - 6}v7', f'M{x:.1f} {y - 6}h{w * 0.8:.1f}', f'M{x:.1f} {y}h{w * 0.7:.1f}',
                         f'M{x + w * 0.7:.1f} {y - 5}q{-w * 0.8:.1f} 1 0 5', f'M{x + w * 0.2:.1f} {y - 6}l{w * 0.5:.1f} 7')
                d = ''.join(rng.sample(parts, 2))
                s += [path(d, stroke='#1b1a17', sw=5.6, sop=round(op * 0.17, 2), cap='round'),
                      path(d, stroke='#1b1a17', sw=3, sop=round(op * 0.27, 2), cap='round')]
            x += w + 2.5
    return s


# ---------------------------------------------------------------- front: print
def specks(rng, box, n, size, tone, op):
    x0, y0, x1, y1 = box
    d = ''.join(f'M{rng.uniform(x0, x1):.0f} {rng.uniform(y0, y1):.0f}h{rng.choice((1, 1.6, 2.4)) * size:.1f}'
                for _ in range(n))
    return path(d, stroke=tone, sw=size, sop=op)


def foil(name, shapes, box, px):
    """Uneven gold foil: worn patches and specks kept inside the lettering.

    box is the lettering's bounding box and px the size of one art unit in its coordinates.
    """
    rng = random.Random(name)
    x0, y0, x1, y1 = box
    area = (x1 - x0) * (y1 - y0) / px ** 2
    clip = ''.join(f'<path d="{d}" clip-rule="evenodd"/>' for d in shapes)
    body = []
    for _ in range(int(area / 160) + 3):
        body.append(ell(round(rng.uniform(x0, x1)), round(rng.uniform(y0, y1)), round(rng.uniform(4, 11) * px),
                        round(rng.uniform(3, 7) * px), f'url(#fr_{rng.choice(("foil_hi", "foil_lo"))})',
                        round(rng.uniform(0.07, 0.22), 2)))
    body += [specks(rng, box, int(area / 40), round(1.1 * px, 1), tone, op)
             for tone, op in (('#fff4c4', 0.22), ('#6d5524', 0.24), ('#a8873e', 0.2))]
    return [f'<clipPath id="fr_cp_{name}">{clip}</clipPath>', group(body, clip=f'fr_cp_{name}')]


def gold(origin, shapes, box, name, shadow=True, halo=1.5):
    """Gold foil lettering traced in a zoomed view, with its dark edge and ghost on the shell behind."""
    x, y, k = origin
    s = []
    if shadow:
        s += [path(d, '#3f3018', fop=0.17, extra=f'transform="translate({3 * k} {7 * k})" fill-rule="evenodd"')
              for d in shapes]
    s += [path(d, stroke='#121008', sw=round(halo * 3.4 * k, 1), sop=0.24,
               extra=f'transform="translate({0.5 * k} {0.9 * k})"') for d in shapes]
    s += [path(d, stroke='#121008', sw=round(halo * 1.8 * k, 1), sop=0.78,
               extra=f'transform="translate({0.5 * k} {0.9 * k})"') for d in shapes]
    s += [path(d, 'url(#fr_gold)', stroke='#e4d08e', sw=round(0.7 * k, 1), sop=0.7,
               extra='fill-rule="evenodd"') for d in shapes]
    s += foil(name, shapes, box, k)
    return zoom(x, y, k, s)


def philips():
    left = [
        'M35 72 H240 C325 78 385 140 385 225 C385 320 325 385 240 385 H158 V485 H30 Z '
        'M160 170 V290 H215 C245 286 256 258 254 230 C250 195 225 172 190 170 Z',
        'M422 68 H548 V208 H645 V68 H772 V484 H645 V325 H548 V484 H420 Z',
        'M860 68 H982 L984 484 H858 Z',
    ]
    right = [
        'M-5 68 H115 L118 380 H230 V487 H-5 Z',
        'M268 68 H398 V487 H266 Z',
        'M480 68 H700 C780 75 833 148 832 232 C830 322 765 395 665 400 H610 V490 H478 Z '
        'M612 170 V285 H650 C680 282 698 258 696 228 C694 192 670 172 635 170 Z',
        'M1115 66 L1117 178 H1030 C995 175 985 198 1020 212 C1105 242 1165 295 1165 368 C1163 445 1100 492 990 498 '
        'H865 V380 H985 C1025 382 1038 358 990 343 C900 315 852 265 855 190 C862 108 925 66 1005 66 Z',
    ]
    return [gold((40, 148, 12), left, (28, 66, 985, 488), 'phi'),
            gold((130, 148, 12), right, (-6, 64, 1168, 500), 'lips')]


def side_and_length():
    b = ('M35 52 C150 62 290 58 372 70 C455 88 496 135 490 195 C485 238 462 264 422 284 C488 302 522 352 520 420 '
         'C516 505 462 566 370 578 C260 588 135 570 30 578 V566 C55 556 62 535 62 500 L60 130 C58 88 52 72 35 64 Z '
         'M245 148 C290 148 310 170 308 198 C306 232 280 250 245 248 Z '
         'M240 335 C310 333 348 368 348 415 C346 466 302 497 240 495 Z')
    nine = ('M230 74 C355 72 446 168 446 270 C448 372 395 465 320 532 C255 590 180 620 115 626 L108 606 '
            'C150 592 200 558 245 515 C282 482 306 452 318 420 C285 436 245 442 200 438 C110 428 58 362 58 270 '
            'C60 158 135 78 230 74 Z M232 145 C185 147 150 186 150 245 C150 302 180 348 235 362 C275 370 312 362 '
            '325 352 C340 330 346 305 345 275 C343 202 300 143 232 145 Z')
    zero = ('M676 74 C795 76 880 198 880 346 C878 502 790 628 678 628 C562 626 470 512 470 365 '
            'C472 215 562 76 676 74 Z M678 148 C620 149 578 240 576 355 C576 456 622 540 678 540 '
            'C736 540 778 450 778 345 C778 240 735 149 678 148 Z')
    return [gold((40, 232, 12), [b], (30, 50, 522, 580), 'side', halo=1.2),
            gold((812, 232, 12), [nine, zero], (56, 72, 882, 630), 'len', halo=0.9)]


def cd_one():
    c = ('M555 22 C525 12 482 8 440 13 C345 28 280 100 280 192 C282 290 360 362 450 368 C498 370 532 364 558 353 '
         'L582 288 L573 290 C545 318 505 332 462 330 C400 322 348 262 348 185 C350 100 400 48 462 46 '
         'C500 45 532 58 555 78 Z')
    d = ('M621 19 L722 16 C852 15 936 88 936 180 C935 286 842 358 702 358 L617 357 C629 345 632 332 632 310 '
         'L634 62 C634 38 630 28 621 19 Z '
         'M691 62 C700 55 712 54 727 55 C822 58 876 112 876 185 C876 268 815 318 722 315 L690 312 Z')
    s = []
    # the moulded dots run under the lettering
    for x in (368.8, 416, 439.3, 462.3, 486, 509.2, 556.2):
        s += [circle(x, 263, 4.2, '#0f0e0b'), circle(x, 263, 4.2, stroke='#55554d', sw=0.8, sop=0.6),
              circle(x + 0.7, 263.6, 1.1, '#b9b8ac', op=0.6)]
    s.append(gold((310, 195, 4), [c, d], (278, 8, 938, 372), 'cd', shadow=False, halo=1.3))

    letters = [
        'M392 454 C420 454 439 473 439 497 C439 522 420 540 392 540 C364 540 345 522 345 497 C345 473 364 454 392 454 Z '
        'M392 465 C378 465 370 479 370 497 C370 516 378 529 392 529 C406 529 414 516 414 497 C414 479 406 465 392 465 Z',
        'M586 458 H613 L647 507 V470 L638 458 H663 L656 468 V538 H647 L600 470 V528 L608 537 H585 L592 528 V466 Z',
        'M818 458 H861 L864 479 L857 479 C854 469 848 466 838 466 H836 V491 H846 L852 484 V507 L846 499 H836 V529 '
        'H846 C856 528 862 522 867 513 L864 537 H818 L823 529 V466 Z',
    ]
    plate = 'M221 433 L992 432 L993 561 L220 560 Z'
    s.append(gold((310, 195, 4), [plate], (220, 432, 993, 561), 'plate', shadow=False, halo=1.3))
    s.append(zoom(310, 195, 4, [path(d, '#17130c', stroke='#17130c', sw=2, extra='fill-rule="evenodd"')
                                for d in letters]))
    return s


_gill = TTFont(FONTS + 'GillSans.ttc', fontNumber=1)
_glyphs, _cmap = _gill.getGlyphSet(), _gill.getBestCmap()


def spaced(text, x0, x1, base, cap, sw):
    """Gill Sans Bold letterspaced so that its ink runs exactly from x0 to x1."""
    names = [_cmap[ord(ch)] for ch in text]
    boxes = []
    for name in names + [_cmap[ord('H')]]:
        pen = BoundsPen(_glyphs)
        _glyphs[name].draw(pen)
        boxes.append(pen.bounds)
    k = cap / boxes.pop()[3]
    advances = [_glyphs[n].width * k for n in names]
    ink = sum(advances[:-1]) + boxes[-1][2] * k - boxes[0][0] * k
    track = (x1 - x0 - ink) / max(len(text) - 1, 1)
    x = x0 - boxes[0][0] * k
    out = []
    for name, advance in zip(names, advances):
        pen = SVGPathPen(_glyphs, lambda v: f'{v:.1f}')
        _glyphs[name].draw(TransformPen(pen, Transform().translate(x, base).scale(k, -k)))
        out.append(pen.getCommands())
        x += advance + track
    return ''.join(out)


def small_print():
    line_ = [spaced(*spec) for spec in (
        ('FERRO', 40.5, 137, 408.4, 15.8, 0),
        ('NORMAL', 254, 383.5, 408.8, 15.8, 0),
        ('POSITION', 402.5, 548.5, 409, 15.8, 0),
        ('TYPE', 567.5, 641, 409, 15.8, 0),
        ('I', 661, 666.5, 409, 15.8, 0),
        ('120', 751, 787.5, 408.8, 15.8, 0),
        ('µs', 804.5, 832.5, 408.6, 16.4, 0),
        ('EQ', 849.5, 886.5, 408.4, 15.8, 0),
    )]
    line_.append('M703 393.8 L720 401.6 L703 409.2 Z')
    s = [path(d, stroke='#121008', sw=2.4, sop=0.72, extra='transform="translate(0.5 0.8)"') for d in line_]
    s += [path(d, '#d9c281') for d in line_]
    s += foil('small', line_, (40, 391, 888, 416), 1)
    return s


def brackets():
    """Gold corner marks, each with its ghost on the shell behind."""
    s = []
    for x, y, dx, dy in ((50.3, 68.2, 1, 1), (50.3, 124.2, 1, -1), (878, 69, -1, 1), (878, 124.4, -1, -1)):
        d = f'M{x} {y} h{21 * dx} v{3 * dy} h{-18 * dx} v{18 * dy} h{-3 * dx} Z'
        s += [path(d, '#4a3417', fop=0.28, extra=f'transform="translate({4 * dx} {8})"'),
              path(d, stroke='#2a2312', sw=1.4, sop=0.45),
              path(d, '#dcc17a')]
    return s


def faint_print():
    """The other side's print, seen from behind through the shell."""
    s = [rect(802 - d, 163 - d / 2, 76 + 2 * d, 22 + d, '#8a6a34', 4 + d, op=0.045) for d in (0, 2, 4)]
    s.append(rect(804, 164, 72, 4.5, '#6f4f20', 2, op=0.15))
    for x, w in ((809, 6), (821, 9), (836, 5), (846, 8), (861, 7)):
        s.append(rect(x, 170, w, 13, '#b28c46', 2.5, op=0.11))
    return s


# ---------------------------------------------------------------- front: wear
def speckle(rng, count, tones, box=(6, 6, 921, 581)):
    """Fine grain in uneven drifts. One path per (colour, opacity, width) tone, relative moves to stay small."""
    x0, y0, x1, y1 = box
    waves = [(rng.uniform(0.01, 0.07), rng.uniform(0.01, 0.09), rng.uniform(0, 6.3)) for _ in range(5)]
    out = []
    for color, op, sw, share in tones:
        pts = []
        while len(pts) < count * share:
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if rng.random() < 0.6 + 0.16 * sum(math.sin(x * a + y * b + p) for a, b, p in waves[:3]):
                pts.append((int(x), int(y)))
        # boustrophedon over narrow rows keeps every move short
        pts.sort(key=lambda q: (q[1] // 5, q[0] if q[1] // 5 % 2 else -q[0]))
        d, px, py = [], 0, 0
        for x, y in pts:
            n, vertical = rng.choice((1, 1, 1, 1, 2, 2)), rng.random() < 0.3
            d.append(f'm{x - px} {y - py}{"v" if vertical else "h"}{n}')
            px, py = (x, y + n) if vertical else (x + n, y)
        out.append(path(''.join(d).replace(' -', '-'), stroke=color, sw=sw, sop=op))
    return out


def surface():
    """Wear and grain. Seeded, so output is reproducible."""
    rng = random.Random(90)
    s = []
    for x, y, rx, ry, kind, op in (
            (200, 40, 130, 24, 'light', 0.07), (330, 300, 30, 100, 'dim', 0.12), (660, 45, 120, 30, 'light', 0.06),
            (60, 260, 26, 90, 'dim', 0.12), (860, 330, 40, 90, 'light', 0.07), (100, 490, 90, 60, 'light', 0.05),
            (790, 520, 60, 70, 'dim', 0.14), (400, 420, 160, 22, 'dim', 0.12)):
        s.append(ell(x, y, rx, ry, f'url(#fr_{kind})', op))
    # cloudy haze of the moulding
    for _ in range(190):
        x, y = rng.uniform(16, 912), rng.uniform(14, 572)
        s.append(ell(round(x), round(y), round(rng.uniform(7, 38)), round(rng.uniform(4, 18)),
                     f'url(#fr_{rng.choice(("light", "dim"))})', round(rng.uniform(0.025, 0.085), 3)))

    # hairline scratches (x, y, dx, dy, bow, opacity)
    for x, y, dx, dy, bow, op in (
            (23, 25, 12, -12, 0, 0.5), (235, 50, -14, 14, 0, 0.35), (66, 70, 40, 48, 3, 0.2),
            (620, 250, 50, -62, 2, 0.09), (700, 200, 14, -38, 1, 0.22), (762, 128, 18, -32, 1, 0.16),
            (720, 178, -22, 46, -2, 0.1), (20, 356, 44, 30, -8, 0.4), (188, 200, 40, 36, -3, 0.25),
            (822, 96, 3, 82, 1, 0.14), (850, 110, -2, 60, 0, 0.1), (884, 300, 4, 90, 1, 0.12),
            (262, 14, -20, 12, 0, 0.5), (524, 160, 30, -6, 2, 0.1), (130, 250, 6, 54, -2, 0.08),
            (330, 380, 52, 3, -1, 0.12), (590, 118, 30, 20, 2, 0.12), (706, 470, 14, -22, 1, 0.2),
            (470, 572, 60, 2, -2, 0.2), (150, 330, 20, 26, 2, 0.08), (590, 140, 2, 44, 1, 0.16),
            (601, 132, 3, 58, -1, 0.1), (300, 30, -16, 34, 1, 0.14), (352, 66, 10, -26, 0, 0.12)):
        s.append(path(f'M{x} {y} q{dx / 2} {dy / 2 + bow} {dx} {dy}', stroke='#e6e7de', sw=0.65, sop=op,
                      cap='round'))
    # short irregular nicks, bunched where the shell is handled
    nicks = {('#eceade', 0.13): '', ('#eceade', 0.07): '', ('#141210', 0.12): ''}
    for cx, cy, spread, n in ((120, 150, 60, 50), (560, 150, 110, 60), (760, 120, 60, 40), (250, 330, 90, 45),
                              (600, 320, 40, 25), (110, 450, 50, 40), (810, 500, 55, 45), (460, 40, 200, 50),
                              (866, 260, 30, 40), (45, 250, 20, 30)):
        base = rng.uniform(-1.4, 1.4)
        for _ in range(n):
            x, y = rng.gauss(cx, spread), rng.gauss(cy, spread * 0.5)
            a, m = base + rng.gauss(0, 0.5), rng.uniform(1.2, 8)
            nicks[rng.choice(list(nicks))] += f'M{x:.0f} {y:.0f}l{m * math.cos(a):.1f} {m * math.sin(a):.1f}'
    s += [path(d, stroke=color, sw=0.6, sop=op) for (color, op), d in nicks.items()]
    # broken gloss along ledges
    for y, x0, x1, strength in ((12, 130, 800, 0.5), (437.5, 20, 170, 0.18), (437.5, 760, 905, 0.18),
                                (451, 185, 742, 0.25), (569, 30, 898, 0.4), (580.5, 30, 898, 0.4),
                                (23, 90, 760, 0.24), (63, 30, 900, 0.16)):
        x = x0
        while x < x1:
            n = rng.uniform(6, 50)
            if rng.random() < 0.5:
                s.append(sliver(x, y, min(x + n, x1), y + rng.uniform(-0.4, 0.4), rng.uniform(0.6, 1.4),
                                '#f2f2ea', strength * rng.uniform(0.3, 1)))
            x += n + rng.uniform(3, 30)
    for x, y, r, op in ((136.5, 268, 1.6, 0.6), (150, 342, 1.2, 0.4), (262, 411, 1.2, 0.5), (43, 47, 1.4, 0.7),
                        (622, 24, 1.4, 0.6), (636, 40, 1.8, 0.6), (771, 92, 1.4, 0.6), (780, 94, 1, 0.5),
                        (705, 176, 1.1, 0.5), (896, 245, 1.2, 0.5), (32, 300, 1.4, 0.6), (290, 556, 1.2, 0.5)):
        s += [circle(x, y, r * 2, '#d9d9d0', op=round(op * 0.18, 2)), circle(x + r * 0.7, y + r * 0.8, r, '#0b0a09',
                                                                            op=round(op * 0.4, 2)),
              circle(x, y, r * 0.85, '#f1f2ea', op=op)]
    # dust and pits: a lit speck with its shadow just below and to the right
    for lit, shade, n in ((0.34, 0.28, 120), (0.16, 0.16, 430)):
        hi, lo = '', ''
        for _ in range(n):
            x, y, w = rng.uniform(12, 916), rng.uniform(10, 578), rng.choice((0.7, 0.9, 1.3, 1.8))
            hi += f'M{x:.1f} {y:.1f}h{w}'
            lo += f'M{x + 0.9:.1f} {y + 1:.1f}h{w}'
        s += [path(lo, stroke='#0d0c0a', sw=1.1, sop=shade), path(hi, stroke='#f2f1e6', sw=1, sop=lit)]
    s += speckle(rng, 20500, (('#f1efe2', 0.055, 1.25, 0.34), ('#0a0908', 0.07, 1.3, 0.34),
                              ('#b8a4d4', 0.055, 1.5, 0.11), ('#93a26a', 0.055, 1.5, 0.1),
                              ('#f6f4e8', 0.1, 0.9, 0.05), ('#050404', 0.13, 0.9, 0.06)))
    return s


def front():
    def columns(name, stops):
        return lin(name, stops, 0, 0, 1, 0)

    defs = (
        f'<clipPath id="fr_body"><path d="{OUTLINE}"/></clipPath>'
        + glow('fr')
        + rad('fr_head', [(0, '#5a5c52', 1), (1, '#20211d', 1)], '0.4', '0.35', '0.7')
        + lin('fr_gold', [(0, '#dcc88c', 1), (0.5, '#cfba7e', 1), (1, '#bfa86e', 1)], 0, 0, 0.25, 1)
        + rad('fr_foil_hi', [(0, '#f6e7ae', 1), (1, '#f6e7ae', 0)])
        + rad('fr_foil_lo', [(0, '#8d7234', 1), (1, '#8d7234', 0)])
        + lin('fr_plate', [(0, '#dcdbe2', 0.34), (0.45, '#c9c8d0', 0.07), (1, '#2a2832', 0.2)])
        + lin('fr_upper', [(0, '#22232a', 0.3), (0.4, '#6f6c6c', 0.08), (1, '#c4c0b4', 0.13)])
        + lin('fr_lower', [(0, '#b9b5ac', 0.08), (0.45, '#b9b5ac', 0.2), (1, '#585468', 0.08)])
        + columns('fr_violet_l', [(0, '#433c66', 0.24), (1, '#433c66', 0)])
        + columns('fr_violet_r', [(0, '#433c66', 0), (1, '#433c66', 0.24)])
        + columns('fr_wall_l', [(0, '#3f4452', 0.45), (0.14, '#545a74', 0.62), (0.28, '#b9bcbc', 0.34),
                                (0.4, '#34324a', 0.52), (0.52, '#aaa794', 0.36), (0.68, '#3d3d46', 0.3),
                                (0.84, '#a8a8a6', 0.2), (1, '#a8a8a6', 0)])
        + columns('fr_wall_r', [(0, '#c9c8c0', 0), (0.18, '#d0cfc6', 0.3), (0.34, '#8f8a98', 0.16),
                                (0.5, '#30344e', 0.66), (0.66, '#5a5a66', 0.48), (0.82, '#3c3c48', 0.52),
                                (0.92, '#c4bfac', 0.46), (1, '#4a4a50', 0.4)])
        + glare_fill('fr_band_a', '#d6d7d0', ((0, 0.4), (0.07, 0.5), (0.19, 0.43), (0.34, 0.58), (0.47, 0.59),
                                              (0.6, 0.49), (0.72, 0.56), (0.86, 0.5), (1, 0.34)))
        + glare_fill('fr_band_b', '#d3d2ca', ((0, 0.76), (0.05, 0.75), (0.18, 0.57), (0.3, 0.52), (0.46, 0.7),
                                              (0.62, 0.73), (0.76, 0.54), (0.9, 0.62), (1, 0.68)))
        + glare_fill('fr_band_c', '#cfccc2', ((0, 0.02), (0.13, 0.12), (0.26, 0.24), (0.34, 0.16), (0.48, 0.52),
                                              (0.57, 0.4), (0.66, 0.5), (0.75, 0.28), (0.86, 0.62), (1, 0.38)))
    )
    body = (glare() + walls() + top_edge() + bay()
            + screw(27.5, 27.5, 'hex') + screw(899.5, 28, 'slot') + screw(26.5, 555.5, 'ring')
            + screw(897.5, 555.5, 'worn')
            + faint_print() + surface() + brackets() + philips() + side_and_length() + cd_one()
            + small_print())
    return svg(defs, [group(body, clip='fr_body')])


# ---------------------------------------------------------------- output
def main():
    layers = {'shell': shell(), 'pack': pack(), 'bore': bore(), 'hub': hub(), 'hub_light': hub_light(),
              'front': front()}
    build('philips_cd', layers, hubs=HUBS, hub_r=HUB_R, pack_max=PACK_MAX_R,
          window=(19, 18, 891, 422, 6), drums=DRUMS, drum_r=DRUM_R, label=(205, 22, 520, 56),
          on_label=False, under_hubs=('bore',), left_fill=LEFT_FILL)


if __name__ == '__main__':
    main()
