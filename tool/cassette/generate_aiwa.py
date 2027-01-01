# /// script
# dependencies = ["fonttools"]
# ///
"""Vector layers of the AIWA reel-to-reel style cassette: clear violet-blue shell
with a fine grid, two brushed metal reels.

All geometry is in the 928x586 space of the rectified photo. The reel sprites
are authored in the same units around the hub centre.

Stacking: shell (back of the shell, rollers, back flange rims), tape, packs,
bore (what is seen through the spindle holes), reels, hub light (the brushed
sheen, which must not turn), front (mouldings, grid, glare).
"""
import math
import random

from art import H, W, arc, build, circle, fitted_text, grain, group, line, path, rect, sliver, svg
from svg_util import lin, rad

HUBS = ((269, 272), (661, 272))
HUB_R = 182
PACK_MIN = 72
PACK_MAX = 170
DRUMS = ((99, 536), (831, 536))
DRUM_R = 38
BORE_R = 33
WINDOWS = (-93, -58)  # angle of the first window, left and right reel

OUTLINE = ('M24 1 H904 Q927 1 927 24 V562 Q927 585.5 903 585.5 H25 Q1 585.5 1 562 V24 Q1 1 24 1 Z')
BAY = 'M188 441 H741 L784 586 H147 Z'

NAVY = '#23244a'
PALE = '#eef0fb'


def ring_d(cx, cy, r):
    return f'M{cx - r} {cy} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0 Z'


def annulus(cx, cy, r0, r1, fill, op=None):
    return path(ring_d(cx, cy, r1) + ring_d(cx, cy, r0), fill, fop=op, extra='fill-rule="evenodd"')


def polar(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def sector(r0, r1, a0, a1, fill, op, cx=0, cy=0):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = polar(r1, a0), polar(r1, a1), polar(r0, a1), polar(r0, a0)
    big = int(a1 - a0 > 180)
    return path(f'M{cx + x0:.1f} {cy + y0:.1f} A{r1} {r1} 0 {big} 1 {cx + x1:.1f} {cy + y1:.1f} '
                f'L{cx + x2:.1f} {cy + y2:.1f} A{r0} {r0} 0 {big} 0 {cx + x3:.1f} {cy + y3:.1f} Z', fill, fop=op)


def poly(points, fill, op=None, **kw):
    return path('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in points) + ' Z', fill, op=op, **kw)


def edge(d, dark=2.4, light=1.2, dx=0.8, dy=1.8, op=0.6, lop=0.6):
    """A moulded edge in clear plastic: a navy line with its lit face beside it."""
    return [path(d, stroke=NAVY, sw=round(dark * 2.4, 1), sop=round(op * 0.18, 3)),
            path(d, stroke=NAVY, sw=dark, sop=op),
            path(d, stroke=PALE, sw=light, sop=lop, extra=f'transform="translate({dx} {dy})"')]


# ---------------------------------------------------------------- the reels
def window_path(angle):
    """Rounded, narrowing outward, with arched inner and outer edges."""
    t = math.radians(angle + 90)
    def p(u, v):
        x, y = u, -v
        return f'{x * math.cos(t) - y * math.sin(t):.1f} {x * math.sin(t) + y * math.cos(t):.1f}'
    return (f'M{p(-42, 90)} L{p(-34.8, 143)} Q{p(-33.5, 154)} {p(-23, 157)} '
            f'Q{p(0, 166)} {p(23, 157)} Q{p(33.5, 154)} {p(34.8, 143)} '
            f'L{p(42, 90)} Q{p(43.5, 77)} {p(30, 80.5)} Q{p(0, 90)} {p(-30, 80.5)} '
            f'Q{p(-43.5, 77)} {p(-42, 90)} Z')


def in_window(first, r, a):
    for k in range(3):
        v, u = polar(r, a - (first + 120 * k))
        if 78 <= v <= 165 and abs(u) <= 43 - (v - 79) * 9 / 76 + 3:
            return True
    return False


A_GLYPH = ('M0 0 L10.4 -28 H19.6 L30 0 H22.2 L20.4 -5.8 H9.6 L7.8 0 Z '
           'M11.4 -11.4 H18.6 L15 -22.4 Z')
I_GLYPH = 'M0 0 V-28 H7.8 V0 Z'
W_GLYPH = ('M0 -28 H7.6 L12 -10 L17 -28 H24 L29 -10 L33.4 -28 H41 L33 0 H25.6 L20.5 -18 '
           'L15.4 0 H8 Z')


def logo(mid, turn):
    """'Cassette Audio / AIWA (R)' with the middle of AIWA at `mid`, relative to the hub."""
    red, dark = '#a81421', '#7c0c18'
    letters = [path(d, red, stroke=dark, sw=0.5, extra=f'transform="translate({x} 14)" fill-rule="evenodd"')
               for d, x in ((A_GLYPH, -57), (I_GLYPH, -23), (W_GLYPH, -11), (A_GLYPH, 27))]
    letters += [circle(62, -12, 3.8, stroke=red, sw=1.2),
                path('M60.8 -10 V-14 H62.6 Q63.8 -13 62.4 -12 H60.8 M62.2 -12 L63.6 -10', stroke=red, sw=0.8),
                fitted_text('Cassette Audio', 'Arial Bold.ttf', (-38, -17.5), (41, -17.5), 9.6, red, halo=False)]
    return group(letters, f'translate({mid[0]} {mid[1]}) rotate({turn})')


def reel(prefix, first, base, seed, mid, turn, teeth):
    """The rotating metal reel: flange with three open windows, clear collar,
    drive teeth and the printed brand."""
    flange = ring_d(0, 0, 182) + ring_d(0, 0, 64) + ''.join(window_path(first + 120 * k) for k in range(3))
    light, mid_tone, deep = base
    defs = rad(f'{prefix}_metal', [(0, deep, 1), (0.36, light, 1), (0.6, mid_tone, 1), (0.92, mid_tone, 1),
                                   (1, deep, 1)])
    s = [path(flange, f'url(#{prefix}_metal)', extra='fill-rule="evenodd"')]

    # circular brushing: short arcs that keep off the windows
    rng = random.Random(seed)
    strokes = {('#ffffff', 0.08): '', ('#ffffff', 0.13): '', ('#3a3440', 0.07): '', ('#3a3440', 0.11): ''}
    count = 0
    while count < 620:
        r, a = rng.uniform(68, 178), rng.uniform(0, 360)
        span = math.degrees(rng.uniform(5, 34) / r)
        if any(in_window(first, r, a + span * k / 6) for k in range(7)):
            continue
        (x0, y0), (x1, y1) = polar(r, a), polar(r, a + span)
        strokes[rng.choice(list(strokes))] += f'M{x0:.1f} {y0:.1f}A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}'
        count += 1
    s += [path(d, stroke=c, sw=0.7, sop=op) for (c, op), d in strokes.items()]

    # turned rim
    s += [circle(0, 0, 181.2, stroke='#4a4250', sw=1.4, sop=0.75),
          circle(0, 0, 178.6, stroke='#e6e6ee', sw=1.8, sop=0.45),
          circle(0, 0, 175.5, stroke='#5d5463', sw=0.8, sop=0.3)]
    # window edges: the cut metal, with the shadow it drops inside
    for k in range(3):
        d = window_path(first + 120 * k)
        s += [path(d, stroke='#1c1620', sw=4.4, sop=0.2),
              path(d, stroke='#cfced8', sw=2.2, sop=0.75),
              path(d, stroke='#4d4552', sw=0.7, sop=0.7)]
    # the three pressed dimples between the windows
    for k in range(3):
        x, y = polar(88, first + 60 + 120 * k)
        x, y = round(x, 1), round(y, 1)
        s += [circle(x, y, 9, '#c9c8d2', op=0.85), circle(x, y, 9, stroke='#564e5c', sw=1, sop=0.55),
              circle(x, y, 4.6, '#807885'), circle(x, y, 4.6, stroke='#f0f0f6', sw=1, sop=0.6)]
    s.append(logo(mid, turn))

    # cream drive collar and its six teeth
    s += [annulus(0, 0, 44, 55, '#959381'),
          circle(0, 0, 44.6, stroke='#5c5a4e', sw=1.4, sop=0.8),
          circle(0, 0, 49, stroke='#d9d7c4', sw=2, sop=0.6)]
    for k in range(6):
        tooth = [path(f'M-6.5 -46 L-4.6 -{BORE_R + 2} Q-4.2 -{BORE_R} -2.5 -{BORE_R} H2.5 '
                      f'Q4.2 -{BORE_R} 4.6 -{BORE_R + 2} L6.5 -46 Z', '#b2b09a', stroke='#57544a', sw=0.9),
                 line(-3.6, -44, -2.8, -BORE_R - 2, '#e2e0cc', 1.8, 0.7)]
        s.append(group(tooth, f'rotate({teeth + 60 * k})'))

    # the clear collar standing around the bore
    s += [annulus(0, 0, 52, 66, '#c3c6da', 0.5),
          circle(0, 0, 68.5, stroke='#4d4557', sw=3.4, sop=0.42),
          circle(0, 0, 65, stroke=PALE, sw=2.4, sop=0.8),
          circle(0, 0, 61.5, stroke=NAVY, sw=1.6, sop=0.45),
          circle(0, 0, 56, stroke=PALE, sw=1.4, sop=0.55),
          circle(0, 0, 52.4, stroke='#393752', sw=2.2, sop=0.75)]
    k = 100 / HUB_R
    return svg(defs, [group(s, f'translate(100 100) scale({k:.6f})')], '0 0 200 200')


def hub():
    return reel('hl', WINDOWS[0], ('#b9b7c1', '#a4a1ac', '#86808d'), 4, (107, -46), 58, 0)


def hub_right():
    return reel('hr', WINDOWS[1], ('#ab9fa7', '#968992', '#7a6d78'), 9, (128, 19), 93, 30)


def hub_light():
    """The brushed sheen and the collar's glints: they stay put while the reel turns."""
    s = []

    def wedge(mid, half, color, op, r0=67, r1=177, steps=9):
        for i in range(steps):
            h = half * (1 - i / steps)
            s.append(sector(r0, r1, round(mid - h, 1), round(mid + h, 1), color, round(op / steps, 4)))

    # two broad anisotropic highlights and the darker quadrants between them;
    # kept faint over the window band, which turns underneath
    for mid, half, op in ((4, 34, 0.4), (198, 38, 0.47), (228, 20, 0.12), (44, 18, 0.07)):
        wedge(mid, half, '#f4f4fc', op)
    for mid, half, op in ((103, 46, 0.1), (283, 46, 0.09), (146, 22, 0.06)):
        wedge(mid, half, '#2a2030', op)
    # stronger next to the collar and on the rim, where no window passes
    for r0, r1 in ((67, 77), (67, 83)):
        for mid in (4, 192):
            wedge(mid, 27, '#ffffff', 0.34, r0, r1)
    for r0, r1 in ((167, 180), (172, 180)):
        for mid in (10, 196):
            wedge(mid, 30, '#ffffff', 0.18, r0, r1)
    rng = random.Random(31)
    for _ in range(120):
        mid = rng.choice((4, 192)) + rng.gauss(0, 13)
        r0 = rng.uniform(68, 150)
        (x0, y0), (x1, y1) = polar(r0, mid), polar(r0 + rng.uniform(10, 28), mid)
        s.append(line(round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1), '#ffffff', 0.7, 0.05))

    def glint(r, a0, a1, w, color, op):
        return [path(arc(0, 0, r, a0 - 9, a1 + 9), stroke=color, sw=w * 2.4, sop=round(op * 0.2, 2), cap='round'),
                path(arc(0, 0, r, a0, a1), stroke=color, sw=w, sop=op, cap='round')]

    s += [*glint(66, 235, 325, 4.4, '#1d1c44', 0.75),
          *glint(63, 145, 235, 2.6, '#ffffff', 0.75),
          *glint(58, 30, 110, 4, '#ffffff', 0.55),
          *glint(58, 250, 300, 2, '#ffffff', 0.4),
          *glint(54, 190, 265, 2.2, '#1d1c44', 0.55),
          *glint(64, 10, 50, 1.6, '#ffffff', 0.8),
          *glint(179, 190, 285, 2, '#ffffff', 0.45),
          *glint(181, 35, 145, 2.6, '#251b28', 0.3)]
    k = 100 / HUB_R
    return svg('', [group(s, f'translate(100 100) scale({k:.6f})')], '0 0 200 200')


def pack():
    """Wound tape: dark brown with a soft angular sheen."""
    defs = rad('pk_face', [(0, '#372a2b', 1), (0.6, '#3d2f30', 1), (0.96, '#3a2c2e', 1), (1, '#55403d', 1)])
    s = [circle(100, 100, 100, 'url(#pk_face)')]
    for mid, half, color, op in ((215, 34, '#b89c96', 0.11), (35, 28, '#b89c96', 0.08), (140, 22, '#000000', 0.12),
                                 (320, 20, '#000000', 0.1)):
        for i in range(6):
            h = half * (1 - i / 6)
            s.append(sector(1, 99, mid - h, mid + h, color, round(op / 6, 4), 100, 100))
    s.append(circle(100, 100, 99.3, stroke='#9a7d74', sw=1, sop=0.35))
    return svg(defs, s, '0 0 200 200')


def bore():
    """The table seen through the spindle holes."""
    defs = (lin('br_seen', [(0, '#2c2a3a', 1), (0.45, '#49444a', 1), (1, '#77706c', 1)])
            + rad('br_dim', [(0, '#3a3538', 0), (0.7, '#3a3538', 0), (1, '#1c1a26', 0.6)]))
    s = []
    for cx, cy in HUBS:
        s += [circle(cx, cy, 53, 'url(#br_seen)'), circle(cx, cy, 53, 'url(#br_dim)')]
    return svg(defs, s)


# ---------------------------------------------------------------- back of the shell
def roller(cx, cy):
    s = [circle(cx, cy, 44, stroke=NAVY, sw=3, sop=0.3),
         circle(cx, cy, DRUM_R, '#c2bfb9'),
         circle(cx, cy, DRUM_R, 'url(#sh_roll)'),
         circle(cx, cy, 37.4, stroke='#eceae2', sw=1.8, sop=0.8),
         circle(cx, cy, 31, stroke='#a9a69f', sw=1, sop=0.5),
         circle(cx, cy - 2, 11.5, '#a09ca0'),
         circle(cx, cy - 2, 11.5, stroke='#55535f', sw=1.2, sop=0.7),
         path(f'M{cx - 5} {cy - 11} H{cx + 4} L{cx + 7} {cy + 4} H{cx - 2} Z', '#6d6a72', op=0.8),
         circle(cx + 1, cy - 3, 4.4, '#dddce0'),
         path(arc(cx, cy - 2, 9.5, 200, 300), stroke='#ffffff', sw=1.6, sop=0.8, cap='round')]
    return s


def shell():
    defs = (
        f'<clipPath id="sh_body"><path d="{OUTLINE}"/></clipPath>'
        + lin('sh_base', [(0, '#b3b2c8', 1), (0.085, '#b5b3c7', 1), (0.1, '#7b7895', 1), (0.125, '#716e8b', 1),
                          (0.22, '#85819c', 1), (0.45, '#7e7990', 1), (0.62, '#615b6c', 1), (0.75, '#4e4a58', 1),
                          (1, '#55546a', 1)])
        + lin('sh_side', [(0, '#a7afd0', 0.75), (0.7, '#9aa1c4', 0.45), (1, '#9aa1c4', 0)], 0, 0, 1, 0)
        + lin('sh_side_r', [(0, '#8d8aa8', 0), (0.4, '#817d9c', 0.45), (1, '#8b8cae', 0.75)], 0, 0, 1, 0)
        + rad('sh_blue', [(0, '#86a9cc', 0.75), (1, '#86a9cc', 0)])
        + rad('sh_dark', [(0, '#241f2a', 0.75), (1, '#241f2a', 0)])
        + rad('sh_lite', [(0, '#dfe0f0', 0.7), (1, '#dfe0f0', 0)])
        + rad('sh_roll', [(0, '#f3f1e8', 0.5), (0.65, '#d9d6cc', 0.2), (1, '#77726c', 0.35)], '0.45', '0.4', '0.6')
    )
    ell = lambda x, y, rx, ry, fill, op=1: (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" '
                                            f'fill="url(#{fill})" opacity="{op}"/>')
    s = [rect(0, 0, W, H, 'url(#sh_base)'),
         rect(0, 40, 150, 546, 'url(#sh_side)'), rect(800, 40, 128, 546, 'url(#sh_side_r)'),
         # what shows through the open windows of an empty reel
         ell(235, 190, 150, 110, 'sh_blue'), ell(165, 355, 100, 90, 'sh_blue'),
         ell(360, 360, 110, 90, 'sh_dark', 0.5),
         ell(464, 330, 75, 150, 'sh_dark', 0.85), ell(466, 445, 330, 55, 'sh_dark', 0.7),
         ell(860, 420, 90, 130, 'sh_dark', 0.6),
         ell(80, 490, 130, 130, 'sh_lite', 0.75),
         ell(850, 520, 90, 90, 'sh_lite', 0.25),
         ell(40, 190, 50, 240, 'sh_lite', 0.5),
         # the brown leader strip along the top
         line(134, 29, 796, 29, '#8a6468', 3.2, 0.95), line(134, 32, 796, 32, '#d9d6e4', 1.2, 0.6),
         line(134, 53, 796, 53, '#6c6988', 1.4, 0.5), line(134, 55, 796, 55, '#d4d2e4', 1, 0.5),
         line(70, 131, 862, 131, '#4f4a66', 1.6, 0.55), line(70, 133, 862, 133, '#bdbad2', 1.1, 0.45)]
    # the back flanges, a little below the front ones, with tape colour between
    for (cx, cy), tone in zip(HUBS, ('#a19da2', '#968a90')):
        y = cy + 7
        s += [annulus(cx, y, 171, 186, tone, 0.88),
              circle(cx, y, 186, stroke='#37303f', sw=2, sop=0.7),
              circle(cx, y, 183.6, stroke='#dcdbe6', sw=1.5, sop=0.65),
              circle(cx, cy + 3, 182.5, stroke='#3a2a2e', sw=3.6, sop=0.6),
              circle(cx, y + 5, 188, stroke='#231e30', sw=5, sop=0.16)]
    # behind the bay: the pad, its spring and the felt
    s += [rect(383, 514, 162, 62, '#6e5a46', 2), rect(383, 514, 162, 9, '#a2875c', 2, op=0.9),
          rect(420, 524, 90, 50, '#4b3d33', 1), line(385, 515, 543, 515, '#b39c70', 1.6, 0.6),
          rect(362, 520, 20, 44, '#2d2b38', 3, op=0.8), rect(546, 520, 20, 44, '#2d2b38', 3, op=0.8)]
    for cx, cy in DRUMS:
        s += roller(cx, cy)
    return svg(defs, [group(s, clip='sh_body')])


# ---------------------------------------------------------------- front: the clear shell
def grid(rng):
    """The fine grid moulded into the shell: pale vertical dashes, dark rows."""
    pale, faint, dark, side = '', '', '', ''
    rows = [441 + 19 * i for i in range(8)]

    def dash(x, y0, y1):
        x, y1 = x + rng.uniform(-0.35, 0.35), min(y1, 578)
        return f'M{x:.1f} {y0 + 3.2:.1f}L{x:.1f} {y1 - 2.2:.1f}' if y1 - y0 > 7 else ''

    # lower part, across the whole width
    x = 15.4
    while x < 915:
        for y in rows[:-1]:
            if rng.random() < 0.95:
                pale += dash(x, y, y + 19)
        faint += f'M{x + 3:.1f} 444V576'
        x += 18.6
    for y in rows[:-1]:
        t = (y + 0.8 - 441) / 145
        dark += f'M{188 - 41 * t:.1f} {y + 0.8}H{741 + 43 * t:.1f}'
        side += f'M14 {y + 0.8}H{186 - 41 * t:.1f}M{743 + 43 * t:.1f} {y + 0.8}H914'
    # the two columns up the sides
    side_rows = [441 - 19 * i for i in range(22, 0, -1)]
    for xs, x0, x1 in (((15.5, 31, 49.5), 12, 63), ((879, 897.5, 911), 865, 916)):
        for y in side_rows:
            if y < 34:
                continue
            side += f'M{x0} {y + 0.8}H{x1}'
            for x in xs:
                pale += dash(x, y, y + 19)
    return [path(dark, stroke='#191a36', sw=2.6, sop=0.5),
            path(side, stroke='#23244a', sw=2.2, sop=0.27),
            path(faint, stroke='#1d1e3c', sw=1.6, sop=0.22),
            path(pale, stroke='#e9ebf8', sw=2.2, sop=0.34),
            path(pale, stroke='#f7f8ff', sw=0.9, sop=0.5)]


def corner_tab(x, mirror):
    """The raised block beside each top corner."""
    d = 'M0 2 V76 Q0 92 30 94 Q66 93 68 76 V2'
    s = [path(d + ' Z', '#b9bdda', fop=0.22), *edge(d, 3.6, 1.8, 1.6, 0.6, 0.62, 0.75),
         path('M9 6 H59 L56 40 H12 Z', '#e4e5f4', fop=0.32),
         *edge('M9 8 L12 41 H56 L59 8', 2.6, 1.4, 0.6, 2, 0.5, 0.75),
         *edge('M3 47 Q34 66 66 45', 5, 2.2, 0, 4, 0.62, 0.85),
         *edge('M3 74 Q34 90 66 72', 3, 1.8, 0, 3, 0.45, 0.6),
         sliver(3, 38, 5, 86, 2.6, '#ffffff', 0.8), sliver(66, 30, 64, 78, 1.8, '#ffffff', 0.7),
         line(30, 96, 30, 130, PALE, 1, 0.12)]
    t = f'translate({x} 0)' if not mirror else f'translate({x + 68} 0) scale(-1 1)'
    return group(s, t)


def boss(cx, cy):
    """An empty screw hole in its boss."""
    return [circle(cx, cy, 17, NAVY, op=0.42), circle(cx, cy, 17, stroke=NAVY, sw=2.4, sop=0.75),
            circle(cx, cy, 14, stroke='#9ea3ca', sw=1.6, sop=0.6),
            circle(cx, cy, 8.2, '#d9dae4'), circle(cx - 1, cy - 1, 5, '#f4f3f6', op=0.8),
            path(arc(cx, cy, 8.2, 190, 330), stroke='#4a4860', sw=1.6, sop=0.8),
            path(arc(cx, cy, 19.5, 20, 130), stroke=PALE, sw=1.4, sop=0.7, cap='round'),
            line(cx, cy + 2, cx - 1, cy + 14, PALE, 1.6, 0.5)]


def hole(cx, cy, r):
    return [circle(cx, cy, r + 1, '#1b1c34', op=0.2), circle(cx, cy, r + 1, stroke=NAVY, sw=4, sop=0.65),
            circle(cx, cy, r - 3.5, stroke='#aeb3d6', sw=2, sop=0.45),
            path(arc(cx, cy, r - 1, 120, 250), stroke=PALE, sw=2.2, sop=0.75, cap='round'),
            path(arc(cx, cy, r - 3, 10, 95), stroke=PALE, sw=1.8, sop=0.65, cap='round'),
            path(arc(cx, cy, r + 3, 300, 350), stroke=PALE, sw=1.2, sop=0.5, cap='round')]


def capstan(cx, mirror):
    """The oblong spindle-lock hole with its D-shaped lip."""
    s = [rect(-27, 502, 54, 58, '#1b1c38', 24, op=0.25, stroke=NAVY, sw=4, sop=0.7),
         rect(-22, 507, 44, 49, 'none', 20, stroke='#a8aed4', sw=2.4, sop=0.6),
         path('M-14 527 Q-14 517 0 517 Q17 518 17 534 Q16 548 0 548 H-14 Z', '#9ea2bd', fop=0.25),
         path('M-14 527 Q-14 517 0 517 Q17 518 17 534 Q16 548 0 548 H-14', stroke=NAVY, sw=3, sop=0.6),
         path('M-15 532 Q-14 519 1 519 Q13 520 15 527', stroke=PALE, sw=2.4, sop=0.8, cap='round'),
         line(-12, 541, 12, 541, PALE, 1.8, 0.65),
         path('M-22 522 Q-19 508 -4 507', stroke=PALE, sw=2, sop=0.75, cap='round')]
    t = f'translate({cx} 0)' + (' scale(-1 1)' if mirror else '')
    return group(s, t)


def bay(rng):
    s = [path(BAY, '#1f2040', fop=0.2), path(BAY, 'url(#fr_bay)'),
         # walls of the raised block
         poly(((188, 441), (199, 442), (160, 586), (147, 586)), '#c3c8ea', 0.4),
         *edge('M188 441 L147 586', 2.4, 3.4, 3.4, 0.5, 0.65, 0.85),
         *edge('M199 445 L162 582', 2, 1.2, 1.6, 0.4, 0.5, 0.45),
         poly(((741, 441), (733, 442), (770, 586), (784, 586)), '#15163a', 0.38),
         *edge('M741 441 L784 586', 3.4, 1.6, 2.4, -0.4, 0.75, 0.55),
         *edge('M733 446 L769 582', 2, 1.2, -1.6, 0.4, 0.5, 0.35),
         line(189, 441, 740, 441, '#14152c', 2.6, 0.75), line(190, 444, 738, 444, PALE, 1.2, 0.4),
         # the step above the holes
         *edge('M166 586 L181 520 Q182 516 188 516 H282 L292 552', 3.4, 1.2, 0, -2.6, 0.6, 0.35),
         *edge('M763 586 L748 520 Q747 516 741 516 H646 L636 552', 3.4, 1.2, 0, -2.6, 0.6, 0.35),
         # the shallow ridge through the centre boss
         path('M362 505 L378 494 L452 474 H476 L550 494 L566 505', stroke='#14153a', sw=9, sop=0.5),
         path('M364 499 L378 491 L452 470 H476 L550 491 L564 499', stroke=PALE, sw=1.2, sop=0.3),
         circle(464, 478, 17, '#17183a', op=0.72), circle(464, 478, 17, stroke=NAVY, sw=2, sop=0.8),
         circle(465, 480, 6.5, '#5d5f86'), path(arc(464, 478, 13.5, 20, 150), stroke=PALE, sw=1.6, sop=0.45),
         ]
    s += hole(245, 547, 21.5) + hole(689, 545, 22.5) + [capstan(335, False), capstan(592, True)]
    # lower lip of the shell
    s += [rect(178, 573, 578, 12.5, '#c6c9e4', 2, op=0.16), line(178, 573, 756, 573, '#14152c', 2, 0.6),
          line(180, 576, 754, 576, PALE, 1.2, 0.45),
          rect(232, 574.5, 150, 8, '#15162c', 1, op=0.6), rect(446, 575, 148, 8, '#15162c', 1, op=0.55),
          rect(288, 575, 30, 11, '#dfe2f4', 1, op=0.3), rect(612, 575, 30, 11, '#dfe2f4', 1, op=0.3),
          *edge('M280 552 V586', 2.4, 1.2, 2, 0, 0.5, 0.4), *edge('M650 552 V586', 2.4, 1.2, -2, 0, 0.5, 0.4),
          sliver(220, 579, 300, 580, 2.4, '#ffffff', 0.55), sliver(420, 581, 470, 581, 1.6, '#ffffff', 0.4),
          sliver(368, 508, 374, 548, 3.4, '#e8eaf8', 0.6)]
    # the tiny moulding number
    s.append(path('M738 529 V541 M744 541 L749 529 V541 M742 537 H752', stroke=PALE, sw=1.8, sop=0.45))
    return s


def front():
    rng = random.Random(5)
    defs = (
        f'<clipPath id="fr_body"><path d="{OUTLINE}"/></clipPath>'
        + lin('fr_bay', [(0, '#10112a', 0.3), (0.4, '#10112a', 0.08), (1, '#7c80ac', 0.12)])
        + rad('fr_glare', [(0, '#cfd8fa', 0.42), (1, '#cfd8fa', 0)])
        + rad('fr_teal', [(0, '#9fd0e0', 0.4), (1, '#9fd0e0', 0)])
        + rad('fr_haze', [(0, '#7a74b4', 0.24), (1, '#7a74b4', 0)])
        + lin('fr_diag', [(0, '#e4e8ff', 0), (0.5, '#e4e8ff', 0.14), (1, '#e4e8ff', 0)], 0, 0, 1, 0.5)
    )
    ell = lambda x, y, rx, ry, fill: f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{fill})"/>'
    s = [  # glare and violet haze of the lid over the reels
        ell(140, 130, 140, 100, 'fr_glare'), ell(235, 102, 80, 48, 'fr_teal'),
        ell(120, 380, 100, 90, 'fr_glare'),
        ell(640, 130, 260, 130, 'fr_haze'), ell(860, 330, 110, 250, 'fr_haze'),
        poly(((66, 136), (190, 136), (96, 440), (66, 440)), 'url(#fr_diag)'),
    ]
    s += bay(rng)
    s += grid(rng)

    # side walls: deep violet plastic seen edge on, with its double edges
    s += [path(OUTLINE, stroke='#3f3e6c', sw=11, sop=0.4), path(OUTLINE, stroke='#33335c', sw=5, sop=0.75),
          rect(8, 7, 912, 572, 'none', 18, stroke=PALE, sw=1.4, sop=0.45),
          rect(26, 3, 878, 10, '#56577f', 3, op=0.55), line(134, 13.5, 796, 13.5, '#d9d9ee', 1.4, 0.7)]
    for x, color, sw, op in ((13, NAVY, 2.4, 0.55), (65, NAVY, 2, 0.4), (68, PALE, 1.6, 0.55),
                             (862, PALE, 1.6, 0.5), (865, NAVY, 2.2, 0.45), (918, NAVY, 3, 0.55),
                             (922, PALE, 1.2, 0.45)):
        y = rng.uniform(30, 60)
        while y < 545:
            n = rng.uniform(60, 180)
            s.append(line(x, round(y, 1), x, round(min(y + n, 556), 1), color, sw, round(op * rng.uniform(0.6, 1), 2)))
            y += n + rng.uniform(1, 8)
    # ledges the side columns stand on
    s += [*edge('M64 131 L66 440', 2, 1, 2, 0, 0.35, 0.3), *edge('M862 131 V440', 2, 1, -2, 0, 0.35, 0.3),
          rect(1, 290, 9, 128, '#eef0fc', 3, op=0.4), line(10, 290, 10, 418, NAVY, 1.6, 0.6),
          rect(918, 330, 8, 110, '#dfe2f4', 3, op=0.4),
          sliver(908, 405, 872, 452, 2.2, '#ffffff', 0.4), sliver(884, 250, 884, 330, 1.4, '#ffffff', 0.4),
          sliver(20, 405, 56, 452, 1.2, '#ffffff', 0.18)]
    s += [corner_tab(66, False), corner_tab(795, True)]
    for cx, cy in ((30, 26), (898, 26), (31, 561), (899, 561)):
        s += boss(cx, cy)
    # small locating pins beside the rollers
    for cx, cy in ((43, 490), (888, 490)):
        s += [circle(cx, cy, 10, '#1a1b3a', op=0.7), path(arc(cx, cy, 12, 30, 150), stroke=PALE, sw=1.2, sop=0.5)]
    # wells around the rollers
    for cx, cy in DRUMS:
        s += [path(arc(cx, cy, 42, 120, 280), stroke=PALE, sw=1.4, sop=0.45),
              path(arc(cx, cy, 44, 300, 70), stroke=NAVY, sw=2, sop=0.4)]

    # centre post, screw boss and dimple between the reels
    s += [rect(457, 95, 14, 38, '#2d2c55', 6, op=0.55), line(459.5, 104, 459.5, 128, PALE, 1.4, 0.6),
          circle(464, 91, 11.5, '#3a3a66', op=0.7), circle(464, 91, 11.5, stroke=NAVY, sw=2, sop=0.8),
          path(arc(464, 91, 8, 170, 320), stroke=PALE, sw=2.4, sop=0.85, cap='round'),
          circle(465, 92, 3.5, '#c9cbe4', op=0.8),
          rect(456, 119, 16, 5, '#d5d7ee', 2, op=0.65), line(465, 136, 465, 150, PALE, 2, 0.35),
          circle(466, 370, 15, '#8b8a9e'), circle(466, 370, 15, stroke='#2a2840', sw=2.4, sop=0.8),
          circle(466, 370, 11, stroke='#e8e8f2', sw=2.6, sop=0.75), circle(466, 370, 6, '#55546c'),
          path(arc(466, 370, 4, 190, 330), stroke='#ffffff', sw=2, sop=0.8, cap='round'),
          circle(465, 411, 13.5, '#6c687e', op=0.55), circle(465, 411, 13.5, stroke='#2a2840', sw=1.8, sop=0.6),
          path(arc(465, 411, 11, 20, 150), stroke=PALE, sw=1.4, sop=0.5)]
    # the clear tape-guide hook under the left reel
    hook = 'M112 378 Q112 370 121 371 Q129 372 128 381 L124 390 Q118 398 112 408 M122 381 Q118 390 114 394'
    s += [path(hook, stroke=NAVY, sw=4.2, sop=0.3, cap='round'), path(hook, stroke=PALE, sw=2, sop=0.75, cap='round')]
    # specks and scratches
    s += [sliver(684, 512, 700, 494, 1.2, '#ffffff', 0.6), sliver(150, 150, 170, 142, 0.8, '#ffffff', 0.4)]
    s += grain(rng, (('#ffffff', 420, 4, 1.3, 0.16), ('#17142a', 420, 4, 1.3, 0.14)))
    return svg(defs, [group(s, clip='fr_body')])


if __name__ == '__main__':
    build('aiwa',
          {'shell': shell(), 'pack': pack(), 'bore': bore(), 'hub': hub(), 'hub_right': hub_right(),
           'hub_light': hub_light(), 'front': front()},
          hubs=HUBS, hub_r=HUB_R, pack_min=PACK_MIN, pack_max=PACK_MAX, window=(0, 0, 928, 446, 0),
          drums=DRUMS, drum_r=DRUM_R, label=(204, 12, 520, 54), on_label=False,
          under_hubs=('bore',), hub_art=('hub', 'hub_right'), left_fill=0.08)
