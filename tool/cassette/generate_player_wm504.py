# /// script
# dependencies = ["fonttools"]
# ///
"""Vector layers of the Sony Walkman WM-504 (clear lid), drawn behind the cassette.

All geometry is in cassette units on the 684x980 body rectangle; shapes inside
`zoom(x, y, k)` use the pixels of that k-times view of the reference.

    uv run tool/cassette/generate_player_wm504.py
    uv run tool/cassette/compare_skin.py --svg .tmp/players/wm504/preview.svg \\
        --ref .tmp/refs/players/wm504.png --out .tmp/players/wm504/compare

Writes body.svg, spindle.svg (rotates) and lid.svg (the lid lettering, drawn
over the cassette).
"""
import math
import os
import random
import re

from art import (ROOT, arc, circle, crescent, fitted_text, grain, group, line, path, rect, sliver,
                 svg, zoom)
from svg_util import lin, rad

W, H = 684, 980
SPINDLES = ((287, 280), (287, 670))
SPINDLE_R = 31
PITCH = 6.3

OUTLINE = ('M46 2 L628 2.5 Q667 4 671 42 L675 214 Q676 222 683 232 L683 938 Q680 976 640 978 '
           'L48 978 Q8 977 4.5 938 L3 46 Q5 3 46 2 Z')
CHASSIS = 'M40 44 H486 L498 20 H634 V930 H40 Z'
PLATE = ('M120 736 V302 C122 262 140 226 166 196 C196 152 240 124 290 122 C334 122 372 140 404 172 '
         'L428 196 L458 204 V762 L441 768 L431 765 L322 793 Q292 799 268 793 L137 765 Q120 755 120 736 Z')
WHEEL = (288, 292)


def clip(name, d):
    return f'<clipPath id="wm504_{name}"><path d="{d}"/></clipPath>'


def url(name):
    return f'url(#wm504_{name})'


def grad(name, stops, x1=0, y1=0, x2=0, y2=1):
    return lin(f'wm504_{name}', stops, x1, y1, x2, y2)


def radial(name, stops, cx='0.5', cy='0.5', r='0.5'):
    return rad(f'wm504_{name}', stops, cx, cy, r)


def glow(cx, cy, rx, ry, color, op):
    """A soft blob: 'white' or 'black' light falloff."""
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{url(color)}" opacity="{op}"/>'


def ramp(points, t):
    """Piecewise-linear lookup in ((at, value), ...)."""
    if t <= points[0][0]:
        return points[0][1]
    for (a, va), (b, vb) in zip(points, points[1:]):
        if t <= b:
            return va + (vb - va) * (t - a) / (b - a)
    return points[-1][1]


# ---------------------------------------------------------------- dot textures
def row_def(name, x0, x1, pitch, size):
    n = int((x1 - x0) / pitch) + 1
    d = f'M{x0} 0h{size}' + f'm{pitch - size:.2f} 0h{size}' * (n - 1)
    return f'<path id="wm504_{name}" d="{d}" fill="none"/>'


def rows(name, y0, y1, pitch, size, color, opacity, dx=0.0, dy=0.0, rng=None):
    """One <use> of a dot row per line; opacity: ((y, value), ...)."""
    out, y = [], y0
    while y < y1:
        op = ramp(opacity, y) * (rng.uniform(0.86, 1.1) if rng else 1)
        if op > 0.02:
            out.append(f'<g stroke="{color}" stroke-width="{size}" stroke-opacity="{min(op, 1):.2f}">'
                       f'<use href="#wm504_{name}" transform="translate({dx} {y + dy:.2f})"/></g>')
        y += pitch
    return out


def specks(rng, x, y, tones):
    """Random grain in a box, one path per (colour, count, size, opacity) tone."""
    out = []
    for color, count, size, op in tones:
        d = ''.join(f'M{rng.uniform(*x):.1f} {rng.uniform(*y):.1f}h{size}' for _ in range(count))
        out.append(path(d, stroke=color, sw=size, sop=op))
    return out


# ---------------------------------------------------------------- small parts
def screw(cx, cy, r=14.5, lit=1.0, slot=30):
    s = [circle(cx, cy, r + 2.4, '#120d20', op=0.85),
         path(arc(cx, cy, r + 2.6, 190, 320), stroke='#07040f', sw=2.6),
         path(arc(cx, cy, r + 1.6, 10, 170), stroke='#f2f1f8', sw=1.8, sop=round(0.85 * lit, 2), cap='round'),
         circle(cx, cy, r - 1.6, url('recess')),
         circle(cx, cy, r * 0.68, url('head'), op=round(0.55 + 0.45 * lit, 2)),
         crescent(cx, cy, r * 0.5, 195, 320, 3.6, '#ffffff', 0.9 * lit)]
    for a in (slot, slot + 90):
        dx, dy = r * 0.46 * math.cos(math.radians(a)), r * 0.46 * math.sin(math.radians(a))
        s.append(path(f'M{cx - dx:.1f} {cy - dy:.1f} L{cx + dx:.1f} {cy + dy:.1f}', stroke='#0b0716',
                      sw=2.1, sop=0.85, cap='round'))
    s.append(circle(cx, cy, 1.8, '#0b0716'))
    return s


def hole(cx, cy, r, rim='#f4f3f8', op=0.8, face='#1a1528'):
    return [circle(cx, cy, r * 1.9, '#d6d4de', op=round(op * 0.75, 2)),
            circle(cx, cy, r, face),
            path(arc(cx, cy, r * 1.55, 20, 160), stroke=rim, sw=1.4, sop=op, cap='round'),
            path(arc(cx, cy, r * 1.55, 200, 340), stroke='#3b364a', sw=1.4, sop=0.6, cap='round')]


def roller(cx, cy, r=29):
    return [circle(cx, cy, r + 3, '#140f22', op=0.75),
            circle(cx, cy, r, url('roller')),
            circle(cx, cy, r - 1, stroke='#8d889c', sw=1.4, sop=0.6),
            path(arc(cx, cy, r - 2.5, 180, 300), stroke='#f1eff6', sw=2.6, sop=0.85, cap='round'),
            circle(cx, cy, r * 0.66, '#1c1629'),
            circle(cx, cy, r * 0.43, url('pin')),
            path(arc(cx, cy, r * 0.5, 150, 290), stroke='#f7f4e8', sw=2.2, sop=0.75, cap='round'),
            circle(cx + 2, cy + 2, r * 0.19, '#0e0919'),
            circle(cx - 3, cy - 4, 2, '#ffffff', op=0.8)]


# ---------------------------------------------------------------- SONY wordmark
def sony_glyphs():
    """Upright wordmark, baseline y=0, cap height 32, 207 wide."""
    return (
        'M35 -32 H41 V-20 H36 C34 -26 29 -28.5 21 -28.5 C13 -28.5 9 -27 9 -23.5 C9 -20.5 13 -19.5 23 -18 '
        'C35 -16.5 41 -14 41 -9 C41 -2.5 33 1 21 1 C15 1 11 -0.5 8 -2 L6 0 H0 V-12 H5 C7 -6 13 -3 21 -3 '
        'C29 -3 33 -5 33 -8.5 C33 -11.5 28 -12.5 18 -14 C6 -15.8 1 -18.5 1 -23 C1 -29 9 -33 20 -33 '
        'C26 -33 30 -31.5 33 -30 Z',
        'M51 -16 C51 -26 61 -33.5 74.5 -33.5 C88 -33.5 98 -26 98 -16 C98 -6 88 1.5 74.5 1.5 '
        'C61 1.5 51 -6 51 -16 Z M60.5 -16 C60.5 -8.5 66 -2.8 74.5 -2.8 C83 -2.8 88.5 -8.5 88.5 -16 '
        'C88.5 -23.5 83 -29 74.5 -29 C66 -29 60.5 -23.5 60.5 -16 Z',
        'M103 -32 H118 L144 -9 V-28.5 H139 V-32 H155 V-28.5 H150 V1 H144 L114 -25 V-3.5 H120 V0 H103 V-3.5 '
        'H108.5 V-28.5 H103 Z',
        'M162 -32 H182 V-28.5 H177.5 L187 -18 L196 -28.5 H191 V-32 H207 V-28.5 H202 L189 -13.5 V-3.5 H195 '
        'V0 H172 V-3.5 H178.5 V-13 L166 -28.5 H162 Z',
    )


def wordmark(transform, fill, op, stroke=None):
    return group([path(d, fill, stroke=stroke, sw=0.8, extra='fill-rule="evenodd"') for d in sony_glyphs()],
                 transform, op=op)


# ---------------------------------------------------------------- body
def case_back():
    s = [rect(0, 0, W, H, url('shell')),
         rect(16, 16, 652, 944, '#1b1628', 30),
         path('M22 60 Q22 22 60 20 H640 Q662 22 664 48', stroke='#0b0716', sw=7, sop=0.9)]
    return s


def chassis(rng):
    base = [path(CHASSIS, url('chassis'))]
    inner = [
        # light falls from the top centre; the right and lower parts sink into violet shadow
        glow(270, 120, 260, 130, 'white', 0.75),
        glow(60, 120, 90, 110, 'white', 0.35),
        glow(105, 420, 60, 220, 'white', 0.18),
        glow(600, 300, 150, 300, 'black', 0.3),
        glow(550, 640, 160, 260, 'black', 0.42),
        glow(40, 690, 110, 260, 'black', 0.35),
    ]
    light = ((44, 0.15), (80, 0.7), (150, 0.95), (300, 0.62), (480, 0.42), (620, 0.38), (760, 0.5),
             (860, 0.48), (932, 0.45))
    dark = ((44, 0.4), (80, 0.22), (200, 0.15), (320, 0.4), (500, 0.5), (700, 0.5), (932, 0.5))
    inner += rows('row', 45, 932, PITCH, 2.5, '#0d081c', dark, dx=2.5, dy=2.5)
    inner += rows('row', 45, 932, PITCH, 2.5, '#f6f3fc', light, rng=rng)
    # the dots die away into shadow towards the right and beside the label
    inner += [glow(610, 420, 120, 340, 'black', 0.4), glow(600, 820, 120, 150, 'black', 0.6),
              glow(300, 130, 220, 90, 'white', 0.3)]
    inner += specks(rng, (44, 118), (326, 700), (('#f4f2fb', 420, 2.0, 0.34), ('#0b0618', 420, 2.0, 0.32)))
    inner += specks(rng, (44, 420), (46, 190), (('#ffffff', 420, 2.0, 0.55), ('#3a3450', 300, 1.6, 0.25)))
    inner += [rect(470, 774, 162, 152, '#1c122b', 10, op=0.78), rect(462, 200, 166, 560, '#1d1430', op=0.16)]
    inner += [rect(x, 827, 2.6, 2.4, '#d9d5e8', op=0.55) for x in range(498, 598, 7)]
    return base + [group(inner, clip='wm504_chassis')]


def top_rail(rng):
    """Dark moulding along the top edge with its ledges."""
    s = [path('M36 20 H486 V42 H420 L404 48 H62 L50 60 H36 Z', '#181325'),
         rect(40, 48, 446, 34, url('topfade')),
         path('M44 22 H480', stroke='#c9c6d8', sw=2.2, sop=0.45),
         path('M44 27 H480', stroke='#07040f', sw=3),
         rect(262, 25, 220, 7, '#4d4860', 3, op=0.75),
         line(264, 26, 478, 26.5, '#b9b5ca', 1.2, 0.55),
         path('M262 36 H436', stroke='#8f8aa2', sw=3.4, sop=0.65),
         path('M264 35 H300 M318 35.4 H390 M402 35.2 H434', stroke='#f2f0f8', sw=1.4, sop=0.8),
         path('M200 43 L250 45 H398 L406 40 H424 L432 34 H486', stroke='#0b0716', sw=4),
         path('M398 47 L408 42.5 H426 L434 37 L446 36 L460 44 H486 V38 L470 34 H438 Z', '#eceaf2', op=0.9),
         path('M86 38 H128 L138 46 H246', stroke='#5c566f', sw=1.6, sop=0.7),
         path('M92 31 H120', stroke='#7b2a3c', sw=3, sop=0.75),
         rect(74, 30, 20, 22, '#241e35', 5), line(76, 32, 92, 32, '#a9a5bb', 1.4, 0.5)]
    for x, w in ((60, 10), (103, 4), (178, 5), (215, 8), (252, 4)):
        s.append(rect(x, 5, w, 7, '#f4f3f8', 2, op=0.8))
    for _ in range(70):
        x = rng.uniform(100, 250)
        s.append(rect(round(x, 1), round(rng.uniform(30, 46), 1), round(rng.uniform(1, 7), 1), 1.2, '#b7b2c8',
                      op=round(rng.uniform(0.1, 0.35), 2)))
    return s


def top_details():
    s = []
    s += hole(145, 129, 3.4) + hole(235, 83, 3.2) + hole(404, 154, 4.6)
    s += [circle(287.5, 65, 10, '#6b677a'), path(arc(287.5, 65, 9, 180, 320), stroke='#221d31', sw=2.6),
          path(arc(287.5, 65, 10, 20, 140), stroke='#f7f6fb', sw=1.6),
          circle(311, 61, 3.4, '#221c31'),
          rect(303.5, 84, 34, 17.5, '#241d39', 4), rect(306, 86, 29, 5, '#0f0a20', 2),
          line(307, 102.5, 334, 102.5, '#ffffff', 1.8, 0.95),
          path('M234.5 110 V123', stroke='#2d2840', sw=6.5, cap='round'),
          path('M236 114 V124', stroke='#ded9ee', sw=1.6, cap='round')]
    # serial sticker, its right end under the bracket
    s += [rect(385.5, 72, 104, 54, '#f4f3f7', 5),
          rect(385.5, 72, 104, 54, url('sticker'), 5),
          fitted_text('SERIAL', 'Arial Bold.ttf', (419.5, 90.5), (484, 90.5), 13.6, '#1c1826', halo=False)]
    one = 'M419.5 101.5 L425.5 96.5 V121'
    s.append(path(one, stroke='#2a2534', sw=2.5))
    for cx in (447, 471):
        s.append(path(f'M{cx - 8.4} 108.7 C{cx - 8.4} 92.5 {cx + 8.4} 92.5 {cx + 8.4} 108.7 '
                      f'C{cx + 8.4} 125 {cx - 8.4} 125 {cx - 8.4} 108.7 Z', stroke='#2a2534', sw=2.5))
    return s


def bracket():
    """Bright metal door catch in the top right corner, authored on the (440, 0) x5 view."""
    s = [
        path('M215 100 H300 V92 H975 V765 L900 775 H420 L300 750 H150 L140 720 L215 650 Z', url('steel')),
        path('M215 100 H290 V300 L215 330 Z', '#a29faf'),
        path('M305 92 H850 V130 L840 600 L780 620 H420 L300 500 V300 L290 210 Z', '#2a2438'),
        path('M305 92 H850 V150 L640 128 H305 Z', '#4a4558'),
        # folded lever and the slot under it
        path('M372 340 L520 345 L836 606 L780 606 L700 500 H372 Z', '#17111f'),
        path('M372 440 H650 V505 H372 Z', url('steel'), op=0.75),
        rect(372, 500, 300, 40, '#0f0a19'),
        rect(408, 520, 300, 66, '#241e31', 10),
        path('M420 552 H640', stroke='#9995a8', sw=12, cap='round'),
        rect(628, 556, 84, 34, url('steel'), 16),
        path('M780 390 H850 V330 L965 360', stroke='#d9d7e0', sw=16, sop=0.8),
        path('M470 340 H530 L836 600 V640 L790 650 Z', '#191324', op=0.85),
        # chrome knob
        rect(345, 105, 122, 68, url('chrome'), 16),
        path('M362 120 H450', stroke='#ffffff', sw=10, cap='round', sop=0.85),
        rect(352, 172, 34, 70, url('chrome'), 8),
        # right-hand flange
        path('M852 112 H972 L960 765 H846 Z', url('flange')),
        path('M860 120 V740', stroke='#ffffff', sw=8, sop=0.6),
        path('M968 112 L956 765', stroke='#171122', sw=10, sop=0.8),
        path('M300 750 L420 775 H900', stroke='#1c1629', sw=14),
        path('M330 758 H830', stroke='#eeedf3', sw=6, sop=0.7),
        path('M218 102 V640 L150 715', stroke='#f3f2f7', sw=9, sop=0.8),
        path('M238 706 Q250 670 300 688 L390 740', stroke='#3a3448', sw=22, cap='round'),
        path('M250 690 Q262 680 296 694', stroke='#e9e7ef', sw=8, cap='round'),
        rect(835, 90, 120, 26, '#e9e8ee', 6),
        circle(885, 680, 26, stroke='#8f8c9d', sw=9),
    ]
    body = [zoom(440, 0, 5, s)]
    body += screw(619.5, 106, 9.5, 1, 15) + screw(623, 35.5, 5.6, 1, 50)
    return body


def right_column(rng):
    """Mechanism seen through the chassis beside the cassette well."""
    dim = [path('M462 205 H628 V772 L462 756 Z', '#231c33', fop=0.3)]
    dim += [rect(466, 214, 22, 520, '#0f0a1e', 4, op=0.25),
            # linkages and wires
            path('M546 190 C590 195 606 225 602 246 M540 286 Q600 300 612 290', stroke='#120c1f', sw=16),
            path('M541 279 Q555 292 590 288', stroke='#a88f4a', sw=3.4, sop=0.8, cap='round'),
            path('M530 282 Q540 296 556 296', stroke='#e6e2f2', sw=2.4, sop=0.7, cap='round'),
            path('M592 318 L606 352 L602 420 L580 452 L566 520 L574 540', stroke='#150f24', sw=17),
            path('M596 322 L608 356 L604 418 M582 456 L570 516', stroke='#a8a3ba', sw=2.4, sop=0.65),
            path('M586 476 V560 H560 V470 Z', '#1a1428', fop=0.8),
            path('M570 482 V540', stroke='#8f8aa3', sw=7, sop=0.5, cap='round'),
            path('M574 548 L612 550 V586 L592 588 Z', '#7d788c', fop=0.75),
            path('M575 548 L588 588 L600 592', stroke='#0e0919', sw=5),
            path('M598 300 Q624 330 612 370', stroke='#55506a', sw=8),
            path('M560 380 Q540 420 575 450 Q610 460 605 500', stroke='#0f0a1d', sw=5),
            path('M590 620 V700 L612 706 V770', stroke='#130d22', sw=20),
            path('M596 640 V696 L616 704 V762', stroke='#77728a', sw=1.8, sop=0.6),
            rect(614, 760, 16, 18, 'none', 2, stroke='#8f8aa3', sw=1.6, sop=0.6),
            rect(520, 655, 56, 100, '#181226', 10, op=0.75)]
    dim += roller(553, 351) + roller(553, 601) + roller(566, 703, 31)
    dim += hole(601, 243, 5, '#d7d2e6', 0.7, '#0c0716')[1:]
    dim += [path('M534 682 Q546 670 566 672', stroke='#b39a52', sw=3, sop=0.7),
            # ribs of the raised side wall
            rect(614, 165, 18, 610, '#8a8698', op=0.18),
            line(613, 160, 613, 775, '#d8d5e4', 1.4, 0.45),
            line(629, 160, 629, 775, '#0d0819', 3, 0.8)]
    dim += specks(rng, (614, 630), (165, 500), (('#f1eff8', 90, 2.2, 0.55), ('#f1eff8', 110, 2.0, 0.28),
                                               ('#f1eff8', 110, 1.6, 0.12)))
    return dim


def plate_base(rng):
    """The raised, knurled deck plate holding both spindles."""
    s = [path(PLATE, stroke='#0f0a1c', sw=11),
         path(PLATE, url('plate'))]
    light = ((125, 0.7), (300, 0.62), (440, 0.74), (560, 0.56), (680, 0.46), (800, 0.36))
    inner = rows('plate_row', 127, 800, PITCH, 3.4, '#0a0517', ((127, 0.22), (300, 0.55), (800, 0.55)), dx=1.8, dy=2.4)
    inner += rows('plate_row', 127, 800, PITCH, 2.8, '#d8d3e6', light, rng=rng)
    inner += rows('plate_row', 127, 800, PITCH, 1.3, '#ffffff', ((127, 0.5), (440, 0.55), (620, 0.2), (800, 0.1)),
                  dx=0.4, dy=-0.4)
    inner += [glow(190, 360, 150, 150, 'white', 0.16), glow(330, 690, 260, 180, 'black', 0.38),
              glow(330, 460, 150, 60, 'white', 0.14)]
    s.append(group(inner, clip='wm504_plate'))
    # raised edge: dark step, then the lit lip
    s += [path('M120 736 V302 C122 262 140 226 166 196', stroke='#b9b5c9', sw=1.6, sop=0.6),
          path('M129 730 V310 C131 272 146 238 172 208 C202 162 244 134 290 132 C330 132 366 148 396 178 '
               'L424 206 L448 214 V752', stroke='#130e22', sw=5, sop=0.85),
          path('M450 216 V752', stroke='#c9c5d8', sw=1.3, sop=0.35),
          path('M456 206 V760', stroke='#0b0616', sw=5),
          path('M461 212 V760', stroke='#c7c3d6', sw=1.4, sop=0.35),
          path('M116 520 Q108 530 112 590 Q114 602 122 606', stroke='#efecf8', sw=2.2, sop=0.8, cap='round'),
          path('M124 745 Q122 710 128 697 L140 692', stroke='#d9d5e8', sw=2, sop=0.75, cap='round')]
    # bright lip along the foot of the deck and on under the lid letters
    foot = 'M122 752 Q126 764 140 768 L262 794 Q292 801 322 795 L431 767 Q437 764 444 769 L492 782 L560 789'
    s += [path('M122 741 Q128 753 142 757 L264 782 Q292 788 320 782 L430 754 L444 756 L494 770 L600 780',
               stroke='#0a0515', sw=11, sop=0.85),
          path(foot, stroke='#a29db6', sw=8, sop=0.55, cap='round'),
          path(foot, stroke='#fbfaff', sw=4.2, cap='round'),
          circle(431, 762, 3, '#f6f4fc', op=0.8)]
    return s


def wheel(rng):
    cx, cy = WHEEL
    s = [circle(cx, cy - 1, 165, '#191328'),
         circle(cx, cy - 1, 159, '#0d081a'),
         path(arc(cx, cy - 1, 163, 180, 320), stroke='#57516c', sw=3, sop=0.75),
         path(arc(cx, cy, 162.5, 18, 162), stroke='#ded9ee', sw=2, sop=0.8, cap='round'),
         circle(cx, cy, 154, stroke='#2b253b', sw=9)]
    # gear teeth, catching light from above
    n = 112
    for i in range(n):
        deg = i * 360 / n
        lit = ramp(((0, 0.35), (60, 0.15), (120, 0.12), (180, 0.55), (235, 0.95), (270, 1), (320, 0.7),
                    (360, 0.35)), deg)
        a, b, c = math.radians(deg - 0.9), math.radians(deg + 0.9), math.radians(deg)
        s.append(path(f'M{cx + 150 * math.cos(a):.1f} {cy + 150 * math.sin(a):.1f} '
                      f'L{cx + 154.5 * math.cos(c):.1f} {cy + 154.5 * math.sin(c):.1f} '
                      f'L{cx + 150 * math.cos(b):.1f} {cy + 150 * math.sin(b):.1f} Z', '#f6f4fd',
                      op=round(lit * rng.uniform(0.7, 1) * (0.4 if 212 < deg < 332 else 1), 2)))
        if 212 < deg < 332 and i % 2 == 0:
            s.append(circle(round(cx + 152.5 * math.cos(c), 1), round(cy + 152.5 * math.sin(c), 1), 2.3,
                            '#fbfaff', op=round(rng.uniform(0.75, 1), 2)))
    s += [circle(cx, cy, 148, '#140f23'),
          circle(cx, cy + 0.5, 143.5, url('wheel'))]
    inner = []
    p = 6.25
    op = ((148, 0.68), (230, 0.82), (330, 0.92), (437, 0.94))
    for off in (0, p / 2):
        inner += rows('wheel_row', 147 + off, 437, p, 3.1, '#150e28', op, dx=off)
    inner += [glow(245, 210, 120, 95, 'white', 0.4), glow(330, 300, 100, 120, 'white', 0.22),
              glow(230, 400, 130, 80, 'black', 0.25)]
    s.append(group(inner, clip='wm504_face'))
    s += [circle(cx, cy + 0.5, 143.5, stroke='#f6f5fb', sw=1.6, sop=0.65),
          path(arc(cx, cy + 0.5, 142, 40, 140), stroke='#2a2439', sw=3, sop=0.6)]
    # engraved wordmarks, one per quadrant
    for k in range(4):
        spin = f'rotate({90 * k} {cx} {cy})'
        mark = f'translate({cx + 45} {cy - 48}) rotate(-45) scale(0.36)'
        s.append(group([wordmark(f'translate(2.4 2.6) {mark}', '#241d38', 0.72),
                        wordmark(mark, '#f1eff7', 0.84)], spin))
    s += [circle(408, 292, 3.4, '#5d576d'), path(arc(408, 292, 3.4, 20, 160), stroke='#fff', sw=1.2)]
    return s


def collar():
    """Black boss under the upper spindle, seen slightly from above."""
    return [circle(289.5, 296, 48, '#2a243a', op=0.55),
            circle(289, 294, 45.5, url('boss')),
            path(arc(289, 294, 43, 15, 150), stroke='#6b6484', sw=1.8, sop=0.6, cap='round'),
            path(arc(289, 294, 40, 200, 345), stroke='#8c85a2', sw=2.4, sop=0.55, cap='round'),
            circle(287, 281, 34, '#0d081a'),
            crescent(288, 284, 31.5, 212, 305, 4.2, '#d8d3ea', 0.75),
            crescent(289, 294, 41, 200, 262, 2.6, '#c7c1da', 0.6),
            path(arc(287, 281, 34.5, 190, 330), stroke='#b5afc8', sw=1.4, sop=0.6, cap='round')]


def well(rng):
    """Recess round the lower spindle."""
    cx, cy = 288.5, 672
    s = [circle(cx, cy, 66, '#0f0a1c', op=0.75),
         circle(cx, cy, 62, '#070312'),
         circle(cx, cy, 57, url('well'))]
    for i in range(52):
        deg = i * 360 / 52
        lit = ramp(((0, 0.12), (90, 0.03), (160, 0.22), (215, 0.6), (260, 0.25), (330, 0.3), (360, 0.12)), deg)
        s.append(path(arc(cx, cy, 54, deg, deg + 3.2), stroke='#8f806c', sw=4, sop=round(lit * 0.85, 2)))
    s += [circle(cx, cy, 47, '#05020f'),
          # glints of the moulded nose the spindle sits in
          path('M267 641 L281 631 Q300 633 314 648 Q296 640 280 641 L273 647 Z', '#aba5bd', op=0.75),
          path('M268 650 Q276 639 287 638 L274 658 Z', '#554e6a', op=0.8),
          path(arc(cx, cy, 61.5, 12, 130), stroke='#b9b4ca', sw=2.2, sop=0.85, cap='round'),
          path(arc(cx, cy, 61.5, 135, 200), stroke='#6f6885', sw=1.8, sop=0.6, cap='round'),
          circle(342.5, 700, 1.9, '#ffffff'),
          path('M330 713 L340 708', stroke='#fff', sw=1.8, sop=0.85, cap='round')]
    return s


def jack():
    cx, cy = 431, 482.5
    return [rect(399.5, 470, 14, 25, '#0e0919', 2), line(400, 496.5, 413, 495, '#e8e5f2', 1.6, 0.8),
            circle(cx, cy, 19, '#150f22'),
            path(arc(cx, cy, 18.4, 60, 220), stroke='#eceaf4', sw=1.8, sop=0.85, cap='round'),
            circle(cx, cy, 14, stroke=url('brass'), sw=4.4),
            circle(cx, cy, 11.4, '#0b0618'),
            circle(cx + 0.5, cy + 0.5, 4.6, '#4b4358'),
            path(arc(cx, cy, 4, 190, 320), stroke='#b9b2c8', sw=1.4, sop=0.8)]


def deck_screws():
    s = []
    for x, y, r, lit in ((417.5, 427.5, 14, 1), (206, 487.5, 14, 0.9), (418.5, 538, 14, 1),
                         (161, 568, 14.5, 0.7), (157, 739.5, 13.5, 0.4), (288, 761, 13.5, 0.75)):
        s += screw(x, y, r, lit, 25 + (x % 40))
    return s


def small_parts():
    s = []
    # standoff below the deck
    s += [circle(108, 775, 15.5, '#100b1e'), circle(108, 775, 13, stroke='#6c6583', sw=2.4),
          path(arc(108, 775, 14.5, 30, 180), stroke='#d5d0e4', sw=1.6, sop=0.85, cap='round'),
          circle(108, 775, 7, '#06020f', stroke='#4d465f', sw=1.4)]
    s += hole(79.5, 356.5, 4.2, '#d9d6e6', 0.6, '#140f22')
    s += [circle(104.5, 238.5, 8, '#1a1528'), circle(106, 240, 5.4, '#e4e2ea'),
          circle(118, 181, 13, '#b9b6c5'), circle(116, 181, 8.5, '#231d33'),
          path(arc(118, 181, 12, -60, 100), stroke='#fbfaff', sw=2.4, sop=0.9, cap='round'),
          path('M114 185 L122 177', stroke='#d6d3e2', sw=2.6, sop=0.7),
          path('M119 402 L116 406', stroke='#f7f6fb', sw=6, cap='round'),
          circle(59.5, 755, 2.6, '#f1eff8', op=0.9), circle(67, 775, 7, '#1b1529', op=0.7)]
    return s


def sony_plate():
    """Smoked lid hinge cover behind the SONY print, with the screw seen through the O."""
    d = ('M40 52 Q70 55 88 66 C104 88 112 105 115 135 C117 160 108 185 101 206 C94 250 84 295 76 318 '
         'L64 324 H48 C42 280 36 230 34 200 L46 190 Q50 160 34 152 V80 Z')
    s = [path(d, url('smoke')),
         path('M88 66 C104 88 112 105 115 135 C117 160 108 185 101 206 C94 250 84 295 76 318',
              stroke='#f4f2fa', sw=1.5, sop=0.6),
         path('M34 152 Q50 160 46 190 L34 200', stroke='#c9c5d8', sw=1.4, sop=0.6),
         path('M34 204 Q70 196 100 202', stroke='#f3f1fa', sw=9, sop=0.3),
         path('M48 317 H76', stroke='#120d1f', sw=8), line(48, 329.5, 78, 329.5, '#f6f4fc', 2.4, 0.95),
         circle(76, 321, 6.4, '#1b1529')]
    for x in range(40, 98, 4):
        s.append(line(x, 90 + (x % 9) * 3, x + 2, 300 - (x % 7) * 8, '#ffffff', 0.7, 0.05))
    # the screw
    s += [circle(67, 175, 15.5, '#231d34'), circle(67.5, 176, 11.5, url('head')),
          path(arc(67, 175, 13.5, 15, 150), stroke='#f7f6fc', sw=2, sop=0.9, cap='round'),
          path('M60.5 176.5 H73.5 M67 170 V183', stroke='#0c0817', sw=3.6),
          path('M50 192 Q62 200 78 196', stroke='#ffffff', sw=1.8, sop=0.65)]
    return s


def label():
    ink, gold = '#0a0614', url('gold')
    s = [rect(97, 803, 389, 119, '#0a0519', 12),
         rect(109, 815.5, 365, 97.5, gold, 7),
         rect(109, 815.5, 365, 97.5, url('gold_shade'), 7)]
    # double-D mark
    for x in (115.5, 135):
        s.append(rect(x, 824, 17.5, 24.5, ink, 1.5))
    s += [path('M119.5 828.5 H123 C131 829 131 843.5 123 844 H119.5 Z', gold),
          path('M148.5 828.5 H145 C137 829 137 843.5 145 844 H148.5 Z', gold),
          rect(157.5, 825, 89, 22.5, 'none', 1.5, stroke=ink, sw=2.8),
          fitted_text('DOLBY NR', 'Arial Black.ttf', (162, 842.2), (242.5, 842.2), 11.6, ink, halo=False),
          fitted_text('AUTO REVERSE', 'Arial Bold.ttf', (268.5, 844.6), (468, 844.6), 17, ink, halo=False),
          line(116, 853.5, 468, 853.5, ink, 3.4, 1, 'round'),
          rect(115.5, 863.5, 94, 41.5, ink, 7),
          fitted_text('DBB', 'Arial.ttf', (127, 897.5), (199.5, 897.5), 27, '#d5d2df', halo=False)]
    for text, y, x1 in (('DYNAMIC BASS BOOST SWITCH FOR THE', 873.8, 467),
                        ('UNBELIEVABLY \u2018LIVE\u2019 REPRODUCTION OF', 888.6, 467),
                        ('MUSIC WITH HEADPHONES', 904, 387)):
        s.append(fitted_text(text, 'Arial Narrow Bold.ttf', (229, y), (x1, y), 10.2, ink, halo=False))
    s.append(fitted_text('559-01', 'Arial Narrow Bold.ttf', (431, 904), (467, 904), 10.2, ink, halo=False))
    return s


def foot(rng):
    """Bottom edge: dark channel, hinge rails and the thick clear wall."""
    s = [path('M30 931 H640 V958 H30 Z', '#130d21'),
         line(30, 932, 250, 933, '#3f3853', 3, 0.8)]
    for x0, x1, y in ((44, 450, 925.5), (390, 452, 931), (416, 452, 937), (100, 210, 957)):
        x = x0
        while x < x1:
            s.append(rect(round(x, 1), y, 2.6, 2.4, '#d9d5e8', op=round(rng.uniform(0.25, 0.8), 2)))
            x += PITCH
    s += [path('M112 940.5 H338', stroke=url('rail'), sw=3.6), path('M112 936 H312', stroke='#8b869c', sw=2,
                                                                  sop=0.75),
          path('M156 939 h24 v14 h-24 Z', '#17111f'), rect(157, 940, 22, 5, '#5b556d', 1),
          rect(112, 944, 43, 8, '#6a657b', 2), rect(181, 944, 150, 8, '#57516a', 2, op=0.75),
          rect(349, 942.5, 46, 6, url('chrome'), 2), rect(346, 953, 54, 6, '#a7a3b7', 2, op=0.6),
          sliver(30, 969, 300, 972, 3.4, '#ffffff', 0.8), sliver(250, 950, 520, 951, 2.6, '#8e89a2', 0.7),
          line(532, 934, 620, 934, '#a39eb4', 2, 0.65), rect(532, 938, 88, 16, '#08040f', 3),
          line(520, 954.5, 622, 954.5, '#6c667f', 2.4, 0.7),
          rect(494, 941, 30, 3, '#c9c5d8', 1, op=0.5), rect(492, 950, 34, 10, '#2c2640', 3),
          line(621, 933, 621, 962, '#e9e7f2', 1.6, 0.7), line(628.5, 933, 628, 962, '#ffffff', 2.6, 0.9),
          path('M527 956 q6 -4 5 6 q-1 5 -5 2 Z', '#f4f3f9'),
          circle(516, 955, 3.4, stroke='#e3e0ee', sw=1.4),
          # the clear wall below
          path('M20 958 Q24 966 48 966 H640 Q660 964 668 948', stroke='#6a6680', sw=3.4, sop=0.85),
          path('M24 962 H640', stroke='#f8f7fc', sw=2.4, sop=0.75),
          path('M14 950 Q18 972 48 973 H642 Q668 970 674 946', stroke='#ffffff', sw=4.4, sop=0.9),
          path('M46 960.5 H250 M256 958 H520', stroke='#3c3752', sw=1.6, sop=0.6),
          rect(240, 955, 7, 13, '#d9d6e4', 2, op=0.75),
          rect(345, 964, 200, 4, '#3d3654', 2, op=0.55)]
    return s


def walls(rng):
    """Both side walls: dark frame inside, layered clear plastic outside."""
    s = [  # left: dark inner bar and clear rim
        path('M17 48 L34 40 L46 320 L46 930 L26 956 L17 940 Z', '#241e34', fop=0.96),
        path('M36 70 L45 300 V925', stroke='#0a0515', sw=4, sop=0.9),
        path('M27 120 V700', stroke='#0d0819', sw=5, sop=0.85),
        path('M21 70 V925', stroke='#8f8aa2', sw=2.4, sop=0.5),
        rect(5, 40, 13, 900, url('rim_left')),
        path('M7.5 44 V936', stroke='#5c5874', sw=1.8, sop=0.8),
        path('M11.5 44 V936', stroke='#ffffff', sw=3, sop=0.8),
        path('M17.5 60 V930', stroke='#6b6682', sw=1.4, sop=0.8),
        # right
        path('M632 44 L664 48 L668 225 L664 940 L636 950 L632 940 Z', '#1d172c'),
        rect(633, 160, 12, 770, '#302a46', op=0.85),
        path('M646 165 V925', stroke='#3f3957', sw=3, sop=0.75),
        path('M656 230 V830', stroke='#0b0715', sw=7),
        path('M663.5 235 V870', stroke='#f7f6fc', sw=3.4, sop=0.9),
        path('M667 232 V940', stroke='#5d5975', sw=2.4),
        path('M671.5 232 V944', stroke='#ffffff', sw=4, sop=0.92),
        path('M676 232 V950', stroke='#6e6a84', sw=2.6, sop=0.85),
        path('M680 236 V940', stroke='#d9d8e2', sw=3.4),
        path('M656 52 Q662 62 662 90 L668 222', stroke='#c6c3d4', sw=2, sop=0.7)]
    # screw bosses and clips inside the walls
    s += [circle(658, 45, 7, '#0a0613', stroke='#8f8aa3', sw=1.6), circle(658, 83, 7, '#0a0613',
                                                                          stroke='#8f8aa3', sw=1.6),
          path('M640 862 L660 858 L662 848', stroke='#b9b4ca', sw=3, sop=0.75),
          circle(656, 879, 5, stroke='#d2cee0', sw=1.6, sop=0.7), circle(657, 919, 5, stroke='#d2cee0',
                                                                         sw=1.6, sop=0.7),
          rect(638, 895, 26, 10, '#0a0613', 2), rect(636, 925, 20, 12, '#3a3452', 2, op=0.75),
          rect(668, 862, 6, 44, '#1b1529', 2, op=0.75)]
    for x, y, w, h in ((18, 252, 7, 9), (19, 300, 8, 4), (19, 350, 8, 6), (14, 330, 3, 4), (22, 885, 14, 4),
                       (24, 912, 9, 5), (17, 470, 3, 20), (13, 812, 4, 6)):
        s.append(rect(x, y, w, h, '#f2f0f9', 1.5, op=0.75))
    s.append(rect(20, 860, 14, 20, '#5a536e', 2, op=0.6))
    for xa, xb in ((19, 40), (634, 660)):
        for _ in range(36):
            x, y = rng.uniform(xa, xb), rng.uniform(70, 920)
            s.append(sliver(x, y, x + rng.uniform(-0.6, 0.6), y + rng.uniform(5, 40), rng.uniform(0.6, 1.5),
                            '#e7e4f6', rng.uniform(0.06, 0.32)))
    return s


def rim():
    """Glossy edge of the clear case."""
    return [path(OUTLINE, stroke='#8c8a9e', sw=3.4),
            path('M46 7 H628 Q662 9 666 44', stroke='#ffffff', sw=4, sop=0.9),
            path('M46 12 H626 Q656 14 661 44 L665 215', stroke='#5d5972', sw=2.6, sop=0.85),
            path('M40 17 H620', stroke='#f7f6fc', sw=2.6, sop=0.8),
            path('M9 46 Q10 9 46 7', stroke='#ffffff', sw=3.4),
            path('M15 48 Q16 16 48 14', stroke='#6b6782', sw=2.2, sop=0.85),
            path('M9 934 Q12 972 48 973', stroke='#55506c', sw=2.4, sop=0.7),
            path('M672 46 L676 214', stroke='#f6f5fb', sw=1.6, sop=0.8),
            path('M262 3 V18 M216 3 V16', stroke='#ffffff', sw=2.4, sop=0.8)]


def surface(rng):
    s = []
    for x, y, dx, dy, op in ((96, 96, 34, -8, 0.16), (330, 150, 20, 26, 0.1), (498, 236, 6, 60, 0.12),
                             (80, 620, 9, 44, 0.14), (420, 606, 30, -6, 0.08), (590, 860, 24, 30, 0.12)):
        s.append(path(f'M{x} {y} q{dx / 2} {dy / 2 + 3} {dx} {dy}', stroke='#eeebf8', sw=0.7, sop=op, cap='round'))
    for _ in range(190):
        x, y = rng.uniform(20, 660), rng.uniform(20, 955)
        s.append(circle(round(x, 1), round(y, 1), round(rng.uniform(0.3, 0.9), 1),
                        '#f3f1fb' if rng.random() < 0.65 else '#05020c', op=round(rng.uniform(0.15, 0.55), 2)))
    s += grain(rng, (('#f1eefc', 1150, 30, 1.2, 0.14), ('#04010c', 1150, 30, 1.3, 0.18)),
               x=(20, 664), bottom=950)
    return s


def body():
    rng = random.Random(504)
    defs = (
        clip('body', OUTLINE) + clip('chassis', CHASSIS) + clip('plate', PLATE)
        + clip('face', arc(WHEEL[0], WHEEL[1], 143.5, 0, 180) + arc(WHEEL[0], WHEEL[1], 143.5, 180, 360)
               .replace('M', 'L') + ' Z')
        + row_def('row', 40, 632, PITCH, 2.5) + row_def('plate_row', 119, 458, PITCH, 3.1)
        + row_def('wheel_row', 141, 434, 6.25, 3.1)
        + grad('shell', [(0, '#c9c7d4', 1), (0.5, '#b4b1c2', 1), (0.93, '#a7a4b8', 1), (1, '#d4d3de', 1)])
        + grad('chassis', [(0, '#4b465a', 1), (0.045, '#c4c1cd', 1), (0.12, '#dddbe3', 1), (0.2, '#cbc9d3', 1),
                           (0.3, '#a29fad', 1), (0.41, '#807d8d', 1), (0.5, '#6a6778', 1), (0.57, '#484253', 1),
                           (0.66, '#332b40', 1), (0.75, '#251d33', 1), (0.86, '#1c132c', 1), (1, '#181028', 1)])
        + grad('topfade', [(0, '#1d182b', 0.96), (0.45, '#2a2539', 0.75), (1, '#3a3549', 0)])
        + grad('plate', [(0, '#e0dee6', 1), (0.12, '#c6c3cf', 1), (0.27, '#8a8797', 1), (0.48, '#625e70', 1),
                         (0.66, '#433d52', 1),
                         (0.82, '#2c253b', 1), (1, '#1d162d', 1)])
        + grad('wheel', [(0, '#e9e8ef', 1), (0.4, '#d5d3dd', 1), (0.75, '#b9b6c5', 1), (1, '#a5a2b4', 1)],
               0.35, 0, 0.6, 1)
        + radial('white', [(0, '#ffffff', 1), (0.55, '#ffffff', 0.55), (1, '#ffffff', 0)])
        + radial('black', [(0, '#0a0419', 1), (0.55, '#0a0419', 0.6), (1, '#0a0419', 0)])
        + radial('boss', [(0, '#05020e', 1), (0.72, '#0c0718', 1), (0.9, '#262038', 1), (1, '#0d0819', 1)],
                 '0.48', '0.46')
        + radial('well', [(0, '#05020f', 1), (0.8, '#0a0517', 1), (1, '#1d1729', 1)])
        + grad('recess', [(0, '#1d182b', 1), (0.55, '#3b354a', 1), (1, '#8d889e', 1)], 0, 0, 0.6, 1)
        + radial('head', [(0, '#c9c6d5', 1), (0.6, '#8b879a', 1), (1, '#423c54', 1)], '0.4', '0.3', '0.75')
        + grad('roller', [(0, '#c9c6d3', 1), (0.4, '#77728a', 1), (0.75, '#2d2740', 1), (1, '#77728a', 1)],
               0, 0, 1, 1)
        + radial('pin', [(0, '#f2efe2', 1), (0.6, '#a7a2a8', 1), (1, '#4a4458', 1)], '0.4', '0.35', '0.7')
        + grad('sticker', [(0, '#ffffff', 0), (1, '#c9c7d6', 0.35)], 0, 0, 1, 1)
        + grad('steel', [(0, '#cfcdd8', 1), (0.35, '#a19dae', 1), (0.65, '#807c90', 1), (1, '#b9b6c4', 1)],
               0, 0, 0.5, 1)
        + grad('flange', [(0, '#d6d4de', 1), (0.5, '#b1aebe', 1), (1, '#8d89a0', 1)])
        + grad('chrome', [(0, '#f7f6fb', 1), (0.5, '#c2bfcd', 1), (1, '#76718a', 1)])
        + grad('smoke', [(0, '#231e36', 0.66), (0.2, '#4d4960', 0.78), (0.55, '#8b889a', 0.64),
                         (0.75, '#645f76', 0.76), (1, '#3e3953', 0.84)])
        + grad('brass', [(0, '#c9c08a', 1), (0.5, '#6f6440', 1), (1, '#d5cc92', 1)], 0, 0, 1, 1)
        + grad('gold', [(0, '#8d8445', 1), (0.55, '#807536', 1), (1, '#73682f', 1)])
        + grad('gold_shade', [(0, '#ffffff', 0.05), (0.4, '#000000', 0), (1, '#0d0520', 0.24)], 0, 0, 1, 0)
        # a flat stroke has no box for a gradient to span, so this one is a hair tall
        + f'<linearGradient id="wm504_rail" gradientUnits="userSpaceOnUse" x1="112" y1="0" x2="338" y2="0">'
          '<stop offset="0" stop-color="#8c879e"/><stop offset="0.3" stop-color="#f7f6fc"/>'
          '<stop offset="0.7" stop-color="#c9c6d6"/><stop offset="1" stop-color="#ffffff"/></linearGradient>'
        + grad('rim_left', [(0, '#c9c7d5', 1), (0.5, '#e6e5ee', 1), (1, '#8d8aa0', 1)], 0, 0, 1, 0)
    )
    s = case_back()
    s += chassis(rng)
    s += top_rail(rng)
    s += right_column(rng)
    s += plate_base(rng)
    s += wheel(rng) + collar() + well(rng)
    s += jack() + deck_screws() + small_parts()
    s += top_details() + bracket()
    s += walls(rng)
    s += sony_plate()
    s += label() + foot(rng)
    s += rim()
    s += surface(rng)
    doc = svg(defs, [group(s, clip='wm504_body')], f'0 0 {W} {H}')
    # font outlines come with 16 decimals
    return re.sub(r'\d+\.\d{5,}', lambda m: f'{float(m[0]):.2f}', doc)


# ---------------------------------------------------------------- spindle
def spindle():
    """Rotating drive spindle; every shade is radial so no highlight turns with it."""
    defs = (radial('sp_disc', [(0, '#241d35', 1), (0.7, '#140e22', 1), (1, '#262038', 1)])
            + radial('sp_pin', [(0, '#d9d5e4', 1), (0.45, '#8d889c', 1), (0.8, '#a8a3b6', 1), (1, '#4a445a', 1)]))
    spline = ('M84 46 L89 6 Q90 0.2 100 0 Q110 0.2 111 6 L116 46 Z')
    s = [circle(100, 100, 66, url('sp_disc')),
         circle(100, 100, 65, stroke='#514966', sw=2.4, sop=0.85)]
    for a in (0, 120, 240):
        s.append(group([path(spline, '#2b243d', stroke='#756c8c', sw=3.2),
                        path('M100 8 V40', stroke='#514966', sw=5, cap='round')], f'rotate({a} 100 100)'))
    s += [circle(100, 100, 40, '#0b0716', stroke='#3f3853', sw=3),
          circle(100, 100, 23, url('sp_pin')),
          circle(100, 100, 12, '#3a344a'),
          circle(100, 100, 6.5, '#b9b4c8')]
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- lid
def walkman():
    """The big print, each letter traced on the zoomed view named beside it."""
    def dot(cx, cy, r):
        return f'M{cx - r} {cy} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0 Z'

    n = ('M628 41 H532 C502 41 484 66 484 97 C484 128 506 153 536 153 H631 V123.5 H544 C527 123.5 514 112 514 97 '
         'C514 82 527 70 544 70 H631 V41 Z')
    a_top = ('M628 169 H546 C511 169 483 194 483 226 C483 258 511 283 546 283 H628 V253 H543 '
             'C526 253 513 241 513 226 C513 209 528 195 546 195 H628 Z ' + dot(576, 226, 24.5))
    m = ('M628 296 H527 C502 296 482 315 482 336 C482 350 488 359 497 365.5 C488 372 482 383 482 394 '
         'C482 416 502 434.5 527 434.5 H628 V406.5 H529 C519 406.5 512 400 512 393 C512 385 519 379.5 529 379.5 '
         'H628 V352 H529 C519 352 512 346 512 338.5 C512 331 519 325 529 325 H628 Z')
    k = ('M485 448 H525 C545 448 552 460 556 471 C561 458 571 448 591 448 H629 V477 H595 C579 477 570 489 570 503 '
         'V517 H629 V547 H485 V517 H543 V503 C543 489 533 477 516 477 H485 Z')
    l = 'M602 556 H630 V612 C630 628 620 639 603 639 H486 V608 H602 Z'
    a_low = ('M630 653 H546 C511 653 483 679 483 712 C483 745 511 770 546 770 H630 V741 H543 '
             'C526 741 514 729 514 713 C514 696 528 682 546 682 H630 Z ' + dot(577, 712.5, 25.5))
    w = ('M486 783 H584 C612 783 633 801 633 825 C633 837 628 847 619 853 C627 862 632 871 632 883 '
         'C632 908 613 925 587 925 H486 V895.5 H588 C596 895.5 602 889 602 882 C602 875 596 869 588 869 H486 V840 '
         'H588 C596 840 602 834 602 826.5 C602 819 596 813 588 813 H486 Z')
    return ' '.join((n, a_top, m, k, l, a_low, w))


def lid():
    letters = walkman()
    defs = (grad('lid_frost', [(0, '#dddde7', 0.72), (0.25, '#cecfde', 0.68), (0.55, '#adb2ca', 0.64),
                               (1, '#a2a9c2', 0.66)])
            + f'<clipPath id="wm504_lid_letters"><path d="{letters}"/></clipPath>')
    s = [path(letters, url('lid_frost'), extra='fill-rule="evenodd"'),
         path(letters, stroke='#f3f3fa', sw=0.9, sop=0.22),
         # the lid's side wall shows through the frost as a paler strip
         group([rect(611, 30, 23, 745, '#ffffff', op=0.13), line(611.5, 30, 611.5, 775, '#ffffff', 1.4, 0.22)],
               clip='wm504_lid_letters')]
    # SONY reads bottom to top; its reflection sits a little behind
    mark = 'translate(83 247.5) rotate(-90)'
    s += [wordmark(f'translate(14 24) {mark}', '#e6e5f0', 0.13),
          wordmark(mark, '#eeedf5', 0.72, '#ffffff')]
    return svg(defs, s, f'0 0 {W} {H}')


# ---------------------------------------------------------------- output
def inner(doc):
    return doc[doc.index('>') + 1:doc.rindex('</svg>')]


def main():
    layers = {'body': body(), 'spindle': spindle(), 'lid': lid()}
    out = os.path.join(ROOT, 'assets', 'cassette', 'players', 'wm504')
    tmp = os.path.join(ROOT, '.tmp', 'players', 'wm504')
    os.makedirs(out, exist_ok=True)
    os.makedirs(tmp, exist_ok=True)
    for name, doc in layers.items():
        with open(os.path.join(out, f'{name}.svg'), 'w') as f:
            f.write(doc + '\n')
    stack = [inner(layers['body'])]
    stack += [group([inner(layers['spindle'])],
                    f'translate({x - SPINDLE_R} {y - SPINDLE_R}) scale({SPINDLE_R / 100})') for x, y in SPINDLES]
    stack.append(inner(layers['lid']))
    with open(os.path.join(tmp, 'preview.svg'), 'w') as f:
        f.write(svg('', stack, f'0 0 {W} {H}'))
    print({name: len(doc) for name, doc in layers.items()})


if __name__ == '__main__':
    main()
