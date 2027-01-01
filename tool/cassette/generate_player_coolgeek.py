# /// script
# dependencies = ["fonttools"]
# ///
"""The smoked-clear COOLGEEK player drawn behind the cassette.

The art is 1251x791 cassette units. Writes the body, the rotating drive spindle
and .tmp/players/coolgeek/preview.svg. To check against the photo:
    uv run tool/cassette/compare_skin.py --svg .tmp/players/coolgeek/preview.svg \
        --ref .tmp/refs/players/coolgeek.png --out .tmp/players/coolgeek/compare
"""
import math
import os
import random
import re

from art import ROOT, arc, circle, fitted_text, grain, group, line, path, rect, sliver, svg
from svg_util import lin, rad

W, H = 1251, 791
CORNER = 18
SPINDLES = ((352, 475), (742, 475))
SPINDLE_R = 31
SEAM = 1018  # clear lid to the left, electronics panel to the right


# ---------------------------------------------------------------- helpers
def poly(points):
    return 'M' + ' L'.join(f'{x} {y}' for x, y in (p.split(',') for p in points.split())) + ' Z'


def soft(d, color, op, spread=10):
    """A shape seen through hazy plastic: its edge fades out in three steps."""
    s = [path(d, stroke=color, sw=round(spread * k, 1), sop=round(op * 0.2, 3)) for k in (1, 0.62, 0.3)]
    return s + [path(d, color, fop=op)]


def ring(cx, cy, r, color, sw, op=1.0):
    return circle(cx, cy, r, stroke=color, sw=sw, sop=op)


def bevel(d, light='#cfcbd4', dark='#0e0d11', lo=0.35, do=0.6, sw=1.6, off=2.2):
    """A moulded edge in clear plastic: a lit line with its shadow beside it."""
    return [path(d, stroke=dark, sw=sw * 1.5, sop=do, extra=f'transform="translate({off} {off})"'),
            path(d, stroke=light, sw=sw, sop=lo, cap='round')]


def gear(cx, cy, tip, root, teeth, phase=0.0):
    pts = []
    for i in range(teeth):
        for k, r in ((0.0, root), (0.22, tip), (0.5, tip), (0.72, root)):
            a = math.radians(phase + (i + k) * 360 / teeth)
            pts.append(f'{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}')
    return 'M' + ' L'.join(pts) + ' Z'


def capsule(x1, y1, r1, x2, y2, r2):
    """The outline round two circles, clockwise."""
    a = math.atan2(y2 - y1, x2 - x1)
    t = math.acos((r1 - r2) / math.hypot(x2 - x1, y2 - y1))
    p = [(x + r * math.cos(a + s * t), y + r * math.sin(a + s * t))
         for x, y, r, s in ((x1, y1, r1, 1), (x1, y1, r1, -1), (x2, y2, r2, -1), (x2, y2, r2, 1))]
    p = [f'{x:.1f} {y:.1f}' for x, y in p]
    return (f'M{p[0]} A{r1} {r1} 0 {int(2 * math.pi - 2 * t > math.pi)} 1 {p[1]} L{p[2]} '
            f'A{r2} {r2} 0 {int(2 * t > math.pi)} 1 {p[3]} Z')


def screw(cx, cy, r, boss, slot, bright='#a49e92', dim=1.0):
    """A small nickel cross-head in a moulded boss."""
    s = [circle(cx, cy, boss, '#151417', op=0.38 * dim), ring(cx, cy, boss, '#bbb6c0', 1.4, 0.16),
         ring(cx, cy, boss * 0.72, '#0b0a0d', 3, 0.35),
         circle(cx, cy, r + 2.5, '#121114', op=dim), circle(cx, cy, r, 'url(#coolgeek_screw)', op=dim),
         path(arc(cx, cy, r - 1, 150, 285), stroke=bright, sw=2.2, sop=0.85 * dim, cap='round'),
         path(arc(cx, cy, r - 1.5, 5, 75), stroke=bright, sw=1.4, sop=0.45 * dim, cap='round')]
    for a in (slot, slot + 90):
        dx, dy = r * 0.62 * math.cos(math.radians(a)), r * 0.62 * math.sin(math.radians(a))
        s.append(path(f'M{cx - dx:.1f} {cy - dy:.1f} L{cx + dx:.1f} {cy + dy:.1f}',
                      stroke='#171512', sw=round(r * 0.2, 1), sop=0.85, cap='round'))
    s.append(circle(cx - r * 0.3, cy - r * 0.38, r * 0.17, '#e8e2d4', op=0.7 * dim))
    return s


def pin(cx, cy, r, hole=True):
    s = [circle(cx, cy, r + 2, '#17161a', op=0.8), circle(cx, cy, r, 'url(#coolgeek_pin)')]
    if hole:
        s.append(circle(cx + 0.5, cy + 0.5, r * 0.42, '#3b362f'))
    s.append(circle(cx - r * 0.34, cy - r * 0.36, r * 0.24, '#f2f0ea', op=0.8))
    return s


def label(text, x0, x1, y, cap, fill='#d7d9dc', op=0.95):
    return fitted_text(text, 'Arial Bold.ttf', (x0, y), (x1, y), cap, fill, halo=False, op=op)


# ---------------------------------------------------------------- definitions
def defs():
    return (
        f'<clipPath id="coolgeek_body"><rect x="0" y="0" width="{W}" height="{H}" rx="{CORNER}"/></clipPath>'
        + lin('coolgeek_lid', [(0, '#49474c', 1), (0.14, '#403e43', 1), (0.4, '#353338', 1),
                               (0.72, '#323136', 1), (0.86, '#2f2e32', 1), (1, '#323135', 1)])
        + lin('coolgeek_left', [(0, '#857b80', 0.4), (0.4, '#7d747a', 0.28), (0.72, '#756d73', 0.08),
                                (1, '#756d73', 0)])
        + lin('coolgeek_band', [(0, '#766f73', 1), (0.14, '#6b6669', 1), (0.26, '#5e5a60', 1),
                                (0.44, '#47454a', 1), (0.62, '#4a484c', 1), (0.8, '#545157', 1),
                                (0.9, '#433f46', 1), (1, '#312e35', 1)], 0, 0, 1, 0)
        + lin('coolgeek_bandv', [(0, '#131216', 0.55), (0.3, '#131216', 0.05), (1, '#d8d0d8', 0.08)])
        + lin('coolgeek_steel', [(0, '#9c9ca2', 1), (0.5, '#a8a7ad', 1), (1, '#b3b2b7', 1)])
        + lin('coolgeek_head', [(0, '#6d645d', 1), (0.35, '#877d74', 1), (1, '#958a7f', 1)])
        + lin('coolgeek_cream', [(0, '#9f9d91', 1), (0.3, '#b0ae9f', 1), (0.65, '#b5b3a4', 1),
                                 (1, '#a3a195', 1)], 0, 0, 1, 0.25)
        + rad('coolgeek_brass', [(0, '#86664b', 1), (0.45, '#997a60', 1), (0.72, '#a2846b', 1),
                                 (1, '#8d7461', 1)])
        + rad('coolgeek_idler', [(0, '#6d6561', 1), (0.65, '#665f5c', 0.95), (1, '#575155', 0.75)])
        + rad('coolgeek_screw', [(0, '#6d665c', 1), (1, '#36322d', 1)], '0.4', '0.35', '0.7')
        + rad('coolgeek_pin', [(0, '#c9c5bb', 1), (0.6, '#8f8a82', 1), (1, '#57534e', 1)], '0.4', '0.35', '0.7')
        + rad('coolgeek_well', [(0, '#1b1b1e', 1), (0.7, '#18181b', 1), (1, '#222124', 1)])
        + rad('coolgeek_haze', [(0, '#b9adb8', 0.22), (0.55, '#aaa0ac', 0.1), (1, '#a098a4', 0)])
        + rad('coolgeek_shade', [(0, '#0d0c10', 0.55), (1, '#0d0c10', 0)])
        + lin('coolgeek_wall', [(0, '#6a6468', 1), (0.25, '#4e4a4d', 1), (0.55, '#3a373c', 0), (1, '#3a373c', 0)],
              0, 0, 1, 0)
        + lin('coolgeek_panel', [(0, '#1d2123', 1), (0.6, '#1b1f22', 1), (1, '#212427', 1)])
        + lin('coolgeek_screen', [(0, '#101013', 1), (0.5, '#141317', 1), (1, '#18171b', 1)], 0, 0, 0.4, 1)
        + lin('coolgeek_blue', [(0, '#22315f', 1), (0.45, '#263874', 1), (1, '#1a2447', 1)])
        + lin('coolgeek_edge', [(0, '#8c8488', 1), (0.25, '#6c666b', 1), (0.8, '#68636a', 1), (1, '#7a7378', 1)])
    )


# ---------------------------------------------------------------- clear lid, back
def backdrop():
    return [
        rect(0, 0, SEAM, H, 'url(#coolgeek_lid)'),
        rect(24, 110, 132, 590, 'url(#coolgeek_left)'),
        '<ellipse cx="150" cy="575" rx="110" ry="80" fill="url(#coolgeek_haze)"/>',
        '<ellipse cx="300" cy="300" rx="170" ry="80" fill="url(#coolgeek_haze)" opacity="0.6"/>',
    ]


# ---------------------------------------------------------------- open mechanism
def cavity():
    s = [path(poly('155,114 884,114 857,222 840,318 155,318'), '#1c1c1f')]

    # idler wheels half tucked under the top band
    for cx, cy, radii in ((228, 125, (44, 33, 23)), (310, 124, (46, 34))):
        s.append(circle(cx, cy, radii[0], '#262528'))
        for r, (color, op) in zip(radii, (('#6f6d74', 0.35), ('#0a0a0c', 0.9), ('#6f6d74', 0.3))):
            s.append(ring(cx, cy, r, color, 3, op))
    s += [circle(310, 124, 30, '#39383c'), ring(310, 124, 25, '#121215', 4),
          path(arc(312, 122, 20, 5, 165), stroke='#929197', sw=5, sop=0.9, cap='round'),
          circle(309, 122, 11, '#1a1a1d')]
    s.append(path(poly('302,119 316,119 309,128'), '#c9c7c4'))

    # pressed steel chassis
    plate = [
        # left lever plate
        'M183 171 L244 171 L254 167 L284 168 L288 172 L288 184 L266 186 L264 210 L269 222 L283 234 '
        'L292 248 L316 292 L326 318 L262 318 L246 284 L232 250 L170 250 L161 232 L169 215 L182 211 Z',
        # deck round the head
        'M388 124 C404 114 432 114 446 126 C458 136 482 134 506 138 L576 150 L630 146 L648 128 '
        'L652 105 L770 112 L770 129 L698 131 L698 150 L655 150 L655 212 L646 225 L646 256 L678 256 '
        'L678 318 L620 318 L618 300 L612 296 L572 296 L566 300 L566 318 L486 318 L486 266 L482 242 '
        'L478 226 L452 221 L444 208 L440 152 L388 148 Z',
    ]
    for d in plate:
        s += [path(d, stroke='#0b0b0d', sw=7, sop=0.8), path(d, 'url(#coolgeek_steel)'),
              path(d, stroke='#d4d3d8', sw=1.6, sop=0.8)]
    s.append(path(poly('664,106 684,107 680,156 670,156'), '#c8c7cc'))
    s += soft(poly('400,150 470,158 500,200 440,214'), '#c9c8ce', 0.16, 14)
    s += soft(poly('520,160 560,162 556,215 516,212'), '#6f6d74', 0.14, 14)
    s += soft(poly('628,155 646,155 642,250 622,250'), '#d2d1d6', 0.2, 8)
    s.append(path('M184 171 L244 171 M262 211 L262 190 M294 252 L322 312', stroke='#dcdbe0', sw=2.4, sop=0.8))
    s.append(path('M170 250 L182 214', stroke='#85848b', sw=2, sop=0.7))
    s += [circle(251, 185, 4, '#85848b', op=0.8), circle(252, 186, 2, '#c9c8cd')]

    # cut-outs
    dark = [
        'M196 185 Q201 180 208 183 L231 210 Q235 220 228 226 Q220 231 210 226 L196 212 L197 198 L194 194 Z',
        poly('249,261 261,255 267,259 272,255 299,280 289,291 272,278 250,296'),
        poly('499,228 558,228 558,258 543,258 543,240 530,238 510,234 499,240'),
        'M575 156 L627 156 L627 213 Q627 219 620 219 L605 219 L605 200 L599 200 L599 218 L575 218 Z',
        'M572 318 L572 300 L610 298 Q620 300 620 318 Z',
    ]
    for d in dark:
        s += [path(d, stroke='#d9d8dd', sw=3.4, sop=0.75), path(d, '#222125')]
    s += [path('M603 199 V217', stroke='#d0cfd4', sw=3),
          path(poly('508,234 530,240 530,296 514,280 508,266'), '#85848c'),
          path('M531 318 L531 262 Q531 256 538 256 L548 256', stroke='#c9c8ce', sw=6),
          path('M488 252 L490 270 L524 308', stroke='#d5d4d9', sw=4)]
    # the black link crossing the lower deck
    s += [path('M484 268 L520 306 L544 318', stroke='#1d1c20', sw=10, cap='round'),
          circle(523, 306, 10.5, '#222125'), ring(523, 306, 10.5, '#55535a', 1.2),
          path('M536 300 L548 314', stroke='#8f8d93', sw=7, cap='round')]
    # stamped part number
    two = 'M585 249 Q588 242 595 243 Q603 245 601 253 Q598 260 585 272 L604 272'
    s += [path(two, stroke='#77767d', sw=3.6, cap='round'), path(two, stroke='#b9b8be', sw=1, cap='round')]

    # black sliders and guides on the right
    d = poly('650,150 698,150 698,131 770,128 771,112 848,119 857,130 846,236 836,318 782,318 '
             '782,221 757,221 757,243 744,243 744,221 724,221 724,318 672,318 672,256 646,256 '
             '646,225 654,214 654,152')
    s += [path(d, stroke='#0a0a0c', sw=4), path(d, '#1e1e21')]
    s += [path(poly('658,160 694,154 694,238 662,244'), '#2a292d'),
          path('M668 166 V232 M680 162 V236', stroke='#101012', sw=3),
          rect(700, 153, 56, 24, '#28272b'), rect(738, 154, 26, 22, '#3a393d'),
          rect(814, 232, 28, 86, '#29282c')]
    white = poly('771,113 810,117 810,171 789,171 789,155 801,150 771,124')
    s += [path(white, '#bcbabf'), path(white, stroke='#d8d7dc', sw=1.4),
          path(poly('771,125 798,150 788,155 771,155'), '#46454a')]
    for d, sw in (('M705 149 H749', 6), ('M706 181.5 H755', 6), ('M786 192 H796', 4), ('M789.5 198 V206', 3.6),
                  ('M824 164 V178', 4), ('M841 164 V212 H824 V201', 4.6), ('M857 126 L855 232', 4.4),
                  ('M857 126 L879 123', 4)):
        s.append(path(d, stroke='#c9c8cd', sw=sw))

    # ratchet window with its two black pawls
    window = poly('724,221 744,221 744,243 758,243 758,221 782,221 782,318 724,318')
    s += [path(window, '#c3c2c7'), path(window, stroke='#dedde2', sw=1.4),
          rect(744, 221, 14, 16, '#55545a'), rect(729, 272, 48, 46, '#cfced3')]
    s += [path('M724 242 Q742 240 746 254 L748 262', stroke='#1c1b1f', sw=10, cap='round'),
          path('M752 246 Q756 258 768 257 L775 270', stroke='#1c1b1f', sw=7, cap='round'),
          path('M724 268 L732 266', stroke='#1c1b1f', sw=5)]
    s += [path(poly('684,278 698,264 704,270 697,277 701,282 708,276 713,281 699,294'), '#cfced2'),
          rect(643, 292, 16, 26, '#222125', 2)]

    # moulded steps on the black parts
    s += [path('M654 162 L668 158 V236 M700 138 H764 M790 232 V312 M806 236 V312 M846 130 L834 240',
               stroke='#55535a', sw=2, sop=0.55),
          rect(760, 134, 12, 40, '#3d3c41', op=0.7), rect(652, 258, 16, 56, '#2e2d32'),
          rect(792, 260, 40, 58, '#27262a'), rect(158, 120, 60, 40, '#0d0d0f', op=0.35),
          rect(404, 240, 70, 60, '#2a292e', op=0.7), path('M396 196 V262 M412 250 H470', stroke='#4a484f', sw=3,
                                                          sop=0.6)]

    # left-hand bracket
    s += [rect(157, 166, 24, 38, '#16161a'),
          path('M158 167 V190 M179 167 V203 H158', stroke='#b9b8bd', sw=3.6),
          rect(356, 291, 20, 18, '#68666c', 1.5), rect(358, 293, 16, 5, '#86848a')]

    # lower roller with its shaft
    s += [circle(332, 199, 38, '#232226'), ring(332, 199, 36, '#55535a', 2.4, 0.4),
          ring(332, 199, 28, '#0b0b0d', 4), ring(332, 199, 20, '#5c5a61', 2.6, 0.55),
          circle(331, 199, 15, '#2b2a2e')] + pin(329, 199, 8.5, False)
    s.append(path(poly('360,120 392,118 384,144 364,150'), '#5c595f', fop=0.7))

    # torsion spring
    wire = ('M316 225 L345 266 Q352 276 349 286 Q344 297 332 297 Q318 295 316 281 Q316 265 332 262 '
            'Q343 261 352 265 L389 266 L478 242')
    s += [path(wire, stroke='#0a0a0c', sw=7, cap='round'), path(wire, stroke='#c7c6cb', sw=3.6, cap='round'),
          path('M318 228 L342 262', stroke='#f1f0f4', sw=1.4, cap='round')]
    s.append(circle(441, 296, 3.4, '#d8d7dc'))
    return s


# ---------------------------------------------------------------- top band
def band():
    d = ('M25 30 L1008 30 L1008 122 L884 120 Q860 118 838 113 C804 108 770 96 742 89 '
         'C702 78 660 76 620 79 C575 82 540 86 500 95 C462 104 430 106 402 112 Q380 118 364 121 L156 119 '
         'L25 119 Z')
    s = [path(d, 'url(#coolgeek_band)', fop=0.97), path(d, 'url(#coolgeek_bandv)')]
    # idlers and wiring dimly visible through it
    s += [circle(309, 122, 47, '#1d1b21', op=0.34), circle(310, 112, 32, '#1d1b21', op=0.3),
          circle(228, 128, 42, '#1d1b21', op=0.24), ring(228, 125, 31, '#16151a', 3, 0.3),
          ring(228, 125, 20, '#16151a', 2.4, 0.3)]
    for d_, color, sw, op in (('M540 30 C526 44 534 62 524 84', '#7a2630', 6, 0.5),
                              ('M548 36 C538 50 556 66 546 84', '#a89a96', 6, 0.25),
                              ('M516 44 C520 60 506 70 514 88', '#4c3a3c', 9, 0.35)):
        s += [path(d_, stroke=color, sw=sw * 1.9, sop=op * 0.35, cap='round'),
              path(d_, stroke=color, sw=sw, sop=op, cap='round')]
    s += [path(poly('300,30 306,30 352,119 340,119'), '#1c1a20', fop=0.18),
          rect(505, 31, 72, 60, '#8a7c7e', op=0.1), rect(150, 40, 12, 78, '#1c1a20', op=0.25),
          rect(160, 40, 2.4, 78, '#c9c2c8', op=0.22)]
    s += [line(360, 119.5, 156, 118.5, '#aea8b0', 1.8, 0.35),
          path('M364 121 Q380 118 402 112 C430 106 462 104 500 95 C540 86 575 82 620 79 C660 76 702 78 742 89 '
               'C770 96 804 108 838 113 Q860 118 884 120 L1006 122', stroke='#a59fa8', sw=1.6, sop=0.35)]

    # post and boss moulded into the lid at the right
    s += [rect(857, 30, 16, 54, '#1c1a20', op=0.32), line(857.5, 32, 857.5, 82, '#b9b2bb', 1.2, 0.2),
          circle(861, 95, 20, '#17161b', op=0.8), ring(861, 95, 16, '#5b5761', 3, 0.6),
          circle(861, 95, 8, '#6b6570'), circle(861, 95, 4, '#2a282d'),
          line(878, 115, 1004, 116, '#131216', 5, 0.35)]

    # the raised plate under the wordmark
    s += [path(poly('28,33 151,33 151,108 28,108'), '#918a8f', fop=0.34),
          line(29, 34, 150, 34, '#d5ced3', 1.6, 0.35), line(29, 33, 29, 108, '#d5ced3', 1.2, 0.25),
          line(28, 110, 152, 110, '#121115', 5, 0.55), line(153, 33, 153, 116, '#121115', 3, 0.4),
          line(28, 115.5, 156, 115.5, '#b6aeb5', 1.4, 0.35)]
    return s


# ---------------------------------------------------------------- play head
def head():
    # the pressed bracket, browned by the plastic over it
    s = [path('M374 116 C420 104 470 100 506 96 L590 84 L622 82 L636 96 L634 116 L650 128 L630 146 L576 150 '
              'L506 138 C482 134 458 136 446 126 C432 114 404 114 388 124 L374 124 Z', '#625a5e', fop=0.82),
         path(poly('590,83 622,82 636,96 633,112 620,122 590,120'), '#6f6662'),
         path('M456 112 Q462 124 486 121 L628 119 L636 106', stroke='#2c2729', sw=5, sop=0.7),
         path('M460 110 Q466 119 486 118 L626 116 L633 106', stroke='#a59a8e', sw=2.2, sop=0.9)]
    # wire guide with its green glint
    s += [path('M467 111 Q472 119 487 114', stroke='#cdd8d2', sw=5, cap='round'),
          path('M474 110 Q482 102 492 105', stroke='#3e7a64', sw=4, sop=0.8, cap='round'),
          path('M470 110 L480 113', stroke='#f2faf6', sw=2.6, cap='round')]
    s += [circle(608, 97, 17.5, '#26221f'), circle(608, 97, 14.5, '#c9c6bd'),
          ring(608, 97, 11, '#8a857c', 1.6, 0.8),
          path(arc(608, 97, 13, 160, 290), stroke='#f4f2ea', sw=2.4, sop=0.9, cap='round'),
          path('M601 97 H615 M608 90 V104', stroke='#24211e', sw=4.6, cap='round'), circle(608, 97, 5, '#24211e'),
          circle(606, 97.5, 1.8, '#e9e6dc'), circle(611, 97, 1.5, '#e9e6dc')]
    d = 'M509 100 L576 92 Q582 92 581.5 98 L578 148 Q577 155 568 156.5 L545 160 Q522 159 515 155 Q509 151 509 143 Z'
    s += [path(d, stroke='#1b1816', sw=6, sop=0.7), path(d, 'url(#coolgeek_head)'),
          path(d, stroke='#b7ac9f', sw=1.6, sop=0.9),
          path('M513.5 106 V143 Q515 153 526 154.5', stroke='#f3eee2', sw=3.4, sop=0.9, cap='round'),
          path('M575.5 100 L573 148', stroke='#f3eee2', sw=4, sop=0.85, cap='round'),
          path('M520 156 L545 157 L568 153', stroke='#e4ddd0', sw=1.8, sop=0.7),
          path(poly('510,100 577,92 577,100 510,108'), '#a89d90', fop=0.35)]
    for text, y in (('B00501', 117.5), ('013633', 135.5)):
        s.append(fitted_text(text, 'Arial.ttf', (521, y), (570, y), 14, '#302a25', halo=False, op=0.92))
    s += [path('M539 143 Q540 140 545 140 Q550 140 551 143 Q549 150 545 151 Q541 150 539 143 Z', '#eee9de'),
          path('M545 143 V149', stroke='#39322c', sw=3, cap='round')]
    return s


# ---------------------------------------------------------------- wordmark
def wordmark():
    top, bot, sw = 61.6, 82.8, 4.1
    t, b, m = top + sw / 2, bot - sw / 2, (top + bot) / 2
    strokes = []
    for ch, x0, x1 in (('C', 54.5, 77.5), ('O', 83, 108), ('O', 114, 139), ('L', 146.5, 166),
                       ('G', 172.5, 198), ('E', 205.5, 225.5), ('E', 231.5, 251), ('K', 255.5, 275)):
        left, r = x0 + sw / 2, x1 - sw / 2
        c = 7.5
        if ch == 'C':
            d = (f'M{r} {t} L{left + c} {t} Q{left} {t} {left} {t + c} L{left} {b - c} Q{left} {b} {left + c} {b} '
                 f'L{r} {b}')
        elif ch == 'O':
            d = (f'M{left + c} {t} L{r - c} {t} Q{r} {t} {r} {t + c} L{r} {b - c} Q{r} {b} {r - c} {b} '
                 f'L{left + c} {b} Q{left} {b} {left} {b - c} L{left} {t + c} Q{left} {t} {left + c} {t} Z')
        elif ch == 'L':
            d = f'M{left} {t} L{left} {b} L{r} {b}'
        elif ch == 'G':
            d = (f'M{r} {t} L{left + c} {t} Q{left} {t} {left} {t + c} L{left} {b - c} Q{left} {b} {left + c} {b} '
                 f'L{r - 4} {b} Q{r} {b} {r} {b - 4} L{r} {m + 0.5} L{r - 9} {m + 0.5}')
        elif ch == 'E':
            d = f'M{r} {t} L{left} {t} L{left} {b} L{r} {b} M{left} {m} L{r - 1.5} {m}'
        else:
            d = f'M{left} {t} L{left} {b} M{r} {t} L{left + 3} {m} L{r} {b}'
        strokes.append(d)
    d = ' '.join(strokes)
    return [path(d, stroke='#ded7dc', sw=sw + 1.2, sop=0.34, cap='square',
                 extra='transform="translate(0.9 1.3)"'),
            path(d, stroke='#0d0b10', sw=sw, cap='square')]


# ---------------------------------------------------------------- mechanism under the lid
def under_lid():
    s = []
    # moulded chassis seen through the smoke
    s += soft('M160 322 H246 V540 H160 Z', '#6a6366', 0.2, 16)
    s += soft(poly('240,530 420,560 640,556 668,520 690,540 850,545 850,588 240,588'), '#222125', 0.3, 12)
    s += soft(poly('255,316 350,316 372,352 344,352 300,330 262,345'), '#77717a', 0.28, 10)
    s += soft(poly('636,318 662,318 666,396 672,400 670,420 630,420 628,398 636,394'), '#1a191d', 0.62)
    s += soft(poly('540,322 622,322 618,362 548,362'), '#1d1c20', 0.42, 14)
    s += soft(poly('536,378 622,366 624,388 538,400'), '#222024', 0.55, 12)
    s += soft(poly('726,318 786,318 790,372 728,374'), '#847b82', 0.42, 14)
    s += soft(poly('790,316 822,316 826,378 792,384'), '#1d1c20', 0.28, 14)
    s += soft('M622 424 C640 390 668 372 702 362 M640 430 Q690 424 700 372', '#1c1b1f', 0.001, 20)
    s.append(path('M690 372 Q700 398 680 420 Q668 432 650 436', stroke='#8d868f', sw=2.4, sop=0.28))
    s += soft(poly('640,470 676,440 690,470 682,540 702,560 644,556 620,520'), '#625b62', 0.26, 12)
    s += soft(poly('430,450 500,462 544,470 520,486 440,478'), '#222124', 0.5, 14)
    s += soft(poly('236,340 262,330 262,440 236,430'), '#222125', 0.35, 10)

    # housing arc round the right spindle, with its eyelet
    d = 'M752 381 C790 386 822 410 838 450 C852 490 842 530 812 556'
    s += [path(d, stroke='#8b838c', sw=17, sop=0.14, cap='round'), path(d, stroke='#968e97', sw=9, sop=0.22,
                                                                        cap='round'),
          path(d, stroke='#b4acb4', sw=2.4, sop=0.24, cap='round')]
    s += [circle(816, 381, 13, '#1c1b1f', op=0.75), ring(816, 381, 16, '#9a929b', 3, 0.42)]
    s.append(path('M690 400 Q674 430 690 446', stroke='#8a838c', sw=3, sop=0.2, cap='round'))
    # big moulded circles round both wells
    for cx, cy, r, a0, a1 in ((360, 490, 104, 35, 215), (742, 478, 91, 120, 230)):
        s += [path(arc(cx, cy, r + 2, a0, a1), stroke='#0f0e12', sw=3, sop=0.35),
              path(arc(cx, cy, r, a0, a1), stroke='#a8a1aa', sw=1.6, sop=0.2)]
    s += [path(arc(358, 492, 101, 55, 125), stroke='#9a929c', sw=9, sop=0.1),
          path(arc(358, 492, 101, 62, 118), stroke='#b5adb5', sw=2.4, sop=0.3)]

    # translucent idler gear, with teeth down its lower left
    s += [path(gear(486, 389, 66, 62, 60), '#5b5457', fop=0.4),
          circle(486, 387, 62, 'url(#coolgeek_idler)'),
          path(gear(486, 390, 62, 58, 58), stroke='#453f43', sw=1.4, sop=0.4),
          path(arc(486, 387, 59, 130, 285), stroke='#aaa19c', sw=4, sop=0.28),
          path(arc(486, 387, 60, 288, 345), stroke='#b9b0b4', sw=2, sop=0.25)]
    d = capsule(478, 367, 23, 507, 415, 22)
    s += [path(d, stroke='#3a3538', sw=4, sop=0.55), path(d, '#766e6a', fop=0.7),
          path(d, stroke='#a69d98', sw=1.6, sop=0.5, extra='transform="translate(-1 -1.4)"')]
    s += [circle(500, 401, 14, '#4a4443'), ring(500, 401, 10.5, '#8a827c', 2, 0.8)] + pin(499.5, 400, 7, False)
    s.append(path('M475 372 L485 366 M480 369 L486 378', stroke='#454043', sw=2.6, sop=0.8))

    # small idler below
    s += [path(poly('452,470 524,474 536,545 456,548'), '#6d6668', fop=0.22),
          circle(492, 514, 38, '#716a6b', op=0.35), ring(492, 514, 40, '#1c1a1e', 2, 0.4),
          circle(491, 513, 19, '#464143'), ring(491, 513, 15, '#79716f', 3, 0.7)] + pin(491, 513, 7)
    s += soft(poly('498,540 520,522 552,548 548,558 506,554'), '#8f878d', 0.32, 8)

    # brass reduction gear
    s += [circle(581, 462, 62, '#17151a', op=0.35),
          path(gear(579, 455, 60.5, 54.5, 58), 'url(#coolgeek_brass)'),
          path(arc(579, 455, 56, 165, 320), stroke='#bda189', sw=5, sop=0.45),
          path(arc(579, 455, 56, 20, 120), stroke='#5f4b3d', sw=5, sop=0.35)]
    s.append(path(gear(579, 454.5, 60, 55, 58), stroke='#d9c0a4', sw=1, sop=0.5))
    boss = ('M549 433 Q557 420 572 417 L598 417 Q616 422 622 437 Q629 456 621 471 Q612 486 596 492 '
            'Q575 498 559 488 Q542 478 540 462 Q540 445 549 433 Z')
    s += [path(boss, '#9b7c62'), path(boss, stroke='#6e5644', sw=3, sop=0.8),
          path(boss, stroke='#c9ad93', sw=1.4, sop=0.65, extra='transform="translate(1 1.6)"')]
    s += [path(gear(578, 456, 21, 15.5, 12, 8), '#5f4a37'),
          path(gear(577, 454.5, 19, 14, 12, 8), '#cbb599'),
          ring(577, 454.5, 12, '#e6d4b6', 2.4, 0.8),
          circle(577, 454.5, 10, '#191a1e'), ring(577, 454.5, 5.5, '#33353c', 2, 0.9)]

    # left spindle: the black rocker it sits in
    d = capsule(313, 392, 52, 355, 477, 56)
    s += [path(d, stroke='#8d8590', sw=11, sop=0.13), path(d, stroke='#0e0d10', sw=3, sop=0.9),
          path(d, '#1d1d20')]
    s.append(path(arc(313, 392, 50, 180, 285), stroke='#8a838d', sw=1.6, sop=0.35))
    for i in range(8):
        a = math.radians(188 + i * 9)
        s.append(line(round(318 + 37 * math.cos(a), 1), round(408 + 37 * math.sin(a), 1),
                      round(318 + 47 * math.cos(a), 1), round(408 + 47 * math.sin(a), 1), '#55525a', 4, 0.5))
    # the chassis lever reaching down into it
    lever = 'M272 319 L322 319 L338 346 L381 420 L378 427 L358 425 L314 362 L300 345 Z'
    s += [path(lever, stroke='#0c0b0e', sw=5, sop=0.45), path(lever, '#837e85'),
          path(poly('313,360 338,346 381,421 378,427 358,425'), '#a6a5ac'),
          path('M315 362 L338 347 L380 421 L377 426 L359 424 Z', stroke='#cbcad0', sw=2, sop=0.9),
          path('M343 370 L348 375 L352 374', stroke='#222126', sw=4)]
    # wells: a black cup, grooves, and the collar under each spindle
    for cx, cy in SPINDLES:
        s += [circle(cx, cy, 62, '#0f0e11', op=0.5), circle(cx, cy, 57, 'url(#coolgeek_well)'),
              ring(cx, cy, 57, '#55525a', 1.4, 0.55), ring(cx, cy, 45, '#0b0b0d', 5, 0.8),
              ring(cx, cy, 36, '#45434a', 2.2, 0.55), ring(cx, cy, 32, '#0a0a0c', 3),
              path(arc(cx, cy, 41, 185, 250), stroke='#6c6972', sw=2, sop=0.4),
              path(arc(cx, cy, 55, 20, 110), stroke='#6c6972', sw=2.4, sop=0.35)]
    return s


# ---------------------------------------------------------------- left-hand wheel
def flywheel():
    cx, cy = 139, 424
    s = [circle(cx + 3, cy + 3, 110, '#17161a', op=0.55), circle(cx, cy, 108, '#222124'),
         circle(cx - 1, cy - 1, 104, 'url(#coolgeek_cream)'),
         path(arc(cx - 1, cy - 1, 101, 200, 330), stroke='#c9c7b8', sw=3, sop=0.55),
         path('M201 344 Q230 380 228 430 Q226 480 196 512', stroke='#78766e', sw=1.6, sop=0.6)]
    # the clear tab with its thumb hole, at upper left
    s += [path('M42 372 Q52 350 70 340 L66 330', stroke='#2a2926', sw=4),
          path('M46 370 Q50 356 62 356 Q66 366 56 374 Z', '#8e8c83'),
          path('M46 370 Q50 356 62 356 Q66 366 56 374 Z', stroke='#55534e', sw=2)]
    s += [circle(137, 422, 29.5, '#26252a'), circle(136.5, 421.5, 26, '#8d8c93'),
          ring(136.5, 421.5, 24, '#a9a8ae', 2.4, 0.8), circle(148, 411, 7, '#a5a4aa'),
          circle(148.5, 411.5, 4.4, '#55555b')]

    # motor post and the thin black arm across the wheel
    s += [rect(66, 274, 10, 58, '#c6c0c4', 2, op=0.8),
          path(poly('72,277 94,277 96,282 108,286 110,318 82,330 72,326'), '#17161a'),
          rect(91, 284, 5, 36, '#8a8388', 2, op=0.55), rect(74, 277, 19, 4, '#3a383d', 1)]
    arm = 'M76 320 L77 362 L86 378 L86 408'
    s += [path(arm, stroke='#cfcbc0', sw=13, sop=0.7), path(arm, stroke='#1c1b1d', sw=9),
          path('M74.5 322 L75.5 361 L84 378 L84 404', stroke='#5e5a5c', sw=1.6)]

    # smoked bracket with the spring contact
    d = poly('22,438 64,436 65,505 72,520 72,548 22,548')
    s += [path(d, '#39363c', fop=0.78), path('M24 441 H62 V506', stroke='#8b848b', sw=4, sop=0.65),
          rect(40, 452, 14, 40, '#8b8782', 2, op=0.6)]
    for d_, color, sw in (('M35 462 C42 470 52 482 54 494', '#19181b', 7), ('M37 460 C44 472 50 478 54 492',
                          '#d4d0c8', 2.2), ('M40 520 C36 496 44 474 50 486 C56 498 52 520 50 540', '#1c1b1e', 6),
                          ('M39 516 C36 496 43 478 49 488 C54 498 51 516 50 536', '#9a958c', 2)):
        s.append(path(d_, stroke=color, sw=sw, cap='round'))
    s += [rect(34, 517, 24, 6, '#b9b4ab', 2), circle(36, 520, 4, '#e4e0d8'), rect(50, 522, 9, 10, '#8f8a83', 1)]
    return s


# ---------------------------------------------------------------- the lid itself
def lid():
    s = []
    # smoked tab and its screw, above the block below the post side of the cavity
    s += [path('M98 258 V204 Q98 194 108 194 H146 Q152 195 152 202 V258 Z', '#2c2a30', fop=0.62),
          circle(121, 264, 20, '#222025', op=0.6), circle(121, 264, 7.5, '#6d665f'), circle(120, 263, 3, '#a49d90')]
    d = poly('157,250 246,250 246,316 157,316')
    s += [path(d, '#4d484e', fop=0.88), line(157, 251, 246, 251, '#b0a8b0', 1.6, 0.45),
          path(poly('157,252 188,252 210,300 157,306'), '#222025', fop=0.4),
          circle(212, 264, 9, '#222025', op=0.4), rect(233, 256, 7, 60, '#16151a', op=0.7),
          rect(230, 270, 2, 46, '#b3abb3', op=0.35)]

    # the wall right of the cavity, lit along its slope
    d = poly('884,120 1004,122 1004,318 836,318 856,226')
    s.append(path(d, '#36333a', fop=0.6))
    s.append(path(poly('884,120 918,121 868,318 838,318 857,222'), '#958a91', fop=0.28))
    s += bevel('M884 120 L857 226 L836 318', lo=0.4, do=0.4)
    s += [rect(868, 262, 9, 54, '#1c1b20', 3, op=0.65), line(862, 252, 859, 318, '#b7afb7', 1.4, 0.3)]

    # lower compartment: horizontal lip of the cassette door
    s += [line(236, 315, 846, 315, '#aaa2ac', 1.8, 0.5), line(240, 318.5, 844, 318.5, '#0f0e12', 4, 0.4),
          rect(246, 320, 596, 12, '#8d858f', op=0.07)]

    # the two long vertical ribs of the door
    for d_ in ('M229 250 V733 H220 V766', 'M244 258 V737 L232 744'):
        s += bevel(d_, lo=0.34, do=0.5, sw=2.2, off=3)
    d_ = 'M869 262 V734 Q874 744 879 734 V262'
    s += [path(d_, stroke='#100f13', sw=4, sop=0.45, extra='transform="translate(3 2)"'),
          path(d_, stroke='#b3acb6', sw=1.8, sop=0.34)]

    # ledge across the bottom compartment
    ledge = 'M60 593 H222 M246 593 H640 L662 583 H862'
    s += [path(ledge, stroke='#aaa2ac', sw=15, sop=0.1), path(ledge, stroke='#b4adb6', sw=6, sop=0.24),
          path(ledge, stroke='#0f0e12', sw=4, sop=0.25, extra='transform="translate(0 10)"')]

    # floor: soft patches of reflected light
    s += soft('M56 690 H128 V752 H56 Z', '#8b838b', 0.04, 30)
    s += soft('M424 690 H508 V752 H424 Z', '#908890', 0.16, 20)
    s += soft('M108 606 H152 V668 H108 Z', '#99909a', 0.08, 24)
    s += [line(60, 752, 1000, 752, '#a7a0aa', 7, 0.08), line(246, 745, 862, 745, '#a7a0aa', 2, 0.12)]

    # screws and bosses
    s += screw(106, 147, 13, 29, 25, '#77736c', 0.72)
    s += screw(212, 564, 10, 23, 40, '#8d8878', 0.8)
    s += screw(111, 698, 13.5, 30, 15)
    s += screw(955, 698, 13.5, 30, 30)
    s += screw(969, 146, 10.5, 18, 20, '#8b8376', 0.85)
    s += screw(832, 563, 9, 27, 0, '#a7a198', 0.75)
    s += [circle(550, 691, 17, '#1d1b21', op=0.65), ring(550, 691, 18, '#a59ea8', 1.2, 0.2),
          path(poly('550,680 561,691 550,702 539,691'), '#776d60'), circle(548, 689, 4, '#a89d8b')]
    s += [circle(664, 562, 9, '#837b81', op=0.75), circle(662, 560, 4, '#aaa2a8', op=0.6)]

    # door catch at the bottom centre
    s += [rect(515, 718, 68, 20, '#131216', 2), path('M513 738 V716 H585 V738', stroke='#9a929b', sw=2, sop=0.6),
          rect(524, 738, 52, 28, '#6a646b', 2, op=0.55), line(524, 739, 576, 739, '#c0b8c0', 2.4, 0.6),
          rect(515, 734, 8, 32, '#17161a', 1), rect(576, 734, 8, 32, '#17161a', 1),
          rect(513, 747, 9, 5, '#e0dbe0', 1, op=0.9), rect(576, 747, 9, 5, '#e0dbe0', 1, op=0.9)]
    s += [path('M750 735 H740 V752 Q746 756 746 768', stroke='#9f979f', sw=3.4, sop=0.65),
          rect(739, 762, 10, 4, '#d5cfd5', 1, op=0.75), rect(747, 756, 4, 12, '#121115')]

    # left wall: latch bars and the dark foot
    s += [rect(36, 606, 18, 60, '#141317', 3), path('M38 609 V660 L50 662', stroke='#d9d3d8', sw=3.4, sop=0.85),
          rect(44, 614, 4, 46, '#3a373d'), rect(56, 628, 12, 20, '#161519', 2),
          path('M58 630 H66 V645', stroke='#c4bcc0', sw=2.4, sop=0.75), rect(60, 646, 7, 40, '#1b1a1e'),
          path(poly('50,540 62,552 68,592 51,592'), '#cfc6cc', fop=0.6),
          rect(47, 541, 12, 50, '#222125', 3, op=0.7),
          rect(34, 691, 30, 62, '#7d747b', 6, op=0.25), rect(37, 701, 19, 46, '#1b1a1d', 3),
          line(28, 545, 28, 760, '#0f0e12', 3, 0.5), line(33, 548, 33, 690, '#b1aab2', 1.4, 0.3),
          line(86, 650, 86, 766, '#aaa2ac', 1.2, 0.18)]

    # right wall: catch and the segmented hinge strip
    catch = poly('968,292 999,290 999,362 972,360 961,346 961,312')
    s += [path(catch, stroke='#8b848d', sw=4, sop=0.35), path(catch, '#1b1a1f'),
          path(poly('972,311 996,301 998,358 973,348'), '#55515a'), line(993, 303, 994, 354, '#a59ea8', 2, 0.55),
          rect(988, 470, 17, 20, '#1b1a1f', op=0.8),
          path('M986 662 V482 H1000', stroke='#17161b', sw=3, sop=0.6)]
    s += [rect(989, 538, 18, 74, '#1a191e', 2), rect(989, 612, 19, 70, '#68636c', 2, op=0.8),
          rect(990, 682, 18, 66, '#1c1b20', 2), line(994, 615, 994, 680, '#a49da7', 2, 0.6),
          line(985, 320, 985, 590, '#121115', 2.4, 0.35), rect(972, 850 - 265, 5, 155, '#17161b', op=0.25),
          rect(978, 870, 3, 30, '#c9c2c8', op=0.7)]
    s += [rect(945, 600, 42, 40, '#1a191e', 3, op=0.16), path('M940 600 V668', stroke='#a8a1aa', sw=1.4,
                                                                sop=0.14),
          rect(982, 855 - 125, 4, 22, '#17161b', op=0.8), circle(984, 756, 2.4, '#cfc8ce', op=0.8)]
    return s


def rims():
    """The double wall of the clear lid, lit from the top."""
    s = []
    frame = 'M26 752 V36 Q26 27 36 27 H1004'
    s += [path(frame, stroke='#17161b', sw=7, sop=0.75)]
    # top, outside in
    s += [rect(0, 0, 1016, 7, '#4a474c'), line(6, 8.5, 1012, 8.5, '#a5a1a7', 3.4, 0.85),
          line(14, 13.5, 1010, 13.5, '#121115', 5, 0.85), line(18, 21, 1000, 21, '#8a868e', 2.4, 0.6),
          line(22, 26, 1008, 26, '#1b1a1f', 4, 0.8)]
    # left, outside in
    s += [rect(0, 14, 6.5, 766, 'url(#coolgeek_edge)'), line(11.5, 18, 11.5, 776, '#17151a', 6, 0.9),
          line(19, 22, 19, 770, '#8b858e', 2.6, 0.7), line(24, 30, 24, 768, '#1a191e', 4, 0.6)]
    s += [path(poly('0,44 6,48 10,56 10,128 5,136 0,136'), '#b3adb2'),
          path('M4 52 V130', stroke='#f3eff2', sw=4, sop=0.85, cap='round')]
    # bottom
    s += [line(22, 766, 1008, 766, '#1a191d', 5, 0.75), line(20, 773.5, 1008, 773.5, '#bdb7be', 3.2, 0.8),
          line(16, 779, 1010, 779, '#111014', 6, 0.9), rect(0, 782.5, 1016, 8.5, '#5c555a'),
          line(8, 785, 1012, 785, '#8e868c', 3, 0.75)]
    # corners
    s += [path('M8 24 Q10 9 26 8', stroke='#a5a1a7', sw=3, sop=0.8), path('M13 30 Q14 14 32 13.5',
               stroke='#141318', sw=5, sop=0.85), path('M12 762 Q13 778 30 779', stroke='#111014', sw=6, sop=0.9),
          path('M4 770 Q6 786 22 786', stroke='#8e868c', sw=3, sop=0.7),
          path('M3 14 L13 3', stroke='#d8d3d8', sw=2.4, sop=0.7, cap='round')]
    # the right-hand edge of the lid, against the panel
    s += [line(1005, 14, 1005, 776, '#1d1c22', 5, 0.6), line(1010.5, 12, 1010.5, 778, '#4c4950', 5, 1),
          line(1015.4, 9, 1015.4, 783, '#958d99', 4.6, 0.95)]
    return s


# ---------------------------------------------------------------- electronics panel
def panel():
    s = [rect(SEAM - 1, 0, W - SEAM + 1, H, '#151417'),
         # gap and clear housing round the board
         line(1018.5, 4, 1018.5, 788, '#050507', 3.4), line(1022, 10, 1022, 782, '#a8a3aa', 3, 0.9),
         line(1027, 14, 1027, 778, '#0b0b0d', 4),
         rect(1020, 0, 231, 7, '#403d42'),
         path('M1024 9 H1228 Q1244 10 1244 28 V760', stroke='#89858b', sw=3, sop=0.9),
         path('M1028 13.5 H1226 Q1239 14 1239 28', stroke='#0b0b0d', sw=4, sop=0.9),
         rect(1229, 30, 14, 730, '#262428'),
         line(1228, 30, 1228, 764, '#0d0d0f', 4),
         path(poly('1245,8 1251,16 1251,776 1245,786'), 'url(#coolgeek_edge)'),
         line(1246, 40, 1246, 750, '#aaa4a9', 1.6, 0.6),
         line(1026, 779.5, 1236, 779.5, '#0c0c0e', 5),
         rect(1020, 782, 231, 9, '#4c484d'), line(1024, 784.5, 1240, 784.5, '#858085', 3, 0.8),
         path('M1236 781 Q1245 778 1245 766', stroke='#8f898e', sw=3, sop=0.8)]
    # the board and the frame round it
    s += [rect(1034, 33, 191, 732, 'url(#coolgeek_panel)', 3),
          path('M1036 33.5 H1222 Q1224 34 1224 38', stroke='#58575c', sw=3.2),
          line(1222.5, 38, 1222.5, 760, '#454348', 2.6), line(1216, 44, 1216, 752, '#2c2b30', 5),
          line(1034.5, 40, 1034.5, 762, '#323238', 2, 0.8),
          line(1038, 756, 1218, 756, '#33373b', 3), line(1038, 761.5, 1220, 761.5, '#3b3e42', 2.4),
          line(1038, 759, 1216, 759, '#0b0c0e', 2),
          circle(1218, 760, 4, '#55575b'), rect(1034, 34, 190, 44, '#2a2c30', op=0.55)]
    s.append(label('2026-06-02 REV:03', 1070, 1166, 58.5, 9, '#c9cbce'))

    # OLED screen with its metal surround
    screen = 'M1043 80 H1153 V70 H1207 V238 H1043 Z'
    s += [path(screen, '#3a3a3e'), path(screen, stroke='#57575c', sw=2),
          rect(1049, 85, 154, 150, 'url(#coolgeek_screen)'),
          line(1044, 81, 1150, 81, '#77777c', 1.4), line(1155, 71.5, 1206, 71.5, '#77777c', 1.4),
          rect(1043, 236, 164, 4, '#55555a')]
    s.append(path(poly('1049,85 1120,85 1049,190'), '#cdd3e0', fop=0.018))

    # blue connector strip
    s += [rect(1043, 240, 164, 30, 'url(#coolgeek_blue)', 2), rect(1044, 241, 162, 13, '#30458d', 2, op=0.65),
          rect(1048, 256, 26, 12, '#3a4a78', 2, op=0.6), rect(1180, 257, 22, 10, '#3a4a78', 2, op=0.5),
          line(1044, 270.5, 1207, 270.5, '#55565c', 2)]
    for x, y, r, op in ((1050.5, 243, 3.2, 1), (1056.5, 243.5, 2.4, 0.9), (1199, 243, 3.2, 1),
                        (1204, 244, 2.6, 0.9)):
        s.append(circle(x, y, r, '#eef2ff', op=op))
    s.append(path('M1199 248 Q1206 252 1203 262', stroke='#1d6fc0', sw=5, sop=0.8))
    rng = random.Random(7)
    x = 1062.0
    while x < 1178:
        w = rng.uniform(1.5, 4.5)
        s.append(rect(round(x, 1), round(247 + rng.uniform(-1.4, 1.4), 1), round(w, 1),
                      round(rng.uniform(2.6, 5), 1), '#a9b6e6', 1, op=round(rng.uniform(0.2, 0.55), 2)))
        x += w + rng.uniform(0.6, 2)

    # flex ribbon with gold fingers
    s += [rect(1074, 254, 101, 75, '#262428', 2), rect(1070, 286, 108, 40, '#1f2023', 3, op=0.6),
          rect(1076, 255, 95, 11, '#33262a', op=0.9)]
    x = 1077.0
    while x < 1169:
        w = rng.uniform(2.4, 4.4)
        s.append(rect(round(x, 1), 266, round(w, 1), round(rng.uniform(17, 19), 1),
                      rng.choice(('#a8773f', '#b9854a', '#8f6839', '#c28a46')), 0.8))
        x += w + rng.uniform(1, 2.4)
    s += [rect(1078, 266, 90, 5, '#5a3c26', op=0.4), path('M1078 281 L1086 283 L1096 280', stroke='#e09c48',
                                                          sw=2.4, sop=0.8),
          line(1075, 327, 1174, 327, '#3b3a3f', 1.4, 0.8)]
    s.append(label('KMD655-101-V1', 1092, 1170, 311, 9.4))
    s.append(label('2606.20', 1105, 1146, 323.5, 9.4))

    # twenty-five LEDs, LED25 at the top
    for i in range(25):
        y = round(386.5 + i * 14.02, 1)
        s += [circle(1126.5, y, 7.4, '#0b0d10'),
              path(f'M1119.5 {y - 5.6} Q1114.5 {y} 1119.5 {y + 5.6} M1133.5 {y - 5.6} Q1138.5 {y} 1133.5 {y + 5.6}',
                   stroke='#b9bdc2', sw=1.7, sop=0.85),
              rect(1120, y - 4.6, 13, 9.2, '#a97b38', 4), rect(1121.4, y - 3.6, 10, 7.2, '#e5bd71', 3),
              rect(1124, y - 2.4, 5, 4.4, '#fbe3a4', 2),
              label(f'LED{25 - i:02d}', 1142, 1164, round(y + 3.4, 1), 6.6)]
    return s


# ---------------------------------------------------------------- finish
def glare():
    s = []
    # broad reflections on the clear lid
    s.append(path(poly('34,122 112,122 62,340 34,340'), '#e4d8de', fop=0.035))
    s.append(path(poly('620,322 700,322 560,740 486,740'), '#d9d0da', fop=0.016))
    s.append(path(poly('930,30 964,30 900,300 884,300'), '#d9d0da', fop=0.035))
    s.append('<ellipse cx="890" cy="66" rx="130" ry="70" fill="url(#coolgeek_haze)" opacity="0.5"/>')
    s.append('<ellipse cx="620" cy="690" rx="330" ry="110" fill="url(#coolgeek_shade)" opacity="0.18"/>')
    s.append('<ellipse cx="960" cy="440" rx="90" ry="240" fill="url(#coolgeek_haze)" opacity="0.35"/>')
    for x1, y1, x2, y2, w, op in ((300, 8, 700, 8, 1.6, 0.6), (760, 8.5, 1000, 8.5, 1.4, 0.7),
                                  (80, 773.5, 420, 773.5, 1.4, 0.7), (700, 774, 990, 774, 1.4, 0.6),
                                  (1015.5, 60, 1015.5, 420, 1.2, 0.7), (1022, 300, 1022, 700, 1.2, 0.6),
                                  (19, 130, 19, 330, 1.2, 0.5)):
        s.append(sliver(x1, y1, x2, y2, w, '#f4eff4', op))
    return s


def body():
    parts = backdrop() + cavity() + under_lid() + flywheel() + lid() + band() + head() + wordmark() + rims()
    s = [group(parts, clip='coolgeek_body'), group(panel(), clip='coolgeek_body'),
         group(glare(), clip='coolgeek_body')]
    rng = random.Random(1251)
    s.append(group(grain(rng, (('#e8e0ea', 1300, 4, 1.3, 0.055), ('#050407', 1300, 4, 1.4, 0.11),
                               ('#d8d0da', 200, 320, 2, 0.05)), x=(4, 1246), bottom=787),
                   clip='coolgeek_body'))
    # glyph outlines come out with a dozen decimals each
    return re.sub(r'\d+\.\d{5,}', lambda m: f'{float(m[0]):.2f}', svg(defs(), s, f'0 0 {W} {H}'))


# ---------------------------------------------------------------- spindle
def spindle():
    """Turns in the app, so every shade is centred: no directional light."""
    d = rad('coolgeek_sp_hub', [(0, '#26262a', 1), (0.75, '#2e2d32', 1), (1, '#1c1b1f', 1)])
    d += rad('coolgeek_sp_steel', [(0, '#77746e', 1), (0.55, '#b9b6af', 1), (0.8, '#8d8a85', 1),
                                   (1, '#5b5956', 1)])
    d += rad('coolgeek_sp_brass', [(0, '#c6a874', 1), (0.7, '#9b7e50', 1), (1, '#5f4c30', 1)])
    s = []
    fin = 'M-15 -52 L-12 -93 Q-11 -100 0 -100 Q11 -100 12 -93 L15 -52 Z'
    for a in (0, 120, 240):
        s.append(group([path(fin, '#4a484f'), path(fin, stroke='#77747d', sw=3),
                        path('M0 -94 V-60', stroke='#65626b', sw=7, cap='round')],
                       f'translate(100 100) rotate({a})'))
    s += [circle(100, 100, 61, 'url(#coolgeek_sp_hub)', stroke='#55525b', sw=3),
          circle(100, 100, 52, stroke='#0c0c0e', sw=4),
          circle(100, 100, 45, 'url(#coolgeek_sp_steel)'),
          circle(100, 100, 45, stroke='#d3d0c9', sw=2, sop=0.5),
          circle(100, 100, 27, '#24221f'),
          circle(100, 100, 19, 'url(#coolgeek_sp_brass)'),
          circle(100, 100, 7, '#33291a')]
    return svg(d, s, '0 0 200 200')


def main():
    out = os.path.join(ROOT, 'assets', 'cassette', 'players', 'coolgeek')
    tmp = os.path.join(ROOT, '.tmp', 'players', 'coolgeek')
    os.makedirs(out, exist_ok=True)
    os.makedirs(tmp, exist_ok=True)
    layers = {'body': body(), 'spindle': spindle()}
    for name, doc in layers.items():
        with open(os.path.join(out, f'{name}.svg'), 'w') as f:
            f.write(doc + '\n')

    def inner(doc):
        return doc[doc.index('>') + 1:doc.rindex('</svg>')]

    preview = [inner(layers['body'])]
    for cx, cy in SPINDLES:
        preview.append(group([inner(layers['spindle'])],
                             f'translate({cx - SPINDLE_R} {cy - SPINDLE_R}) scale({SPINDLE_R / 100})'))
    with open(os.path.join(tmp, 'preview.svg'), 'w') as f:
        f.write(svg('', preview, f'0 0 {W} {H}'))
    print({name: len(doc) for name, doc in layers.items()})


if __name__ == '__main__':
    main()
