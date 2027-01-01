# /// script
# dependencies = ["fonttools"]
# ///
"""Hand-authored vector layers of the Sony Super Metal Master 60 cassette.

All geometry lives in a 928x586 space. Shapes inside `zoom(x, y, k)` use the
pixels of that k-times view with its origin at (x, y). To check against a photo:
    uv run tool/cassette/compare_skin.py --svg .tmp/sony_smm/preview.svg --ref PHOTO

Stacking order: shell (the dark inside), tape packs, body (the opaque white
front with its openings), hubs, hub light, front (hub rims, window, screws,
print). The moulding's grain is
part of the body layer, under the print.
"""
import math
import random
import re

from art import H, W, arc, build, circle, group, line, path, rect, svg, zoom
from svg_util import lin, rad, text_path, text_width

HUBS = ((270, 273), (657, 273))
HUB_R = 47
RIMS = ((270, 266), (658, 266))  # the moulded openings sit above the spool centres
RIM_R = 66
SLOT = (359, 247.5, 210, 37.5, 18.7)
INK = '#141019'

OUTLINE = ('M30 1.5 L898 1.5 Q920 2 920.3 24 L920.3 378 L926.8 386 L926.8 532 L920.3 541 L920 562 '
           'Q919 584.5 896 585.8 L30 586 Q8 584 7.4 562 L7.4 540 L1 532 L1 386 L7.4 378 L7.4 24 Q8 2 30 1.5 Z')


def slot_path(grow=0.0):
    x, y, w, h, r = SLOT
    x, y, w, h, r = x - grow, y - grow, w + 2 * grow, h + 2 * grow, r + grow
    return (f'M{x + r} {y} H{x + w - r} A{r} {r} 0 0 1 {x + w - r} {y + h} H{x + r} '
            f'A{r} {r} 0 0 1 {x + r} {y} Z')


def disc(cx, cy, r):
    return f'M{cx - r} {cy} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0 Z'


def crescent(cx, cy, r, a0, a1, w, color, op):
    """art.crescent with enough points that large ones do not facet."""
    outer, inner = [], []
    for i in range(49):
        a = math.radians(a0 + (a1 - a0) * i / 48)
        half = w / 2 * math.sin(math.pi * i / 48) ** 0.7
        for side, pts in ((half, outer), (-half, inner)):
            pts.append(f'{cx + (r + side) * math.cos(a):.2f} {cy + (r + side) * math.sin(a):.2f}')
    return path('M' + ' L'.join(outer + inner[::-1]) + ' Z', color, op=op)


# ---------------------------------------------------------------- inside
def shell():
    """What the window and the hub openings look into."""
    defs = f'<clipPath id="sh_body"><path d="{OUTLINE}"/></clipPath>'
    s = [rect(0, 0, W, H, '#11110d'),
         rect(355, 244, 116, 45, '#21231d'),
         rect(470, 244, 41, 45, '#13130f'),
         rect(510, 244, 63, 45, '#1c201c'),
         line(470.5, 246, 470.5, 287, '#07070a', 1.4, 0.7),
         line(510.5, 246, 510.5, 287, '#2f342e', 1.0, 0.5)]
    return svg(defs, [group(s, clip='sh_body')])


def pack():
    defs = (rad('pk_face', [(0, '#14100c', 1), (0.97, '#17120e', 1), (1, '#221d16', 1)])
            + lin('pk_light', [(0, '#6a6258', 0.06), (0.5, '#6a6258', 0), (1, '#000000', 0.18)], 0, 0, 0.3, 1))
    s = [circle(100, 100, 100, 'url(#pk_face)'), circle(100, 100, 100, 'url(#pk_light)')]
    for mid, spread, op in ((-7, 9, 0.016), (-7, 5, 0.018), (-6, 2, 0.022), (5, 3, 0.012),
                            (173, 10, 0.014), (174, 5, 0.017), (175, 2, 0.02), (187, 3, 0.012)):
        a, b = (math.radians(mid - spread), math.radians(mid + spread))
        s.append(path(f'M100 100 L{100 + 99 * math.cos(a):.1f} {100 + 99 * math.sin(a):.1f} A99 99 0 0 1 '
                      f'{100 + 99 * math.cos(b):.1f} {100 + 99 * math.sin(b):.1f} Z', '#b9ad9c', op=op))
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- moulded surface
DOTS = (('h.1', .1, 0), ('h1', 1, 0), ('v1', 0, 1), ('l1 1', 1, 1), ('l1-1', 1, -1))
DASHES = (('h2', 2, 0), ('h3', 3, 0), ('l2 1', 2, 1), ('l1 2', 1, 2), ('l2-1', 2, -1), ('v2', 0, 2))


def specks(points, color, width, op):
    """One path of short strokes; relative moves over sorted points keep it small."""
    d, px, py = '', 0, 0
    for i, (x, y, (cmd, ex, ey)) in enumerate(sorted(points, key=lambda q: (q[1] // 12, q[0]))):
        dx, dy = x - px, round(y - py, 1)
        d += (f'M{x} {y}' if i == 0 else f'm{dx:g}{"" if dy < 0 else " "}{dy:g}') + cmd
        px, py = x + ex, y + ey
    return path(d, stroke=color, sw=width, sop=op, cap='round')


def on_moulding(x, y):
    x0, y0, w, h, _ = SLOT
    if x0 - 1 < x < x0 + w + 1 and y0 - 1 < y < y0 + h + 1:
        return False
    return not any(math.hypot(x - cx, y - cy) < r for cx, cy, r in OPENINGS)


OPENINGS = tuple((x, y, 64) for x, y in RIMS) + ((243, 557, 20), (683, 557, 20), (335, 543, 17), (592, 543, 17)) \
    + tuple((x, y, 18) for x, y in ((33, 27), (896, 27), (33, 559), (895, 560), (463, 493)))


def sites(rng, cell, shapes):
    """One random spot per cell of the moulding: even cover without clumps, a little denser in patches."""
    out = []
    for gx in range(6, 920, cell):
        for gy in range(5, 582, cell):
            x, y = gx + rng.randrange(cell), gy + rng.randrange(cell)
            density = 0.9 + 0.1 * math.sin(x / 23 + 2 * math.sin(y / 41)) * math.sin(y / 17 + math.sin(x / 31))
            if rng.random() < density and on_moulding(x, y):
                out.append((x, y, rng.choice(shapes)))
    return out


def texture():
    """Relief and sensor noise: lit specks with their shadows, scratches, colour mottle."""
    rng = random.Random(70)
    s = [specks(sites(rng, 21, DOTS), color, 4.6, 0.028) for color in ('#c58fa8', '#74b584', '#7890c8', '#d4c478')]
    pairs = sites(rng, 7, DOTS)
    s += [specks(pairs, '#f6faea', 2.7, 0.043),
          specks([(x + 2, y + 1, c) for x, y, c in pairs], '#353c2e', 2.7, 0.027)]
    loose = sites(rng, 10, DOTS)
    s += [specks(loose[::2], '#f6faea', 1.7, 0.06), specks(loose[1::2], '#353c2e', 1.7, 0.042)]
    dashes = sites(rng, 19, DASHES)
    s += [specks(dashes, '#f6faea', 1.1, 0.05),
          specks([(x + 1, y + 1, c) for x, y, c in dashes], '#353c2e', 1.1, 0.036)]
    pits = sites(rng, 72, DOTS)
    s += [specks(pits, '#3c4232', 1.4, 0.16), specks([(x + 1, y + 1, c) for x, y, c in pits], '#f4f8e8', 1.2, 0.2)]
    return s


# ---------------------------------------------------------------- white front
def body():
    openings = slot_path() + ''.join(disc(x, y, RIM_R - 1) for x, y in RIMS)
    defs = (f'<clipPath id="bd_body"><path d="{OUTLINE}"/></clipPath>'
            + lin('bd_base', [(0, '#b1b4ab', 1), (0.3, '#b9bcb2', 1), (0.65, '#bec3b8', 1), (1, '#bbc2b6', 1)],
                  0, 0, 1, 0)
            + lin('bd_fall', [(0, '#ffffff', 0.04), (0.35, '#ffffff', 0.02), (0.7, '#000000', 0),
                              (1, '#30352a', 0.05)])
            + rad('bd_glow', [(0, '#d6dbcf', 0.28), (1, '#d6dbcf', 0)])
            + rad('bd_dim', [(0, '#63685a', 0.16), (1, '#63685a', 0)])
            + lin('bd_lip', [(0, '#d0d5c9', 0.05), (0.07, '#d2d7cb', 0.6), (0.5, '#d4d9cd', 0.7), (1, '#d6dbd2', 0.75)],
                  0, 0, 1, 0)
            + lin('bd_under', [(0, '#6f7566', 0.14), (0.1, '#6f7566', 0.05), (0.35, '#6f7566', 0)]))
    s = [path(OUTLINE + openings, 'url(#bd_base)', extra='fill-rule="evenodd"'),
         path(OUTLINE + openings, 'url(#bd_fall)', extra='fill-rule="evenodd"')]
    for x, y, rx, ry, kind, op in ((610, 70, 300, 120, 'glow', 0.8), (800, 300, 180, 200, 'glow', 0.5),
                                   (40, 330, 150, 300, 'dim', 0.4), (150, 560, 240, 120, 'dim', 0.3),
                                   (465, 436, 340, 44, 'glow', 0.95),
                                   (920, 560, 120, 100, 'dim', 0.5)):
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#bd_{kind})" opacity="{op}"/>')
    s += bay() + edges() + texture()
    return svg(defs, [group(s, clip='bd_body')])


def soft(d, color, *layers):
    """Stacked translucent strokes: (width, opacity), widest first."""
    return [path(d, stroke=color, sw=w, sop=op, cap='round') for w, op in layers]


def bay():
    """The raised trapezoid along the bottom with its bevelled lip."""
    outer = 'M145 590 L173.5 455 Q176.5 441.3 191 441.3 L738 441.3 Q753 442 756 456 L786 590 Z'
    inner = 'M153 590 L180.5 461 Q182.5 452.6 193 452.6 L735 452.6 Q745.5 453.4 747.5 462 L776.5 590 Z'
    right = 'M747 444 Q754.5 447 756.5 458 L785.5 590'
    flank = 'M187 444 Q176 446 173.8 457 L145.5 590'
    s = [path(outer, '#bbbfb4', fop=0.45),
         path(inner, 'url(#bd_under)'),
         path(outer + inner, 'url(#bd_lip)', extra='fill-rule="evenodd"')]
    s += soft('M196 447 H737', '#dde2d5', (15, 0.1), (10, 0.2), (5.5, 0.3), (2, 0.25))
    s += soft('M194 454.5 H737', '#7f8578', (6, 0.05), (3, 0.06), (1.4, 0.05))
    s += soft(flank, '#7e8479', (24, 0.035), (16, 0.045), (9, 0.055), (3.5, 0.07))
    s += soft(right, '#dee3da', (11, 0.14), (6.5, 0.24), (3, 0.25))
    s += soft('M753 444 Q761 449 763 462 L791 590', '#7d8376', (9, 0.045), (4.5, 0.07), (2, 0.08))
    s += soft('M747 463 L775 590', '#858b7e', (5, 0.05), (2, 0.08))
    return s


def edges():
    top = 'M12 22 Q13 4 32 3.6 L896 3.4 Q916 4 917.6 22'
    left = 'M9.6 378 V24 Q10 10 20 5'
    right = 'M918 24 V377 M918 542 V562'
    s = soft(OUTLINE, '#6f766c', (16, 0.035), (9, 0.05))
    s += soft(OUTLINE, '#a6adb0', (3.4, 0.25), (1.6, 0.45))
    # top edge catches the light
    s += soft(top, '#e8ecee', (7, 0.16), (4, 0.4), (2, 0.8))
    s += soft('M28 7.5 H900', '#d2d7cc', (6, 0.12), (3, 0.22))
    # cool bounce light down both walls
    s += soft(left, '#b4bdcb', (6, 0.18), (3.4, 0.35), (1.8, 0.6))
    s += soft('M9.6 541 V562 Q11 578 24 582', '#a9b1bd', (5, 0.18), (2.2, 0.5))
    s += soft(right, '#d0d6e0', (6, 0.18), (3.4, 0.35), (1.8, 0.6))
    # side tabs
    s += soft('M9 378 L3.4 386.5 V531.5 L9 540', '#aab4c2', (5, 0.25), (2.4, 0.7))
    s += soft('M918.8 378 L924.4 386.5 V531.5 L918.8 540', '#c8cfdc', (5, 0.25), (2.4, 0.7))
    s += soft('M8.8 386 V532', '#858c84', (4, 0.16), (1.4, 0.4))
    s += soft('M918.8 386 V533', '#959c90', (4, 0.16), (1.2, 0.4))
    s += soft('M30 584 H896', '#858a7e', (6, 0.14), (2.4, 0.35))
    return s


# ---------------------------------------------------------------- hubs
def hub():
    """Rotating sprite: the black bore and its six drive teeth. r=100 is 47 units."""
    defs = lin('hb_tooth', [(0, '#a7ab9f', 1), (0.5, '#c1c5b9', 1), (1, '#a4a89c', 1)], 0, 0, 1, 0)
    s = [circle(100, 100, 100, '#080705')]
    tooth = 'M85.5 3 Q100 1.4 114.5 3 L113.6 24.5 Q113 26 111 26 Q100 24.4 89 26 Q87 26 86.4 24.5 Z'
    for k in range(6):
        s.append(group([path(tooth, 'url(#hb_tooth)', stroke='#3b3e36', sw=1.6),
                        path('M89 23.4 Q100 21.8 111 23.4', stroke='#e0e4d8', sw=1.5, sop=0.8),
                        path('M93.5 6 L93.8 20', stroke='#d5d9cd', sw=2.6, sop=0.55, cap='round'),
                        path('M108 5 L107.6 20', stroke='#7f8378', sw=2, sop=0.5, cap='round')],
                       f'rotate({60 * k} 100 100)'))
    return svg(defs, s, '0 0 200 200')


def hub_light():
    """Static shade: the lower teeth sit a little deeper in shadow."""
    defs = lin('hl_shade', [(0, '#000000', 0), (0.55, '#000000', 0), (1, '#05070a', 0.16)])
    return svg(defs, [circle(100, 100, 100, 'url(#hl_shade)')], '0 0 200 200')


# ---------------------------------------------------------------- front
def hub_rims():
    s = []
    for (cx, cy), (hx, hy), spool in zip(RIMS, HUBS, (51, 50.6)):
        bore = (hx, hy - 0.8, 44.8)
        rng = random.Random(cx)
        grit = []
        while len(grit) < 160:
            x, y = rng.randint(cx - 52, cx + 52), rng.randint(cy - 52, cy + 52)
            if math.hypot(x - cx, y - cy) < spool - 1 and math.hypot(x - bore[0], y - bore[1]) > bore[2] + 1:
                grit.append((x, y, rng.choice(DOTS)))
        s += [path(disc(cx, cy, RIM_R - 0.6) + disc(cx, cy, spool), '#1d1a24', extra='fill-rule="evenodd"'),
              circle(cx, cy, 55.5, stroke='#0d0a0e', sw=8.6, op=0.85),
              circle(cx, cy, 61, stroke='#2a2734', sw=2.2, op=0.7),
              # the white spool, seen as a crescent down into the bore
              path(disc(cx, cy, spool) + disc(*bore), 'url(#fr_spool)', extra='fill-rule="evenodd"'),
              path(arc(bore[0], bore[1], bore[2] + 1, 190, 350), stroke='#b9beb1', sw=2, sop=0.6),
              path(arc(cx, cy, spool - 1.4, -25, 55), stroke='#c9cec4', sw=1.4, sop=0.65, cap='round'),
              specks(grit[::2], '#e8ecde', 1.5, 0.07), specks(grit[1::2], '#3a4032', 1.5, 0.06),
              # moulded lip of the opening
              circle(cx, cy, RIM_R - 0.4, stroke='#0c0a12', sw=3, op=0.4),
              circle(cx, cy, RIM_R - 0.7, stroke='#0c0a12', sw=1.6),
              circle(cx, cy, RIM_R + 1.3, stroke='#d2d7cc', sw=3.4, sop=0.22),
              circle(cx, cy, RIM_R + 0.9, stroke='#d2d7cc', sw=1.4, sop=0.6),
              circle(cx, cy, spool + 0.4, stroke='#4a4e47', sw=2, op=0.35),
              circle(bore[0], bore[1], bore[2], stroke='#3d4038', sw=2, op=0.18),
              crescent(cx, cy, RIM_R + 1, 5, 175, 2.6, '#eef1e8', 0.9),
              crescent(cx, cy, RIM_R + 1, 195, 300, 1.6, '#e2e6dc', 0.7)]
    return s


def window():
    x, y, w, h, _ = SLOT
    ends = [path(f'M{x + 10} {y + 2.4} Q{x - 0.5} {y + 6} {x + 0.5} {y + 19} Q{x + 1} {y + 31} {x + 11} {y + 35.4} '
                 f'Q{x + 7.5} {y + 22} {x + 10} {y + 2.4} Z', 'url(#fr_end)'),
            path(f'M{x + w - 10} {y + 2.4} Q{x + w + 0.5} {y + 6} {x + w - 0.5} {y + 19} '
                 f'Q{x + w - 1} {y + 31} {x + w - 11} {y + 35.4} Q{x + w - 7} {y + 20} {x + w - 10} {y + 2.4} Z',
                 'url(#fr_end)'),
            path(f'M{x + 4} {y + 9} Q{x + 2} {y + 18} {x + 5} {y + 29}', stroke='#b9beb0', sw=1.6, sop=0.6,
                 cap='round'),
            path(f'M{x + w - 5} {y + 8} Q{x + w - 2} {y + 17} {x + w - 4} {y + 27}', stroke='#c3c6c4', sw=1.8,
                 sop=0.7, cap='round')]
    glare = [path(f'M{x + 26} {y + 3} L{x + 52} {y + 3} L{x + 36} {y + h - 3} L{x + 16} {y + h - 3} Z',
                  '#cfd8d2', op=0.018),
             path(f'M{x + 33} {y + 3} L{x + 44} {y + 3} L{x + 28} {y + h - 3} L{x + 22} {y + h - 3} Z',
                  '#cfd8d2', op=0.022),
             line(x + 22, y + h - 4, x + w - 40, y + h - 4.6, '#8f968a', 1.2, 0.14, 'round')]
    rng = random.Random(6)
    dust = [(rng.randint(372, 556), rng.randint(252, 281), rng.choice(DOTS)) for _ in range(40)]
    return ends + glare + soft(f'M{x + 12} {y + 3} H{x + w - 12}', '#050406', (6, 0.25), (4, 0.3)) + [
        specks(dust, '#a8b0a0', 1, 0.07),
        line(x + 12, y + 1.8, x + w - 12, y + 1.8, '#050406', 3, 0.85),
        line(x + 12, y + h - 1.4, x + w - 12, y + h - 1.4, '#4a4f45', 1.6, 0.55),
        path(slot_path(-0.3), stroke='#15131a', sw=1),
        path(slot_path(1.4), stroke='#d5dacf', sw=3.2, sop=0.2),
        path(slot_path(1), stroke='#d5dacf', sw=1.4, sop=0.65),
        line(x + 16, y + h + 1.8, x + w - 16, y + h + 1.8, '#e4e8dd', 1.3, 0.8),
    ]


def screw(cx, cy, r, wall, glints):
    """A black screw deep in a counterbore; `wall` tints the lit side of the bore."""
    rng = random.Random(int(cx * 7 + cy))
    s = [circle(cx, cy, r + 1.6, stroke='#d3d8cc', sw=3.2, sop=0.22),
         circle(cx, cy, r + 0.9, stroke='#d3d8cc', sw=1.4, sop=0.5),
         crescent(cx, cy, r + 0.9, 0, 180, 2.2, '#e9ede3', 0.65),
         crescent(cx, cy, r + 2.6, 20, 160, 2.4, '#6d755c', 0.3),
         circle(cx, cy, r + 0.2, stroke='#100e10', sw=1.6, op=0.45),
         circle(cx, cy, r - 0.2, '#100e10'),
         crescent(cx, cy, r - 2.6, 110, 265, 4.6, wall, 0.75),
         crescent(cx, cy, r - 2.6, 140, 240, 2.4, wall, 0.5),
         crescent(cx, cy, r - 1.4, 280, 350, 2.2, wall, 0.5),
         crescent(cx, cy, r - 1.6, -20, 110, 2.6, '#25213c', 0.8),
         circle(cx, cy, r - 2.8, stroke='#6a6c68', sw=1, sop=0.22),
         circle(cx + 0.6, cy + 0.9, r - 4.6, '#131110', stroke='#080708', sw=1)]

    def patch(count, reach):
        out = []
        for _ in range(count):
            a, d = rng.uniform(0, math.tau), reach * rng.random() ** 0.5
            out.append((round(cx + d * math.cos(a)), round(cy + d * math.sin(a)), rng.choice(DOTS)))
        return out

    s += [specks(patch(40, r - 4), '#030302', 2.8, 0.5), specks(patch(34, r - 4), '#47462f', 2.2, 0.24),
          specks(patch(26, r - 5), '#5d5f57', 1.6, 0.22), specks(patch(14, r - 4), '#33221c', 2.8, 0.35),
          specks(patch(30, r - 1), '#3c3d34', 1.4, 0.3)]
    for a in (20, 80, 140):
        turn = f'transform="rotate({a} {cx + 0.6} {cy + 1})"'
        s += [path(f'M{cx - 5.4} {cy + 1} H{cx + 6.6}', stroke='#070606', sw=w, op=op, cap='round', extra=turn)
              for w, op in ((3.4, 0.25), (1.8, 0.6))]
    for x, y, gr, op in glints:
        dx, dy = rng.uniform(-gr, gr), rng.uniform(-gr, gr)
        shard = f'M{x - dx / 2:.1f} {y - dy / 2:.1f} l{dx:.1f} {dy:.1f}'
        s += soft(shard, '#8b8e80', (gr * 3.4, round(op * 0.16, 2)), (gr * 2.2, round(op * 0.3, 2)))
        s.append(path(shard, stroke='#c8ccc0', sw=gr * 1.3, sop=round(op * 0.8, 2), cap='round'))
    return s


def screws():
    return (screw(32.6, 26.6, 19, '#3f3e2a', ((29, 14.6, 1.1, 0.6), (19.6, 24, 1, 0.5), (38.6, 26.6, 1, 0.45),
                                               (28.8, 29, 1.2, 0.3), (32, 33, 1, 0.4), (37, 32, 0.9, 0.35)))
            + screw(895.6, 26.6, 19, '#37382c', ((901, 28.4, 1.5, 0.9), (899, 31.6, 1, 0.6),
                                                  (892.4, 32.6, 1, 0.5), (903.4, 30.4, 0.8, 0.55)))
            + screw(32.6, 559.2, 19, '#454530', ((26.8, 561.6, 1.4, 0.95), (31.8, 564.4, 1.4, 0.95),
                                                (36.4, 561.4, 1.1, 0.75), (27.2, 556.4, 0.9, 0.5)))
            + screw(895, 560, 19, '#2c2b30', ((894.6, 560.8, 1.5, 0.75), (899.6, 557.8, 1, 0.4),
                                              (897, 565, 0.9, 0.35)))
            + screw(463.2, 492.6, 19.6, '#33332a', ((467.6, 497.4, 1.2, 0.7), (464.6, 493.4, 0.9, 0.4),
                                                    (461, 499.6, 0.9, 0.3))))


def holes():
    s = []
    for cx, cy in ((243, 557), (683.3, 557.4)):
        s += [circle(cx, cy, 22.2, stroke='#d4d9cc', sw=1.4, sop=0.75),
              crescent(cx, cy, 22.2, 10, 180, 2, '#edf0e4', 0.85),
              circle(cx, cy, 21.6, stroke='#0b0908', sw=1.8, op=0.4),
              circle(cx, cy, 21.1, '#060504'),
              path(f'M{cx - 17} {cy - 8} Q{cx - 19} {cy + 14} {cx + 3} {cy + 19} Q{cx - 9} {cy + 11} '
                   f'{cx - 10} {cy + 1} Q{cx - 11} {cy - 8} {cx - 17} {cy - 8} Z', '#1b1a10', fop=0.7),
              path(f'M{cx - 13} {cy + 15.5} Q{cx} {cy + 13} {cx + 13} {cy + 15}', stroke='#1f1d14', sw=1.8, sop=0.7),
              crescent(cx, cy, 20.2, 195, 320, 2.2, '#17132c', 0.9)]
    for (cx, cy), x, w in (((334.6, 542.6), 316.2, 36.8), ((591.8, 543), 575.6, 33.2)):
        y = 525.6
        s += [circle(cx, cy, 29.2, stroke='#dde1d6', sw=5, sop=0.5),
              circle(cx, cy, 29.2, stroke='#1b1822', sw=1.6),
              rect(x - 1, y - 0.6, w + 2, 35.4, '#d8dccc', 14.5, op=0.85),
              rect(x - 0.5, y - 0.5, w + 1, 34, '#090805', 14, op=0.35),
              rect(x, y, w, 33, '#090805', 13.5),
              path(f'M{x + 0.8} {y + 12} V{y + 20} Q{x + 1.5} {y + 32} {x + 14} {y + 32.4} H{x + w - 13} '
                   f'Q{x + w - 2} {y + 32} {x + w - 1} {y + 21} Q{x + w - 6} {y + 27} {x + w - 14} {y + 26} '
                   f'H{x + 14} Q{x + 6} {y + 25} {x + 5} {y + 16} Z', '#333124'),
              path(f'M{x + 5} {y + 7} Q{x + 10} {y + 1.5} {x + w / 2} {y + 1.6}', stroke='#1a1530', sw=2,
                   sop=0.9, cap='round')]
    return s


# ---------------------------------------------------------------- print
def printed(text, x0, x1, baseline, cap, weight=0.35):
    size = cap / 0.716
    d = text_path(text, 'Arial.ttf', size)
    sx = (x1 - x0) / text_width(text, 'Arial.ttf', size)
    return group([path(d, stroke='#e0e5da', sw=2.1, sop=0.75),
                  path(d, '#1b1821', stroke='#1b1821', sw=0.6, sop=weight)],
                 f'translate({x0} {baseline}) scale({sx:.4f} 1)')


def small_print():
    # the roman numeral four, with its joined serifs
    four = ('M353.4 384.3 H366 M353.4 394 H358.4 M355.8 384.3 V394 M358.4 384.3 L361.4 394.2 L364.4 384.3')
    return ([printed('60', 446.6, 477, 238.8, 19.6, 0.55),
             printed('Super Metal Master', 400.6, 536.4, 162, 11.2),
             printed('Type', 318.2, 352.6, 394.5, 10.8)]
            + [path(four, stroke='#e0e5da', sw=2.6, sop=0.6), path(four, stroke='#1b1821', sw=1.15)]
            + [printed('(Metal)Position Metal Bias 70 \u00b5s EQ', 366.6, 619.5, 394.5, 10.8),
               printed('Advanced Modulation Control', 364.6, 572.2, 411.6, 10.8)])


def sony():
    """Traced at crop (404, 320) x14."""
    letters = (
        'M335 102 L360 102 L358 182 L338 182 C325 137 278 117 215 117 C165 117 137 130 137 150 '
        'C137 174 175 180 240 190 C325 204 376 224 376 275 C376 326 315 353 228 353 C180 353 140 344 114 331 '
        'L104 349 L80 349 L78 256 L100 256 C115 304 165 329 230 329 C282 329 310 316 310 292 '
        'C310 266 268 260 205 249 C118 235 70 214 70 166 C70 118 130 91 213 91 C260 91 294 99 318 112 Z',
        'M615 91 C722 91 798 145 798 221 C798 300 722 353 615 353 C508 353 434 300 434 221 '
        'C434 145 508 91 615 91 Z M615 114 C553 114 518 154 518 220 C518 290 555 331 617 331 '
        'C680 331 718 290 718 220 C718 154 677 114 615 114 Z',
        'M842 108 L945 108 L1122 262 L1122 132 L1077 128 L1077 108 L1208 108 L1208 128 L1166 134 L1166 347 '
        'L1130 347 L928 168 L928 321 L976 326 L976 347 L842 347 L842 326 L884 321 L884 132 L842 128 Z',
        'M1247 111 L1407 111 L1407 130 L1378 135 L1447 209 L1514 135 L1484 130 L1484 111 L1613 111 L1613 130 '
        'L1576 136 L1466 250 L1466 320 L1511 326 L1511 348 L1354 348 L1354 326 L1404 320 L1404 252 '
        'L1291 136 L1247 130 Z',
    )
    return zoom(404, 320, 14, [path(d, stroke='#e0e5da', sw=30, sop=0.75) for d in letters]
                + [path(d, INK, extra='fill-rule="evenodd"') for d in letters])


def smooth(pts):
    """Catmull-Rom through the traced points; a repeated point makes a sharp turn."""
    d = f'M{pts[0][0]} {pts[0][1]}'
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        if p1 == p2:
            continue
        if p0 == p1:
            p0 = p1
        if p3 == p2:
            p3 = p2
        d += (f' C{p1[0] + (p2[0] - p0[0]) / 6:.1f} {p1[1] + (p2[1] - p0[1]) / 6:.1f} '
              f'{p2[0] - (p3[0] - p1[0]) / 6:.1f} {p2[1] - (p3[1] - p1[1]) / 6:.1f} {p2[0]} {p2[1]}')
    return d


# (width, points) for each pen stroke of the handwritten name, in art space
SCRIPT = (
    # long tail and the S
    (2.6, ((293.4, 189.4), (290, 184.5), (286.4, 176), (284.8, 166), (286.4, 156.5), (291.6, 147), (299, 137),
           (309, 127.5), (320, 118), (329, 111), (340, 102.8), (350, 97), (360, 91), (370, 85.4), (380, 79.6),
           (389.5, 73.8))),
    (2.0, ((389.5, 73.8), (391.6, 72), (388.4, 70.6), (380, 71.8), (370, 75.4), (362, 81), (359, 87.4),
           (361, 94), (365.4, 102), (370.4, 110), (371.2, 116), (367, 121.8), (360, 126.2), (353, 126.6),
           (346, 124.2), (338, 119.6), (329, 112.8), (322, 109.4), (314.4, 108.4), (314.4, 108.4),
           (320, 106.6), (332, 102.4), (345, 98.6), (358, 94.6), (370, 93), (385, 92), (385, 92))),
    # u, p, e
    (2.6, ((391.6, 86.4), (387.4, 93), (383.8, 98), (383.8, 98), (389.6, 92), (388.2, 96.8), (392.6, 94),
           (394.2, 98), (397.6, 96.8), (403, 91.2), (408, 87), (408, 87))),
    (2.1, ((408, 87), (401.8, 98), (396.6, 106.8), (391.6, 115), (388, 119.4), (385.2, 118), (385.6, 113),
           (390.8, 105.8), (398, 97.2), (405.8, 91), (413, 90.6), (408, 96.8), (411.8, 96.8), (420, 92.6),
           (425, 90), (427.6, 86), (429.2, 87.2), (427.8, 90.4), (428.6, 93.2), (433.6, 94.2), (440, 95.2),
           (444, 98), (445.4, 104), (447.6, 106), (453, 103), (459.6, 100.4))),
    # the sweeping M
    (2.5, ((421.6, 67.6), (432.6, 63.2), (442.6, 60.4), (450.8, 59.2), (458.2, 60.2), (462.6, 64), (464.6, 70),
           (464, 77.6), (461.6, 84), (458, 91), (454, 97.6), (449, 105), (444, 112), (444, 112))),
    (2.5, ((455, 95), (460, 87.6), (466, 83), (471.8, 81.6), (474, 84.6), (472, 90), (468, 96.4), (464.4, 101),
           (464.4, 101), (470, 93), (473.4, 90.4), (477.4, 90.6), (476.2, 95), (475.4, 98.2), (478.4, 99),
           (481, 96), (485.8, 91), (487, 89), (488.6, 89.2), (488, 91.6), (485.4, 93.4), (486.2, 95.6),
           (490, 93.8), (494.2, 91.4))),
    # t of Metal and its long bar
    (3.0, ((509.8, 71.8), (507, 76.4), (503, 81.6), (499, 86.2), (494, 92), (491, 97), (488.8, 101))),
    (2.0, ((486.2, 81), (493, 79), (501.4, 77.4), (510, 76), (518, 75), (528.6, 74), (539, 73.6),
           (552.6, 73.8))),
    (2.5, ((497, 91.4), (501.4, 87.4), (505.8, 85), (506.6, 87), (506, 89.6), (508, 95), (510.8, 93.6),
           (514.2, 90), (519, 86.8), (524.2, 85.4), (527.6, 86.6), (530.8, 90), (534.2, 92.4), (538.4, 92.6))),
    # the second M
    (2.6, ((502.6, 50), (512.4, 44.4), (525, 38.2), (537.6, 34.2), (548.8, 32.6), (557.4, 34.4),
           (562.4, 39), (564, 46.2), (562.4, 54), (558.8, 63.8), (553.8, 73.8), (548.6, 83), (542.4, 91.6),
           (536, 99), (532.6, 102.6))),
    # a, s
    (2.6, ((545, 86.4), (550.8, 79), (555.8, 76.6), (561.4, 76), (563.6, 79), (563, 84), (560, 88.8),
           (555.6, 93.8), (552, 97), (552, 97), (558, 90), (564.6, 87.4), (564, 91), (560.8, 96), (563.6, 95.8),
           (568.6, 90), (575, 87), (580, 85.6), (578.6, 90), (575.2, 91.4), (575.2, 93.8), (578.8, 95),
           (582.2, 91), (588, 86), (592, 81), (591, 86), (587.4, 92), (590.6, 93), (594, 91.2), (593.4, 88.4),
           (591.4, 87.2), (596.4, 84))),
    # t, e, r and the t bar
    (3.0, ((621.6, 63.4), (616.6, 65.8), (611.6, 71.4), (607, 76.2), (603.4, 82), (600.2, 87), (600.8, 89),
           (604, 88.2), (608.4, 85.6), (610.6, 81), (611.6, 79), (610.2, 83.6), (611.6, 85), (620, 83),
           (628.4, 82), (628.4, 82), (626, 88), (625.2, 90.6), (631, 90.2), (638, 89.2), (645, 88.6))),
    (2.1, ((599, 73.8), (608, 72), (616.2, 71.8), (627, 73), (635.2, 74.4))),
)


def script():
    halo = [path(smooth(p), stroke='#e0e5da', sw=w + 2.2, sop=0.7, cap='round') for w, p in SCRIPT]
    face = [path(smooth(p), stroke=INK, sw=w, cap='round') for w, p in SCRIPT]
    # where the pen doubled back the ink floods
    blobs = [path(d, INK) for d in (
        'M385 97.4 L389.4 91.6 L391.2 87.4 L392 91.4 L394.6 93.6 L393 96 L389.6 94.6 L388 97 Z',
        'M397 95.4 L403.4 90.4 L408 87.2 L407.4 90.8 L412.6 90.2 L414 92 L409.4 94.6 L410.8 96.4 L405 97.2 Z',
        'M503 86.4 L506 84.6 L507.4 89 L504.6 90.6 L502 89.6 Z',
        'M574.4 91.6 L579.4 89.4 L580.6 93.4 L578 96 L574.8 94.4 Z')]
    # the broad down strokes of the nib
    nib = [path(d, stroke=INK, sw=3.8, cap='round') for d in
           ('M449.4 104.4 L444.4 111.4', 'M538.6 95.6 L533 102.2', 'M556 92.6 L552.4 96.6')]
    bleed = [path(smooth(p), stroke=INK, sw=w + 0.9, sop=0.25, cap='round') for w, p in SCRIPT]
    return halo + bleed + face + blobs + nib


def side_a():
    d = 'M76.6 63.8 L89.3 33 L102.2 63.8 M82.2 52.8 H96.6'
    return [path(d, stroke='#e0e5da', sw=5.2, sop=0.55, cap='round'), path(d, stroke=INK, sw=2.6, cap='round')]


def surface():
    """The few specks and nicks the photo shows on the moulding. Seeded."""
    rng = random.Random(60)
    s = []
    for x, y, r, op in ((887, 444, 1.2, 0.35), (257.5, 465, 1, 0.3), (119, 530, 1.2, 0.25), (590, 487, 1, 0.25),
                        (614, 489, 0.9, 0.25), (620, 522, 0.9, 0.25), (454.5, 455, 0.9, 0.3)):
        s += [circle(x, y, r * 1.9, '#55594c', op=round(op * 0.3, 2)), circle(x, y, r, '#55594c', op=op)]
    s.append(path('M871 531.5 L874.6 525.5', stroke='#6d7165', sw=1.3, sop=0.3, cap='round'))
    s.append(path('M922 300 l-1.4 5', stroke='#6d7165', sw=1.2, sop=0.4, cap='round'))
    for _ in range(90):
        x, y = rng.uniform(14, 914), rng.uniform(8, 578)
        s.append(circle(round(x, 1), round(y, 1), round(rng.uniform(0.3, 0.7), 1),
                        '#f0f3e8' if rng.random() < 0.4 else '#4d5144', op=round(rng.uniform(0.15, 0.4), 2)))
    return s


def front():
    defs = (f'<clipPath id="fr_body"><path d="{OUTLINE}"/></clipPath>'
            + lin('fr_spool', [(0, '#868c80', 1), (0.3, '#969c90', 1), (1, '#acb1a5', 1)])
            + lin('fr_end', [(0, '#6e7267', 1), (0.5, '#93968e', 1), (1, '#5b5e55', 1)]))
    s = hub_rims() + window() + screws() + holes() + small_print() + [sony()] + script() + side_a()
    return svg(defs, s + [group(surface(), clip='fr_body')])


# ---------------------------------------------------------------- output
def compact(doc):
    def short(m):
        return f'{float(m[0]):.2f}'.rstrip('0').rstrip('.')
    return re.sub(r' d="[^"]*"', lambda d: re.sub(r'-?\d+\.\d{3,}', short, d[0]), doc)


def main():
    layers = {'shell': shell(), 'pack': pack(), 'body': body(), 'hub': hub(), 'hub_light': hub_light(),
              'front': front()}
    build('sony_smm', {name: compact(doc) for name, doc in layers.items()}, hubs=HUBS, hub_r=HUB_R, pack_min=95, pack_max=205,
          window=(SLOT[0], SLOT[1], SLOT[2], SLOT[3], SLOT[4]), drums=((98, 524), (830, 524)), drum_r=37.5,
          label=(204, 417, 520, 53), on_label=False, under_hubs=('body',))


if __name__ == '__main__':
    main()
