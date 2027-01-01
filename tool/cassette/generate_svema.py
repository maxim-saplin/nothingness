# /// script
# dependencies = ["fonttools"]
# ///
"""Vector layers of the Svema MK-60-6 (1991) cassette, after a photo.

All geometry lives in a 928x586 space. Shapes inside `zoom(x, y, k)` use the
pixels of that k-times view with its origin at (x, y).

Stacking order: below (what is seen through the openings), tape packs, shell
(with holes for the window and hubs), hubs, hub light, front (window glass and
surface wear).
"""
import math
import random
import re

from art import arc, build, circle, crescent, fitted_text, group, line, path, rect, sliver, svg, zoom
from svg_util import lin, rad

HUBS = ((268, 268), (660, 268))
HUB_R = 51
BOSS_R = 60
WINDOW = (362.5, 211, 203, 114, 10)

OUTLINE = ('M20 0.5 H908 Q927 1 927.5 20 V565 Q927 585 907 585.5 H21 Q1 585 0.5 565 V20 Q1 1 20 0.5 Z')
LABEL = ('M80 52.5 L850 55 L881 87 L879.5 437 L46 431.5 L45 82.5 Z')
CUTOUT = ('M270 194.5 L657 195.5 C700 196 733 228 733 271 C733 315 701 347 659 347.5 L271 347 '
          'C227 347 194 314 194 271 C194 228 227 194.5 270 194.5 Z')
BROWN = 'M45 188.5 L880.6 182.5 L879.8 355 L45.8 361 Z'
BAY = 'M174 444 L751 444.5 L779 586 L143 586 Z'


def rounded(x, y, w, h, r):
    return (f'M{x + r} {y} H{x + w - r} Q{x + w} {y} {x + w} {y + r} V{y + h - r} '
            f'Q{x + w} {y + h} {x + w - r} {y + h} H{x + r} Q{x} {y + h} {x} {y + h - r} '
            f'V{y + r} Q{x} {y} {x + r} {y} Z')


def disc(cx, cy, r):
    return f'M{cx - r} {cy} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0 Z'


HOLES = rounded(*WINDOW) + ''.join(disc(x, y, HUB_R) for x, y in HUBS)
EVENODD = 'fill-rule="evenodd"'


def ellipse(cx, cy, rx, ry, fill, op=1):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" opacity="{op}"/>'


def num(v):
    t = f'{v:g}'
    return t.replace('0.', '.', 1) if t.startswith(('0.', '-0.')) else t


def nums(*values):
    return ''.join(('' if i == 0 or v < 0 else ' ') + num(v) for i, v in enumerate(values))


def noise(rng, scale):
    """A smooth seeded field in -1..1, features about `scale` units across."""
    waves = [(rng.uniform(-1, 1) * 6 / scale, rng.uniform(-1, 1) * 6 / scale, rng.uniform(0, 6.3))
             for _ in range(5)]
    return lambda x, y: sum(math.sin(x * a + y * b + p) for a, b, p in waves) / 5


def flecks(rng, n, box, length=(0.2, 1.4), keep=lambda x, y: True, patchy=0.9, scale=70):
    """Short strokes of mixed length and direction, unevenly dense, as relative path data."""
    field = noise(rng, scale)
    pts = []
    while len(pts) < n:
        x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
        if keep(x, y) and rng.random() < 0.6 + patchy * field(x, y):
            pts.append((round(x * 2) / 2, round(y * 2) / 2))
    d, px, py = ['M0 0'], 0.0, 0.0
    for x, y in sorted(pts, key=lambda p: (int(p[1] // 5), p[0])):
        a, r = rng.uniform(0, math.pi), rng.uniform(*length)
        dx, dy = round(r * math.cos(a), 1), round(r * math.sin(a), 1)
        if abs(dx) + abs(dy) < 0.2:
            dx = 0.3
        d.append(f'm{nums(x - px, y - py)}l{nums(dx, dy)}')
        px, py = x + dx, y + dy
    return ''.join(d)


FLIP_X = 'translate(928 0) scale(-1 1)'
TURN = 'translate(928 536) scale(-1 -1)'


def again(id, color, op, sw, place='translate(0 0)'):
    """The flecks of defs path `id`, placed once more."""
    return (f'<use href="#{id}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-opacity="{op}" '
            f'transform="{place}"/>')


def relief(id, lit, shade, sw=0.95, offset=0.8, place='translate(0 0)'):
    """The flecks twice: a shadow just below-right, then the lit grain."""
    x, y = (-offset if place in (FLIP_X, TURN) else offset), (-offset if place == TURN else offset)
    return [again(id, shade[0], shade[1], sw + 0.15, f'translate({x} {y}) {place.replace("translate(0 0)", "")}'),
            again(id, lit[0], lit[1], sw, place)]


def chip(rng, x, y, r):
    """An irregular flake, for worn-off ink and metal."""
    n = rng.randint(4, 6)
    pts = []
    for i in range(n):
        a, q = 6.283 * i / n + rng.uniform(-0.4, 0.4), r * rng.uniform(0.35, 1.4)
        pts.append(f'{x + q * math.cos(a):.1f} {y + q * 0.7 * math.sin(a):.1f}')
    return 'M' + 'L'.join(pts) + 'Z'


def off_openings(x, y):
    return not (196 < x < 731 and 196 < y < 346 and math.hypot(max(270 - x, 0, x - 657), y - 271) < 77)


# ---------------------------------------------------------------- seen through
def below():
    x, y, w, h, _ = WINDOW
    defs = (lin('be_win', [(0, '#2a211d', 1), (0.12, '#3a2d25', 1), (0.55, '#382a21', 1), (1, '#4a3c32', 1)])
            + lin('be_gap', [(0, '#6d6258', 0.35), (0.45, '#6d6258', 0.08), (1, '#6d6258', 0)], 0, 0, 1, 0)
            + lin('be_hole', [(0, '#463d35', 1), (0.5, '#4f4135', 1), (1, '#67584a', 1)])
            + rad('be_warm', [(0, '#5c4632', 0.55), (1, '#5c4632', 0)]))
    s = [path(OUTLINE, '#19171c'),
         rect(x - 3, y - 3, w + 6, h + 6, 'url(#be_win)'),
         rect(432, y, 66, h, 'url(#be_gap)'),
         rect(x, y, w, 7, '#0d0b0b', op=0.7)]
    for cx, cy in HUBS:
        s += [circle(cx, cy, HUB_R + 2, 'url(#be_hole)'), ellipse(cx + 10, cy + 10, 36, 34, 'url(#be_warm)')]
    return svg(defs, s)


# ---------------------------------------------------------------- shell grid
COLS = [26 + 35.06 * k for k in range(26)]


def gaps(y):
    """x intervals of the row y that the openings take out."""
    out = []
    x, wy, w, h, _ = WINDOW
    if wy - 5 < y < wy + h + 5:
        out.append((x - 2, x + w + 2))
    for cx, cy in HUBS:
        dy = abs(y - cy)
        if dy < BOSS_R - 3:
            dx = math.sqrt((BOSS_R - 3) ** 2 - dy * dy)
            out.append((cx - dx, cx + dx))
    return sorted(out)


def spans(x0, x1, y):
    for a, b in gaps(y):
        if b <= x0 or a >= x1:
            continue
        if a > x0:
            yield x0, a
        x0 = b
    if x1 > x0:
        yield x0, x1


def grid(rng, defs):
    rows = [27, 52.3] + [74.5 + 25.75 * k for k in range(20)]
    s = []
    dark, hi, lo = '', {0.62: '', 0.42: '', 0.24: ''}, ''
    for y in rows:
        for a, b in spans(0, 928, y):
            dark += f'M{a:.1f} {y}H{b:.1f}'
        for x0, x1 in zip([0] + COLS, COLS + [928]):
            for a, b in spans(x0 + 3.2, x1 - 3.2, y - 3.3):
                if b - a < 2:
                    continue
                bright = y < 60 or (y > 430 and x0 < 160) or 190 < y < 345
                op = rng.choice((0.62, 0.62, 0.42) if bright else (0.42, 0.24, 0.24))
                while a < b - 0.6:
                    end = min(b, a + rng.uniform(2, 13))
                    hi[op] += f'M{a:.1f} {y - 3.3 + rng.uniform(-0.35, 0.35):.1f}H{end:.1f}'
                    a = end + rng.uniform(0.2, 1.6)
            for a, b in spans(x0 + 3.2, x1 - 3.2, y + 3.2):
                lo += f'M{a:.1f} {y + 3.3}H{b:.1f}'
    # vertical grooves, cut where an opening is
    x, wy, w, h, _ = WINDOW
    for gx in COLS:
        cuts = []
        if x - 3 < gx < x + w + 3:
            cuts.append((wy - 3, wy + h + 3))
        for cx, cy in HUBS:
            if abs(gx - cx) < BOSS_R - 3:
                dy = math.sqrt((BOSS_R - 3) ** 2 - (gx - cx) ** 2)
                cuts.append((cy - dy, cy + dy))
        top = 0
        for a, b in sorted(cuts) + [(586, 586)]:
            dark += f'M{gx:.1f} {top:.1f}V{a:.1f}'
            top = b
    s.append(path(dark, stroke='#0c0b0f', sw=7.4, sop=0.28))
    s.append(path(dark, stroke='#0c0b0f', sw=4.8, sop=0.86))
    s.append(path(''.join(f'M{gx + 3.1:.1f} {y0}V{y1}' for gx in COLS for y0, y1 in ((2, 24), (31, 50))),
                  stroke='#8f8c94', sw=0.8, sop=0.2))
    for i, (op, d) in enumerate(hi.items()):
        defs.append(f'<path id="sh_hi{i}" d="{d}"/>')
        s += [f'<use href="#sh_hi{i}" fill="none" stroke="#c6c5cc" stroke-width="{sw}" stroke-opacity="{a}"/>'
              for sw, a in ((2.8, round(op * 0.22, 2)), (1.05, op))]
    s.append(path(lo, stroke='#9a99a3', sw=0.9, sop=0.22))
    return s


# ---------------------------------------------------------------- screws
def metal(rng, cx, cy, radius, n, color, op, sw):
    d = ''
    for _ in range(n):
        a, r = rng.uniform(0, 2 * math.pi), radius * math.sqrt(rng.random())
        b, q = rng.uniform(0, 2 * math.pi), rng.uniform(0.3, 2)
        d += f'M{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}l{q * math.cos(b):.1f} {q * math.sin(b):.1f}'
    return path(d, stroke=color, sw=sw, sop=op, cap='round')


def silver_screw(cx, cy, turn, seed):
    rng = random.Random(seed)
    s = [circle(cx, cy, 31, 'url(#sc_well)'),
         circle(cx, cy, 27.5, '#1a181e', op=0.9),
         crescent(cx, cy, 27, 110, 260, 2.4, '#000000', 0.5),
         crescent(cx, cy, 27.4, -10, 110, 1.6, '#77737c', 0.55),
         circle(cx, cy, 23, '#050407'),
         crescent(cx, cy, 22.2, 0, 165, 3.6, '#7d7980', 0.25),
         crescent(cx, cy, 22.4, 20, 140, 1.4, '#a39ea2', 0.55),
         sliver(cx - 24, cy - 11, cx - 16, cy - 21, 2, '#c9c6c8', 0.45),
         circle(cx + 1, cy + 1.6, 18.8, '#000000', op=0.6),
         circle(cx, cy, 18, '#5c5646'),
         circle(cx, cy, 17.4, 'url(#sc_head)'),
         circle(cx, cy, 14.6, stroke='#6a6353', sw=2.6, sop=0.22),
         circle(cx, cy, 14.4, stroke='#514a3a', sw=0.9, sop=0.55)]
    for _ in range(11):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(7, 14)
        s.append(circle(round(cx + r * math.cos(a), 1), round(cy + r * math.sin(a), 1), round(rng.uniform(2, 4.5), 1),
                        rng.choice(('url(#sh_pale)', 'url(#sh_shade)', 'url(#sh_yellow)')), op=0.75))
    s += [metal(rng, cx, cy, 16.6, 110, '#5f553f', 0.3, 0.8), metal(rng, cx, cy, 16.6, 90, '#fffaf0', 0.32, 0.7),
          metal(rng, cx, cy, 16, 24, '#3f3624', 0.4, 0.6)]
    for a0, a1, w, op in ((165, 285, 3.6, 0.35), (185, 265, 1.8, 0.95), (5, 80, 2.4, 0.4), (20, 65, 1.2, 0.9)):
        s.append(crescent(cx, cy, 16.4, a0, a1, w, '#fffdf4', op))
    cross = ('M-3.6 -10.4 Q0.4 -12 3.4 -10 L3 -5.2 Q3.8 -3.2 5.4 -3.3 L10.2 -3.4 Q12.4 0.4 10.2 3.8 '
             'L5 3 Q3.2 3.8 3.3 5.4 L3.4 10.2 Q-0.4 12.6 -3.8 10.4 L-3 5 Q-3.8 3.2 -5.4 3.3 '
             'L-10.4 3.4 Q-12 -0.4 -10 -3.6 L-5 -3 Q-3.2 -3.8 -3.4 -5.4 Z')
    s.append(group([path(cross, stroke='#f7f2e2', sw=3, sop=0.3),
                    path(cross, 'url(#sc_slot)', stroke='#8f8568', sw=1.1),
                    path('M-10 -3.4 L-5 -3 Q-3.2 -3.8 -3.4 -5.4 L-3.6 -10.4 L0 -8 L-0.5 -1.5 L-8 0 Z', '#160f05',
                         op=0.6),
                    path('M4.8 3.2 L10 3.8 M3.4 5.6 L3.4 10 M-3.6 10.6 Q0 12.2 3.2 10.4', stroke='#efe6c8', sw=1.1,
                         sop=0.8, cap='round')],
                   f'translate({cx} {cy}) rotate({turn})'))
    s += [metal(rng, cx, cy, 8, 16, '#a38f55', 0.28, 0.9), metal(rng, cx, cy, 8, 12, '#0f0a03', 0.4, 0.8),
          circle(cx + 6.5, cy + 11, 2.2, '#6b6048', op=0.6), circle(cx + 6.2, cy + 10.6, 1, '#fdf8e8', op=0.8)]
    return s


def dark_screw(cx, cy):
    rng = random.Random(5)
    cross = ('M-3 -10 Q0 -11.4 3 -10 L3.4 -4 L10 -3.4 Q11.4 0 10 3 L4 3.4 L3 10 Q0 11.4 -3 10 L-3.4 4 '
             'L-10 3 Q-11.4 0 -10 -3 L-4 -3.4 Z')
    return [circle(cx, cy, 25, 'url(#sc_well)'),
            circle(cx, cy, 20.5, '#08070a'),
            crescent(cx, cy, 20.4, -15, 140, 2.6, '#8a847c', 0.25),
            crescent(cx, cy, 20.6, 5, 125, 1.3, '#aaa39a', 0.6),
            circle(cx, cy, 16, '#2b2724'), circle(cx, cy, 15.4, 'url(#sc_dark)'),
            metal(rng, cx, cy, 14, 45, '#7a6c58', 0.4, 1.1), metal(rng, cx, cy, 14, 30, '#060504', 0.6, 1.2),
            crescent(cx, cy, 14.2, 150, 310, 2.2, '#93887a', 0.55),
            crescent(cx, cy, 14.2, 10, 110, 2.6, '#7d6f5e', 0.45),
            group([path(cross, stroke='#6d6354', sw=2.4, sop=0.35), path(cross, '#15110e'),
                   path('M4 3.6 L10 3.2 M3.4 4 L3 10 M-2.8 10.2 L2.8 10.2', stroke='#8f8371', sw=1.1, sop=0.8)],
                  f'translate({cx} {cy}) rotate(14)')]


# ---------------------------------------------------------------- label
def paper(rng):
    # the three printed bands, each clipped by hand to the label outline
    top = 'M80 52.5 L850 55 L881 87 L880.6 182.5 L45 188.5 L45 82.5 Z'
    low = 'M45.8 361 L879.8 355 L879.5 437 L46 431.5 Z'
    s = [path(LABEL, stroke='#000000', sw=8, sop=0.16), path(LABEL, stroke='#000000', sw=4.5, sop=0.26),
         path('M80 55 L850 57.5 L882 89 L881 440 L46 434.5 L44 84 Z' + CUTOUT, '#000000', fop=0.35,
              extra=EVENODD),
         path(top, 'url(#sh_cream)'),
         path(BROWN + CUTOUT, 'url(#sh_brown)', extra=EVENODD),
         path(low, 'url(#sh_low)')]
    # blotches of the ageing print
    blotches = []
    for x, y, rx, ry, kind, op in (
            (110, 340, 70, 22, 'pale', 0.3), (120, 215, 80, 40, 'shade', 0.4), (820, 330, 70, 40, 'pale', 0.25),
            (810, 205, 90, 40, 'shade', 0.55), (460, 187, 260, 9, 'pale', 0.3), (300, 354, 200, 8, 'pale', 0.4),
            (700, 352, 160, 8, 'pale', 0.35), (95, 260, 55, 80, 'shade', 0.35)):
        blotches.append(ellipse(x, y, rx, ry, f'url(#sh_{kind})', op))
    # patches where the ink lies thinner or heavier
    for _ in range(110):
        x, y = rng.uniform(50, 876), rng.uniform(192, 356)
        kind = rng.choice(('pale', 'shade'))
        blotches.append(ellipse(round(x), round(y), rng.randint(5, 30), rng.randint(3, 15), f'url(#sh_{kind})',
                                round(rng.uniform(0.06, 0.2), 2)))
    s.append(group(blotches, clip='sh_ring'))
    for x, y, rx, ry, op in ((460, 428, 260, 14, 0.4), (150, 100, 110, 60, 0.07), (838, 416, 70, 20, 0.25)):
        s.append(ellipse(x, y, rx, ry, 'url(#sh_yellow)', op))
    # the coarse grain of the brown ink
    band = (46, 187, 879, 359)

    def on_band(x, y):
        return off_openings(x, y) and 189.5 - x * 0.007 < y < 360 - x * 0.007

    inks, grains = [], []
    for i, (color, n, op, sw, length, scale) in enumerate((('#150e07', 3600, 0.4, 1, (0.2, 1.2), 40),
                                                           ('#b39e74', 2700, 0.28, 0.9, (0.2, 1.1), 55),
                                                           ('#eee2bd', 450, 0.48, 0.95, (0.2, 1.3), 28),
                                                           ('#8a7752', 600, 0.28, 2.2, (0.3, 1.8), 30))):
        inks.append(f'<path id="sh_ink{i}" d="{flecks(rng, n, band, length, on_band, scale=scale)}"/>')
        grains += [again(f'sh_ink{i}', color, op, sw),
                   again(f'sh_ink{i}', color, round(op * 0.65, 2), round(sw * 0.85, 2), FLIP_X)]
    s.append(f'<defs>{"".join(inks)}</defs>')
    s.append(group(grains, clip='sh_ring'))
    # where the ink has rubbed off: along the cut edges and the foot of the band
    faint, bright = '', ''
    for i in range(380):
        t = rng.random()
        if t < 0.5:
            x = rng.uniform(47, 878)
            if rng.random() < 0.55:
                x = rng.choice((rng.gauss(120, 50), rng.gauss(850, 30), rng.gauss(620, 60)))
            x = min(max(x, 48), 876)
            y = 360.4 - x * 0.0072 - abs(rng.gauss(0, 4.5))
        elif t < 0.6:
            x, y = 878 - abs(rng.gauss(0, 2)), rng.uniform(186, 353)
        elif t < 0.72:
            x, y = 47 + abs(rng.gauss(0, 2.5)), rng.uniform(192, 356)
        else:
            a = rng.uniform(0, 2 * math.pi)
            r = 78 + abs(rng.gauss(0, 1.8))
            x = (657 if math.cos(a) > 0 else 270) + r * math.cos(a)
            if abs(math.cos(a)) < 0.25:
                x = rng.uniform(270, 657)
            y = 271 + r * math.sin(a)
        r = min(rng.expovariate(1.5) + 0.45, 2.6)
        if i % 3:
            faint += chip(rng, x, y, r)
        else:
            bright += chip(rng, x, y, r * 0.7)
    s += [path(faint, '#c9b88c', fop=0.5), path(bright, '#efe5c4', fop=0.75)]
    # fibre of the bare paper
    def bare(x, y):
        return y < 186 - x * 0.007 or y > 363 - x * 0.007

    sheet = (47, 55, 878, 433)
    s += [path(flecks(rng, n, sheet, (0.2, 1.8), bare, scale=90), stroke=color, sw=sw, sop=op)
          for color, n, op, sw in (('#8d7c52', 800, 0.17, 0.9), ('#fffdf4', 650, 0.5, 0.9))]
    for x, y, dx, dy in ((838, 300, 3, 17), (212, 96, 9, 1), (792, 130, 2, 11)):
        s.append(line(x, y, x + dx, y + dy, '#d9c99c', 0.6, 0.45, 'round'))
    for x, y, r, op in ((795, 90, 3.6, 0.2), (843, 168, 2.4, 0.35), (158, 172, 1.8, 0.45), (88, 105, 1.4, 0.3),
                        (748, 372, 2, 0.35), (520, 66, 1.4, 0.4)):
        s.append(circle(x, y, r, '#c9b460', op=op))
    # cut edges of the paper
    s += [path('M46 83 L80 53.2 L850 55.6 L880.4 87', stroke='#fffaf0', sw=1.3, sop=0.75),
          path('M46 430.5 L879 436', stroke='#f6f2de', sw=1.6, sop=0.8),
          path('M45.6 84 L46.4 430', stroke='#cfc6a8', sw=1.2, sop=0.5),
          path('M880.2 88 L879 435', stroke='#e8dfc2', sw=1.4, sop=0.6)]
    return s


def lines():
    s = []
    for d in ('M323 127.4 C420 126.6 520 126.4 600 125.2 S700 124.4 749 123.4',
              'M323 156.8 C420 156 500 156.4 590 155.4 S690 154.6 749 153.8'):
        s += [path(d, stroke='#ee5f4f', sw=3, cap='round'), path(d, stroke='#fb8f7c', sw=1, sop=0.5)]
    return s


def logo():
    """Traced at crop (150, 80) x8."""
    ink = '#2b2018'
    s = [path('M125 88 H1090 V518 H125 Z', stroke=ink, sw=25)]
    for y in (150, 274, 400):
        s.append(rect(950, y, 68, 48, ink, 12))
    # the swash capital
    s.append(path('M322 381 C260 402 176 374 171 292 C166 198 315 140 485 141 C590 142 665 164 703 188 '
                  'C697 212 668 214 645 204 C610 174 545 158 470 160 C325 164 214 214 212 294 '
                  'C210 354 258 388 322 381 Z', ink))
    # ve
    s.append(path('M346 262 C340 212 362 186 392 189 C424 194 424 228 398 254 C436 250 464 278 463 322 '
                  'C462 370 434 396 398 396 C362 396 344 368 345 330 Z '
                  + disc(389, 212, 12) +
                  ' M391 280 C380 288 382 362 398 372 C416 378 424 356 423 322 C422 288 408 272 391 280 Z',
                  ink, extra=EVENODD))
    # ie
    s.append(path('M590 362 C572 388 549 398 525 394 C493 388 478 358 480 320 C482 276 506 248 541 249 '
                  'C576 250 592 282 586 322 L527 323 C528 356 541 372 558 370 C570 369 580 360 590 346 Z '
                  'M529 300 L546 300 C550 274 545 265 539 266 C531 267 528 280 529 300 Z', ink, extra=EVENODD))
    # em: a hairline up-stroke, then two heavy stems
    s.append(path('M606 388 C628 370 636 330 652 298 C664 274 672 254 694 250 L704 252 L704 356 '
                  'C706 372 720 368 730 354 L730 254 L764 250 L764 362 C766 374 774 374 782 368 '
                  'C772 392 756 396 744 394 C732 392 730 382 730 376 C718 398 700 398 688 392 '
                  'C672 384 672 366 672 352 L672 296 C660 316 652 352 640 390 Z', ink))
    # a
    s.append(path('M797 285 C806 256 826 248 848 250 C878 252 886 270 886 296 L886 364 Q887 376 897 372 '
                  'C888 396 858 400 850 378 C836 398 808 402 796 384 C780 356 798 318 850 312 L850 288 '
                  'C850 262 826 262 818 290 Z M850 326 C830 330 822 346 826 362 C830 376 844 374 850 364 Z',
                  ink, extra=EVENODD))
    # the press printed these strokes thinner than their traced edge
    s += [group([letter.replace('/>', f' stroke="#e8e2ce" stroke-width="3.5"/>')]) for letter in s[4:]]
    return zoom(150, 80, 8, s)


def model():
    """'MK-60-6' on squared paper. Lettering traced at crop (180, 365) x6."""
    red = '#e7604d'
    x0, y0, x1, y1 = 163.5, 371, 475, 427.5
    s = [rect(x0, y0, x1 - x0, y1 - y0, '#f0e7d0', op=0.85)]
    d = ''.join(f'M{x0 + (x1 - x0) * i / 27:.1f} {y0}V{y1}' for i in range(28))
    d += ''.join(f'M{x0} {y0 + (y1 - y0) * i / 5:.1f}H{x1}' for i in range(6))
    s.append(path(d, stroke=red, sw=1.15, sop=0.9))
    ink = '#2d201b'
    six = ('M936 95 C916 74 882 68 854 82 C812 104 792 158 793 214 C795 268 828 296 870 296 '
           'C914 296 944 266 944 227 C944 188 916 160 878 160 C836 160 800 186 794 218')
    letters = [
        path('M113 306 V80 H163 L236 228 L310 80 H360 V306 H321 V148 L249 296 H224 L152 148 V306 Z', ink),
        path('M411 80 H452 V180 L560 79 H610 L503 180 L611 306 H560 L476 207 L452 229 V306 H411 Z', ink),
        path(six, stroke=ink, sw=35),
        group([path(six, stroke=ink, sw=35)], 'translate(610 -4)'),
        f'<ellipse cx="1105" cy="185" rx="79" ry="109" fill="none" stroke="{ink}" stroke-width="35"/>',
        circle(688, 184, 21, ink), circle(1298, 173, 19, ink),
    ]
    s.append(zoom(180, 365, 6, letters))
    return s


def badges():
    """The Fe and IEC I boxes. Traced at crop (490, 364) x8."""
    red, cream, ink = '#f26355', '#efe9d2', '#2c1712'
    s = [rect(25, 48, 550, 416, cream, 60, op=0.85), rect(722, 44, 910, 424, cream, 60, op=0.85),
         rect(56, 74, 492, 360, red, 40), rect(752, 68, 848, 368, red, 44),
         path('M158 130 L314 125 V170 L215 173 V234 L292 232 V268 L215 270 V392 L164 393 Z', cream),
         path('M845 313 V156 H897 L938 248 L981 156 H1031 V313 H993 V218 L953 304 H924 L882 218 V313 Z', ink),
         path('M1092 178 C1120 172 1170 170 1190 180 Q1205 188 1205 212 V262 Q1204 286 1186 292 '
              'C1160 300 1118 298 1090 290 M1118 235 H1198', stroke=ink, sw=34),
         path('M1270 156 H1306 V217 L1366 156 H1418 L1342 229 L1416 313 H1366 L1319 251 L1306 263 V313 H1270 Z',
              ink),
         rect(1496, 157, 31, 154, ink, 5)]
    rng = random.Random(3)
    # uneven take-up of the red: pale pinholes and darker clots
    worn = [path(flecks(rng, n, box, (0.2, 1.1)), stroke=color, sw=1, sop=op)
            for box in ((498, 375, 557, 417), (586, 374, 688, 417))
            for color, n, op in (('#fbd9c4', 60, 0.55), ('#b8342a', 50, 0.35))]
    return [zoom(490, 364, 8, s), *worn,
            fitted_text('e', 'Arial Bold.ttf', (527, 412.8), (549, 412.8), 30, cream, halo=False)]


def year():
    red = '#e96c58'
    s = [rect(708, 366, 70, 56.5, '#f1ead2', op=0.85)]
    d = ''.join(f'M{708.3 + 11.52 * i:.1f} 366V422.5' for i in range(7))
    d += ''.join(f'M708 {366.2 + 11.25 * i:.1f}H777.8' for i in range(6))
    s.append(path(d, stroke=red, sw=1.5, sop=0.92))
    # the two ones printed as bare slivers, the nines full
    s += [fitted_text('99', 'Arial.ttf', (728.5, 402.4), (751, 402.4), 15, '#2a1d16', halo=False),
          path('M725.2 388.6 L723.5 403 M725.2 389 L721.8 392.4', stroke='#2a1d16', sw=2, cap='round'),
          path('M756.2 388.4 L755 402.2', stroke='#2a1d16', sw=1.7, cap='round'),
          path('M756.2 389 L753.8 391.2', stroke='#2a1d16', sw=1, sop=0.7, cap='round')]
    return s


def prints():
    cream = '#eee6cd'
    s = lines()
    s.append(logo())
    s.append(fitted_text('ФЕВРАЛЬ', 'Arial.ttf', (175.3, 166.8), (282.8, 166.8), 14.6, '#ec6558', halo=False)
             .replace('stroke="#ec6558" stroke-width="0.25"', 'stroke="#ebe4d2" stroke-width="0.4"'))
    s.append(fitted_text('Цена 5', 'Arial Bold.ttf', (134.6, 329.5), (134.6, 253), 17.6, cream, halo=False))
    s.append(fitted_text('р.', 'Arial Bold.ttf', (134.6, 237), (134.6, 220), 17.6, cream, halo=False))
    s.append(fitted_text('Прейскурант', 'Arial Bold.ttf', (810.5, 345), (810.5, 195.5), 17, cream, halo=False))
    s.append(fitted_text('№ 137', 'Arial Bold.ttf', (835.6, 345), (835.6, 266), 18, cream, halo=False))
    return s + model() + badges() + year()


# ---------------------------------------------------------------- bay
def bay(rng):
    s = [path(BAY, stroke='#050408', sw=sw, sop=op) for sw, op in ((13, 0.12), (8, 0.18))]
    s += [path('M170 444 L755 444.5 L786 586 L136 586 Z', '#060509', fop=0.55),
         path(BAY, 'url(#sh_bay)'), *relief('sh_baygrain', ('#b4b1c2', 0.4), ('#000000', 0.5), 0.85, 0.65),
         again('sh_baygrain', '#9a97a9', 0.28, 0.8, 'translate(922 0) scale(-1 1)'),
         again('sh_baygrain', '#000000', 0.36, 0.9, 'translate(0 1041) scale(1 -1)'),
         line(178, 459.5, 747, 460, '#000000', 5, 0.18),
         path('M178 446 L747 446.5 L749 455.5 L176 455 Z', 'url(#sh_bevel)'),
         line(176, 456.5, 749, 457, '#09080c', 2.4, 0.75),
         line(180, 445.5, 746, 446, '#8f8a90', 1.1, 0.45),
         line(174.5, 447, 145, 584, '#77747c', 1.3, 0.4),
         line(750.5, 448, 778, 584, '#55525a', 1.2, 0.35)]
    # arrow panel, arrow traced at crop (300, 440) x4.2
    arrow = ((475, 320), (860, 320), (1058, 438), (872, 558), (475, 558), (556, 505), (318, 493), (392, 438),
             (318, 382), (556, 370))
    panel = [rect(15, 320, 1342, 236, '#171520', 4),
             line(15, 318, 1357, 320, '#85828c', 6, 0.65), line(15, 560, 1357, 562, '#5a5862', 4, 0.4),
             path('M' + ' L'.join(f'{x} {y}' for x, y in arrow) + ' Z', '#0c0a11')]
    for i, y in enumerate(range(327, 558, 16)):
        cuts = sorted(x0 + (x1 - x0) * (y - y0) / (y1 - y0)
                      for (x0, y0), (x1, y1) in zip(arrow, arrow[1:] + arrow[:1]) if min(y0, y1) <= y < max(y0, y1))
        x0, x1 = cuts[0] + 8, cuts[-1] - 6
        panel += [line(x0, y, x1, y, '#a9a8b4', 4.2, round(rng.uniform(0.38, 0.68) if i % 2 else
                                                            rng.uniform(0.55, 0.75), 2)),
                  line(x0 + 6, y + 6, x1 - 6, y + 6, '#262430', 5, 0.75)]
    panel.append(path('M475 320 L556 370 M860 320 L1058 438 L872 558 M318 382 L392 438', stroke='#85828e', sw=4,
                      sop=0.55))
    s.append(zoom(300, 440, 4.2, panel))
    # square openings for the guide pins
    for x, y, edge in ((312.5, 526, 342), (576, 527.5, 600)):
        s += [rect(x - 4, y - 4, 48 if x < 400 else 43, 44, '#050408', 17, op=0.3),
              rect(x - 1.5, y - 1.5, 43 if x < 400 else 38, 39, '#6d675c', 15, op=0.55),
              rect(x, y, 40 if x < 400 else 35, 36, '#080709', 14),
              rect(x + 3, y + 3, 30 if x < 400 else 22, 25, '#34312e', 10),
              path(f'M{edge} {y + 7} q4 10 0 22', stroke='#6a655e', sw=1.6, sop=0.55, cap='round'),
              sliver(x + 5, y + 36.5, x + (36 if x < 400 else 31), y + 36.5, 1.4, '#b9b2a4', 0.6),
              sliver(x + 5, y + 4.5, x + (30 if x < 400 else 22), y + 4.5, 1.2, '#8d877c', 0.35)]
    # round openings: the table shows through them
    s += [circle(cx, cy, 24, stroke='#050408', sw=4, op=0.22) for cx, cy in ((240, 556.5), (686.8, 559))]
    s += [circle(240, 556.5, 22, '#0a090c'), circle(240.5, 556.5, 20.2, 'url(#sh_table)'),
          path('M222 548 C228 530 256 532 260 552 C250 538 234 536 222 548 Z', '#2a272b', op=0.75),
          path('M221 561 C230 578 252 578 260 562 C254 571 228 572 221 561 Z', '#3a3634', op=0.7),
          path(arc(240, 556.5, 20.5, 25, 165), stroke='#c9c5bd', sw=1.3, sop=0.5),
          circle(686.8, 559, 22, '#0a090c'), circle(686.8, 559, 20.4, '#242225'),
          path('M679 540.5 C663 545 661 571 681 578.5 C674 566 672 552 690 538.8 C686 538.6 682 539.4 679 540.5 Z',
               'url(#sh_table)'),
          path(arc(686.8, 559, 20.6, 20, 150), stroke='#c9c5bd', sw=1.2, sop=0.45)]
    s += dark_screw(463.8, 481.5)
    return s


def side_numbers():
    s = []
    for x, y, w, h in ((42, 452.5, 52, 71.5), (831.5, 454, 53, 73)):
        s += [rect(x - 2, y - 2, w + 4, h + 4, '#0a090d', 11, op=0.45),
              rect(x, y, w, h, '#1a181f', 9)]
        s += [path(f'M{x + i} {y + h - 9} V{y + 9} Q{x + i} {y + i} {x + 9} {y + i} H{x + w - 9}',
                   stroke='#050408', sw=sw, sop=op, cap='round') for i, sw, op in ((2.5, 5, 0.3), (1.2, 2.4, 0.5))]
        s += [path(f'M{x + w} {y + 10} V{y + h - 9} Q{x + w} {y + h} {x + w - 9} {y + h} H{x + 8}',
                   stroke='#8b8891', sw=1.2, sop=0.4),
              sliver(x + 2, y + 2, x + w - 4, y - 0.5, 1.2, '#b4b1bc', 0.55)]
        x0, base = x + 13.5, y + h - 14
        two = (f'M{x0 + 2} {base - 31} C{x0 + 2} {base - 46} {x0 + 24} {base - 46} {x0 + 24} {base - 31} '
               f'C{x0 + 24} {base - 22} {x0 + 12} {base - 14} {x0 + 3} {base - 2} H{x0 + 26}')
        s += [group([path(two, stroke='#000000', sw=10, sop=0.35)], 'translate(-1.4 -1.6)'),
              group([path(two, stroke='#8e8b96', sw=8, sop=0.45)], 'translate(0.5 1.2)'),
              group([path(two, stroke='#54515c', sw=8, sop=0.6)], 'translate(-0.4 -0.9)'),
              path(two, stroke='#1d1b23', sw=7),
              sliver(x0 - 0.5, base + 2.4, x0 + 30, base + 2.4, 1.1, '#cfccd6', 0.75),
              sliver(x0 - 1, base - 29, x0 + 12, base - 29, 1.1, '#cfccd6', 0.7)]
    return s


# ---------------------------------------------------------------- shell (front)
def shell():
    rng = random.Random(1991)
    x, y, w, h, _ = WINDOW
    defs = (
        lin('sh_base', [(0, '#2e2b2d', 1), (0.12, '#28262a', 1), (0.45, '#252329', 1), (0.78, '#28262b', 1),
                        (1, '#2c292d', 1)])
        + lin('sh_side', [(0, '#06050a', 0.18), (0.22, '#06050a', 0), (0.72, '#17172a', 0), (1, '#17172a', 0.12)],
              0, 0, 1, 0)
        + lin('sh_cream', [(0, '#e5dec9', 1), (0.35, '#ece6d5', 1), (1, '#eae3d1', 1)], 0, 0, 1, 0.3)
        + lin('sh_brown', [(0, '#423627', 1), (0.45, '#47392a', 1), (1, '#59493a', 1)], 0, 0, 0.25, 1)
        + lin('sh_low', [(0, '#d9d8c5', 1), (0.5, '#dcdccb', 1), (1, '#d8d9c8', 1)], 0, 0, 1, 0)
        + rad('sh_pale', [(0, '#93805e', 1), (1, '#93805e', 0)])
        + rad('sh_shade', [(0, '#251b12', 1), (1, '#251b12', 0)])
        + rad('sh_yellow', [(0, '#a99a58', 1), (1, '#a99a58', 0)])
        + lin('sh_bay', [(0, '#222127', 1), (0.6, '#25242a', 1), (0.93, '#2a282d', 1), (1, '#474142', 1)])
        + lin('sh_bevel', [(0, '#5b555a', 1), (0.5, '#454047', 1), (1, '#2b292f', 1)])
        + lin('sh_table', [(0, '#c9c7c3', 1), (1, '#77726e', 1)], 0, 0, 0.8, 1)
        + lin('sc_head', [(0, '#dedacb', 1), (0.35, '#a7a08d', 1), (0.65, '#847c67', 1), (1, '#c4bda9', 1)],
              0.1, 0.05, 0.85, 0.95)
        + lin('sc_slot', [(0, '#1d1608', 1), (0.55, '#41361c', 1), (1, '#7d6c40', 1)], 0.2, 0, 0.7, 1)
        + rad('sc_well', [(0, '#000000', 0.7), (0.75, '#000000', 0.55), (1, '#000000', 0)])
        + rad('sc_dark', [(0, '#3b342d', 1), (1, '#201c1c', 1)], '0.4', '0.35', '0.7')
    )
    # the brown band without its cut-out, as two halves so no clip rule is needed
    defs += ('<clipPath id="sh_ring"><path d="M45 188.5 L463 185.6 V194.8 L270 194.5 C227 194.5 194 228 194 271 '
             'C194 314 227 347 271 347 H463 V358 L45.8 361 Z"/><path d="M463 185.6 L880.6 182.5 L879.8 355 L463 358 '
             'V347 H659 C701 347 733 315 733 271 C733 228 700 196 657 195.5 L463 194.8 Z"/></clipPath>')
    defs += f'<clipPath id="sh_body"><path d="{OUTLINE}"/></clipPath>'
    grit = random.Random(44)

    def bare_shell(x, y):
        if x - 3 < WINDOW[0] + WINDOW[2] and x + 3 > WINDOW[0] and WINDOW[1] - 3 < y < WINDOW[1] + WINDOW[3] + 3:
            return False
        if any(math.dist((x, y), c) < BOSS_R for c in HUBS):
            return False
        if 47 < x < 878 and 55 < y < 433 and off_openings(x, y):
            return False
        return not (178 < x < 746 and y > 446)

    defs += (f'<path id="sh_grain" d="{flecks(grit, 6200, (1, 2, 927, 585), (0.2, 1.3), bare_shell, patchy=0.4, scale=60)}"/>'
             f'<path id="sh_baygrain" d="{flecks(grit, 1500, (150, 458, 772, 583), (0.2, 1.1), patchy=0.4, scale=80)}"/>')
    glints = flecks(grit, 420, (1, 2, 927, 585), (0.2, 1.4), bare_shell, scale=45)
    s = [path(OUTLINE + HOLES, 'url(#sh_base)', extra=EVENODD),
         path(OUTLINE + HOLES, 'url(#sh_side)', extra=EVENODD)]
    shared = []
    s += grid(rng, shared)
    defs += ''.join(shared)
    specks = relief('sh_grain', ('#b2afc0', 0.34), ('#000000', 0.52), 0.85, 0.7)
    specks += relief('sh_grain', ('#9c99ab', 0.27), ('#000000', 0.44), 0.8, 0.65, FLIP_X)
    specks += [again('sh_grain', '#8f8c9c', 0.17, 0.75, TURN), path(glints, stroke='#e6e4ee', sw=1, sop=0.42)]
    s.append(group(specks, clip='sh_body'))
    # smooth shell under the clipped corners of the label
    s += [path('M43 50 H84 L43 88 Z', '#141216'), path('M846 52 H884 V92 Z', '#141216')]
    # the recess round the window and hubs: shadow along its lower edge
    s.append(path('M196 271 C196 316 228 345 271 345 L659 345.5 C701 345 731 315 731 271 '
                  'C728 310 700 336 659 336.5 L271 336 C230 336 199 310 196 271 Z', '#09080c', fop=0.85))
    s += paper(rng)
    # thickness of the paper round the cut-out
    s += [path(CUTOUT, stroke='#17110c', sw=1.6, sop=0.8),
          path('M195 280 C190 232 224 193.6 270 193.6 L657 194.6 C694 195 726 220 732 258', stroke='#f3ecd6',
               sw=1.5, sop=0.8),
          path('M732.5 262 C738 310 702 348 659 348.5 L271 348 C236 348 206 328 197 298', stroke='#e8dcb8',
               sw=1.6, sop=0.72)]
    s += prints()
    # raised collars round the hubs
    for cx, cy in HUBS:
        ring = disc(cx, cy, BOSS_R) + disc(cx, cy, HUB_R)
        s += [circle(cx, cy, r, stroke='#040307', sw=sw, op=op) for r, sw, op in ((63.5, 8, 0.2), (61, 4, 0.35))]
        s += [path(ring, '#1c1d26', extra=EVENODD),
              crescent(cx, cy, 55, 210, 330, 5, '#8a8ea2', 0.22),
              path(arc(cx, cy, 55.5, 195, 345), stroke='#4d5060', sw=6, sop=0.55, cap='round'),
              path(arc(cx, cy, 55.5, 20, 160), stroke='#0a0a10', sw=7, sop=0.65, cap='round'),
              circle(cx, cy, 59.5, stroke='#07060a', sw=1.6),
              path(arc(cx, cy, 58.5, 215, 320), stroke='#a6a8b6', sw=1, sop=0.4, cap='round'),
              path(arc(cx, cy, 58.8, 40, 140), stroke='#77798a', sw=0.9, sop=0.4, cap='round')]
    s += bay(rng)
    s += side_numbers()
    for spec in ((26.8, 27.5, 32, 1), (902.8, 30.5, -4, 2), (25.5, 560.5, 28, 3), (899.5, 562, 18, 4)):
        s += silver_screw(*spec)
    # the moulded edge
    s += [path(OUTLINE, stroke='#0d0c10', sw=2.4),
          path('M30 1.8 L898 1.8', stroke='#8f8880', sw=2.2, sop=0.65),
          path('M22 583.6 L143 584 M779 584 L906 583.6', stroke='#99928e', sw=1.6, sop=0.5),
          path('M926 40 V545', stroke='#6a6870', sw=1.2, sop=0.35)]
    return tidy(svg(defs, s))


def tidy(doc):
    """Round the long decimals of outlined lettering inside path data."""
    return re.sub(r' d="[^"]*"', lambda m: re.sub(r'\d+\.\d{3,}', lambda n: f'{float(n[0]):.2f}', m[0]), doc)


# ---------------------------------------------------------------- reels
def pack():
    defs = (rad('pk_face', [(0, '#180e0b', 1), (0.5, '#1d120c', 1), (0.82, '#1b110d', 1), (0.975, '#180f0d', 1),
                            (1, '#33241d', 1)])
            + lin('pk_light', [(0, '#000000', 0.18), (0.35, '#000000', 0), (0.7, '#7a4a3a', 0.06),
                               (1, '#7a4a3a', 0.14)], 0, 0, 0.3, 1))
    s = [circle(100, 100, 100, 'url(#pk_face)'), circle(100, 100, 100, 'url(#pk_light)')]
    for mid, color, op in ((-22, '#b8978a', 0.015), (158, '#b8978a', 0.015), (62, '#000000', 0.04),
                           (242, '#000000', 0.04)):
        for half in (34, 27, 20, 14, 8, 3):
            d = arc(100, 100, 98, mid - half, mid + half).replace('M', 'M100 100 L', 1) + ' Z'
            s.append(path(d, color, fop=op))
    return svg(defs, s, '0 0 200 200')


def hub():
    """The grey spool with its six drive teeth; the middle is open."""
    c = (100, 100)
    s = [path(disc(*c, 100) + disc(*c, 86), '#847e74', extra=EVENODD),
         circle(*c, 98.8, stroke='#55524d', sw=2.4),
         circle(*c, 92, stroke='#969086', sw=3, sop=0.6),
         circle(*c, 86.8, stroke='#bab4a8', sw=2, sop=0.8),
         circle(*c, 84, stroke='#15100c', sw=5, op=0.22), circle(*c, 81, stroke='#15100c', sw=5, op=0.1)]
    for k in range(6):
        s.append(group([path('M89 13 L111 13 L111.5 36 Q100 34.4 88.5 36 Z', '#969087'),
                        path('M89 35 Q100 33.4 111 35', stroke='#c4beb2', sw=1.6, sop=0.7),
                        line(89.4, 14, 89, 35, '#4a443d', 1.6, 0.6)], f'rotate({60 * k} 100 100)'))
    return svg('', s, '0 0 200 200')


def hub_light():
    c = (100, 100)
    glint = lambda r, a0, a1, sw, color, op: path(arc(*c, r, a0, a1), stroke=color, sw=sw, sop=op, cap='round')
    s = [glint(94, 200, 300, 10, '#2a2a30', 0.35), glint(94, 325, 50, 11, '#17161c', 0.42),
         glint(94, 75, 190, 8, '#d9d3c6', 0.2), glint(95, 115, 165, 3, '#ece7da', 0.35),
         glint(89, 215, 320, 2.4, '#d2cec4', 0.45), glint(97.5, 30, 140, 1.6, '#08070a', 0.6)]
    return svg('', s, '0 0 200 200')


# ---------------------------------------------------------------- front
def glass(rng):
    x, y, w, h, r = WINDOW
    s = [
        # the clear insert's bevelled rim
        path(rounded(x - 2.5, y - 3, w + 5, h + 6.5, 13), stroke='#3a383d', sw=5),
        path(f'M{x - 2} {y + 18} V{y + 8} Q{x - 2} {y - 3.4} {x + 11} {y - 3.4} H{x + w - 11} '
             f'Q{x + w + 2} {y - 3.4} {x + w + 2} {y + 9}', stroke='#b9bbbd', sw=2.8, sop=0.85, cap='round'),
        line(x + 6, y - 0.4, x + w - 6, y - 0.4, '#5c5b5f', 1.6, 0.8),
        path(f'M{x - 1} {y + h - 6} Q{x - 1} {y + h + 3.4} {x + 11} {y + h + 3.4} H{x + w - 11} '
             f'Q{x + w + 1} {y + h + 3.4} {x + w + 1.5} {y + h - 8}', stroke='#83807f', sw=2.6, sop=0.7,
             cap='round'),
        line(x + 8, y + h + 0.6, x + w - 8, y + h + 0.6, '#0b0a0b', 1.5, 0.75),
        # lenses where the insert thickens at either side
        path(f'M{x + 0.5} {y + 26} C{x + 12} {y + 44} {x + 7} {y + 72} {x + 0.5} {y + 96} Z', '#8f8c82', fop=0.45),
        path(f'M{x + w - 0.5} {y + 32} C{x + w - 10} {y + 50} {x + w - 7} {y + 70} {x + w - 0.5} {y + 92} Z',
             '#8f8c82', fop=0.34),
        path(f'M{x + 10} {y + 5} H{x + w - 14}', stroke='#d9d4cc', sw=1, sop=0.14),
        rect(x + 120, y + h - 34, 40, 34, 'url(#fr_red)'),
        rect(x, y, w, h, 'url(#fr_haze)', 10),
        path(f'M{x + 38} {y + 1} L{x + 78} {y + 1} L{x + 36} {y + h - 1} L{x + 8} {y + h - 1} Z', 'url(#fr_glare)'),
        path(rounded(x + 2.6, y + 2.8, w - 5.2, h - 5.6, 8), stroke='#a49c90', sw=0.7, sop=0.22),
        sliver(x + 14, y - 3.4, x + 96, y - 3.4, 1.4, '#ffffff', 0.5),
        sliver(x + 120, y - 3.2, x + 188, y - 3.2, 1, '#ffffff', 0.32),
        sliver(x + 20, y + h + 3.6, x + 130, y + h + 3.6, 1.4, '#d9d6d2', 0.6),
        sliver(x + w + 2.6, y + 14, x + w + 2.6, y + 70, 1.4, '#d9d6d2', 0.45),
    ]
    for _ in range(9):
        px, py = rng.uniform(x + 6, x + w - 20), rng.uniform(y + 8, y + h - 8)
        a, q = rng.uniform(-0.9, 0.2), rng.uniform(3, 15)
        s.append(line(round(px, 1), round(py, 1), round(px + q * math.cos(a), 1), round(py + q * math.sin(a), 1),
                      '#d5ccbc', 0.5, round(rng.uniform(0.08, 0.2), 2), 'round'))
    for _ in range(190):
        px, py = rng.uniform(x + 2, x + w - 2), rng.uniform(y + 2, y + h - 2)
        if rng.random() < 0.25:
            px, py = rng.gauss(x + 16, 12), rng.gauss(y + 16, 12)
            px, py = max(px, x + 2), max(py, y + 2)
        s.append(circle(round(px, 1), round(py, 1), round(rng.uniform(0.3, 0.6), 1), '#cfc6b4',
                        op=round(rng.uniform(0.1, 0.45), 2)))
    return s


def surface(rng):
    s = []
    # dust on shell and paper
    for _ in range(330):
        x, y = rng.uniform(4, 924), rng.uniform(4, 582)
        s.append(circle(round(x, 1), round(y, 1), round(rng.uniform(0.35, 0.9), 1),
                        '#e8e2d4' if rng.random() < 0.6 else '#0a0806', op=round(rng.uniform(0.12, 0.45), 2)))
    for x, y, r in ((341, 22, 2.2), (184, 9, 1.6), (131, 467, 1.5), (95, 572, 1.7), (818, 546, 1.4),
                    (609, 486, 1.2), (205, 515, 1.1)):
        s.append(circle(x, y, r, '#e9e2c8', op=0.75))
    for x, y, dx, dy in ((132, 447, 7, 5), (730, 512, 9, -3), (98, 203, 3, 11), (616, 70, 12, 2),
                         (868, 300, 2, 14), (520, 461, 16, 1)):
        s.append(line(x, y, x + dx, y + dy, '#e6e0d0', 0.6, 0.4, 'round'))
    return s


def front():
    rng = random.Random(137)
    defs = (rad('fr_red', [(0, '#6a2a20', 0.22), (1, '#6a2a20', 0)])
            + lin('fr_haze', [(0, '#d8cfc0', 0.045), (0.3, '#d8cfc0', 0), (0.75, '#d8cfc0', 0.01),
                              (1, '#d8cfc0', 0.035)], 0, 0, 1, 1)
            + lin('fr_glare', [(0, '#e9e2d6', 0.065), (0.5, '#e9e2d6', 0.02), (1, '#e9e2d6', 0)])
            + f'<clipPath id="fr_body"><path d="{OUTLINE}"/></clipPath>')
    return svg(defs, glass(rng) + [group(surface(rng), clip='fr_body')])


# ---------------------------------------------------------------- output
def main():
    layers = {'below': below(), 'shell': shell(), 'pack': pack(), 'hub': hub(), 'hub_light': hub_light(),
              'front': front()}
    build('svema', layers, hubs=HUBS, hub_r=HUB_R, pack_min=100, pack_max=244, window=WINDOW,
          drums=((92, 520), (836, 520)), drum_r=38, label=(316, 78.5, 440, 52), on_label=True,
          below=('below',), under_hubs=('shell',), over_hubs=('front',), left_fill=0.5)


if __name__ == '__main__':
    main()
