# /// script
# dependencies = ["fonttools"]
# ///
"""The CP13 cassette player (white body, clear lid) behind the Cassette screen.

Geometry is in the cassette's units on the 1102x811 body rectangle. Shapes inside
`zoom(x, y, k)` use the pixels of that k-times view of the reference with its
origin at (x, y).
    uv run tool/cassette/compare_skin.py --svg .tmp/players/cp13/preview.svg \
        --ref .tmp/refs/players/cp13.png --out .tmp/players/cp13/compare
"""
import math
import os
import random

from art import ROOT, circle, group, path, rect, svg, zoom
from svg_util import lin, rad

W, H = 1102, 811
SPINDLES = ((356, 487), (746, 487))
SPINDLE_R = 31

rng = random.Random(1313)

WINDOW = ('M157 125 L901 125 L900 157 L857.5 319 Q854.5 330.5 843 330.5 L256 330.5 '
          'Q247 330.5 243 323 L157.5 160 Z')
PANEL_EDGE = ('L664 125 Q652 123 650.5 106 C649 90 637 80 621.5 80 C608 80 598.5 90 597 105 '
              'Q596 122 584 125 L19 125')
LEVER = ('M263 398 Q262 389 270 383 C286 371 312 362 338 358.5 L351 358.5 Q358 359.5 361 367 '
         'L405 462 A54 54 0 1 1 308 511 Z')


def poly(points, fill, **kw):
    return path('M' + ' L'.join(f'{x} {y}' for x, y in points) + ' Z', fill, **kw)


def stroke(d, color, sw, op=1.0, cap='butt'):
    return path(d, stroke=color, sw=sw, sop=op, cap=cap)


def soft(d, color, widths, op):
    """A blurred edge: stacked translucent strokes, widest first."""
    return [stroke(d, color, w, op, 'round') for w in widths]


def span(gid, x1, y1, x2, y2, stops):
    """A linear gradient in user space."""
    s = ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" '
            f'x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>')


def solid(stops):
    return [(o, c, 1) for o, c in stops]


def defs():
    well = [(126, '#2e3033'), (137, '#36393d'), (155, '#60646a'), (175, '#83888e'), (200, '#a0a5ab'),
            (240, '#adb0b5'), (290, '#b9bcc1'), (340, '#c4c7cb'), (390, '#cbccd0'), (450, '#d5d6da'),
            (540, '#d9dadc'), (690, '#d8d9dd'), (775, '#d1d2d6')]
    return ''.join((
        f'<clipPath id="cp13_window"><path d="{WINDOW}"/></clipPath>',
        '<clipPath id="cp13_disc"><rect x="34.5" y="290" width="280" height="290"/></clipPath>',
        '<clipPath id="cp13_body"><rect width="1102" height="811" rx="20"/></clipPath>',
        span('cp13_frame', 0, 0, 0, 24, solid([(0, '#c4c4c6'), (0.18, '#dedee0'), (0.6, '#fcfcfc'),
                                               (1, '#fdfdfd')])),
        span('cp13_panel', 0, 19, 0, 125, solid([(0, '#e7e8ea'), (0.12, '#eeeff1'), (0.5, '#eeeff1'),
                                                 (0.82, '#e8e9eb'), (0.96, '#e4e5e7'), (1, '#d1d2d5')])),
        span('cp13_well', 0, 126, 0, 775, solid([(round((y - 126) / 649, 3), c) for y, c in well])),
        span('cp13_wallL', 33, 0, 75, 0, [(0, '#2a2e34', 0.3), (0.5, '#2a2e34', 0.16), (1, '#2a2e34', 0)]),
        span('cp13_wallR', 1071, 0, 1022, 0, [(0, '#2a2e34', 0.3), (0.5, '#2a2e34', 0.15), (1, '#2a2e34', 0)]),
        span('cp13_deep', 0, 125, 0, 330, solid([(0, '#040404'), (0.1, '#09090a'), (0.22, '#171819'),
                                                 (0.4, '#2c2d2f'), (0.6, '#424347'), (0.8, '#4e4f53'),
                                                 (1, '#505256')])),
        span('cp13_plate', 0, 125, 0, 330, solid([(0, '#b9bbbd'), (0.14, '#d3d4d6'), (0.34, '#f1f2f3'),
                                                  (0.55, '#ffffff'), (1, '#ffffff')])),
        span('cp13_glare', 526, 270, 178.8, 116.1, [(0, '#ffffff', 0.37), (0.28, '#ffffff', 0.22),
                                                    (0.55, '#ffffff', 0.13), (1, '#ffffff', 0)]),
        span('cp13_glare_low', 526, 270, 178.8, 116.1, [(0, '#ffffff', 0.17), (0.4, '#ffffff', 0.09),
                                                        (1, '#ffffff', 0)]),
        lin('cp13_lever', [(0, '#5a5b60', 1), (0.45, '#66676c', 1), (1, '#77787e', 1)], 0, 0, 0.5, 1),
        lin('cp13_white', [(0, '#ffffff', 1), (1, '#f1f2f4', 1)]),
        lin('cp13_metal', [(0, '#eceef0', 1), (0.5, '#c9cbcf', 1), (1, '#a8abb0', 1)]),
        lin('cp13_post', [(0, '#6d7076', 1), (0.4, '#d9dbde', 1), (1, '#8e9196', 1)], 0, 0, 1, 0),
        lin('cp13_cavity', [(0, '#1b1c1e', 1), (0.5, '#37383b', 1), (1, '#55565a', 1)]),
        lin('cp13_clear', [(0, '#ffffff', 0.7), (0.35, '#ffffff', 0.18), (0.75, '#ffffff', 0.45),
                           (1, '#ffffff', 0.15)], 0, 0, 1, 0),
        rad('cp13_chrome', [(0, '#f4f4f6', 1), (0.55, '#aaacb0', 1), (1, '#57595e', 1)], '0.45', '0.62', '0.6'),
        rad('cp13_black', [(0, '#34353a', 1), (0.6, '#17181b', 1), (1, '#050506', 1)], '0.5', '0.6', '0.6'),
        rad('cp13_silver', [(0, '#ffffff', 1), (0.6, '#c6c8cc', 1), (1, '#85878c', 1)], '0.42', '0.38', '0.65'),
        rad('cp13_boss', [(0, '#ffffff', 0.35), (0.25, '#ffffff', 0.08), (1, '#ffffff', 0)]),
    ))


# ---------------------------------------------------------------- body frame
def frame():
    s = [rect(0, 0, W, H, '#fdfdfd', 20), rect(0, 0, W, 30, 'url(#cp13_frame)', 16),
         # outer edge of the moulding
         rect(0.8, 0.8, W - 1.6, H - 1.6, 'none', 19.2, stroke='#8f9195', sw=1.6, sop=0.6),
         rect(3.4, 3.4, W - 6.8, H - 6.8, 'none', 17, stroke='#c6c8cb', sw=2.6, sop=0.22),
         stroke('M24 1.5 H1078', '#a9aaad', 2.6, 0.5),
         # the clear strip on the right edge, where the wheel sat
         rect(1096.5, 49, 4.5, 87, '#eceded', 2, stroke='#aeb0b4', sw=0.9),
         # seam between frame and tray
         rect(16.8, 17, 1070.4, 779, '#313337', 14),
         rect(19.2, 19.2, 1065.6, 775, '#dddee1', 12)]
    gaps = []
    for x in (122, 234, 400, 548, 695, 860, 972, 1048):
        gaps.append(rect(x, 16.2, 10.5, 3.6, '#f4f4f5'))
    for x in (85, 150, 468, 625, 784, 943, 1009):
        gaps.append(rect(x, 793.4, 11, 3.4, '#f4f4f5'))
    for x in (16.2, 1084.2):
        for y in (80, 136, 380, 500, 690):
            gaps.append(rect(x, y, 3.4, 9, '#e2e3e5'))
    return s + gaps


def panel():
    top = f'M19 31 Q19 19 31 19 L1073 19 Q1085 19 1085 31 L1085 125 {PANEL_EDGE} Z'
    edge = f'M1085 125 {PANEL_EDGE}'
    return [path(top, 'url(#cp13_panel)'),
            stroke('M31 20 H1073', '#ffffff', 1.4, 0.9),
            stroke(edge, '#55575c', 5, 0.14), stroke(edge, '#8a8c90', 2.4, 0.65),
            stroke(edge, '#ffffff', 1.0, 0.7)]


def well():
    s = [rect(33, 125.5, 1038, 652, 'url(#cp13_well)'),
         rect(33, 126, 42, 650, 'url(#cp13_wallL)'), rect(1022, 126, 49, 650, 'url(#cp13_wallR)'),
         # the shadow the top panel throws into the well
         *[stroke(f'M33 {y} H1071', '#08090b', sw, op) for y, sw, op in
           ((126.5, 3, 0.55), (129, 5, 0.25), (133, 8, 0.12))],
         # side walls of the well
         stroke('M34 127 V572', '#ffffff', 2, 0.5), stroke('M37.5 130 V470', '#3d4046', 1.6, 0.35),
         stroke('M1070 127 V572', '#ffffff', 2, 0.5), stroke('M1066.5 130 V470', '#3d4046', 1.6, 0.3),
         stroke('M19.5 126 V680', '#ffffff', 1.6, 0.5), stroke('M32.4 126 V780', '#85888e', 1.4, 0.55),
         stroke('M1071.6 126 V780', '#85888e', 1.4, 0.55), stroke('M1084 126 V680', '#ffffff', 1.6, 0.5)]
    return s


# ---------------------------------------------------------------- mechanism window
def window_left():
    """Traced at crop (150, 122) x6."""
    s = []
    # pulleys lost in the dark
    s += [circle(430, 60, 150, '#141416', op=0.7), circle(450, 40, 70, '#060607'),
          stroke('M300 20 C320 200 500 240 640 110 L760 30', '#37383b', 7, 0.5),
          circle(1030, 40, 150, '#1b1c1e', op=0.7), circle(1030, 40, 148, stroke='#3a3b3e', sw=5, sop=0.5),
          poly(((765, 55), (785, 80), (750, 78)), '#c8c9cc'),
          # deck plates
          stroke('M790 708 H1620', '#1d1e20', 7, 0.7), stroke('M790 715 H1620', '#a2a4a8', 3, 0.3),
          stroke('M545 1138 H1620', '#1d1e20', 7, 0.55), stroke('M545 1145 H1620', '#b4b6ba', 3, 0.35),
          stroke('M1570 250 V700', '#8d9096', 3, 0.3)]
    # boss with the lit centre hole
    for r, fill, edge in ((163, '#ffffff', 0.04), (82, '#000000', 0.12), (55, '#ffffff', 0.06)):
        s.append(circle(1095, 468, r, fill, fop=edge, stroke='#101113', sw=8, sop=0.75))
        s.append(circle(1095, 470, r - 6, stroke='#90939a', sw=3, sop=0.28))
    s += [circle(1087, 465, 50, '#08080a'), circle(1087, 462, 44, '#ffffff')]
    # the white lever plate
    plate = ('M240 283 L540 310 L562 312 L606 287 L722 292 L722 362 L710 388 L704 500 L714 548 '
             'L800 718 L872 890 L962 1058 L986 1072 L1066 1256 L740 1256 L690 1192 L640 1100 '
             'L560 1052 L494 1046 L350 790 L204 506 L232 478 Z')
    s += [path(plate, '#000000', op=0.45, extra='transform="translate(9 7)"'), path(plate, 'url(#cp13_white)'),
          stroke('M204 506 L232 478 L240 283 L540 310', '#b9bbbf', 5, 0.8),
          path('M265 452 C282 405 345 398 382 430 L435 495 C458 532 445 582 400 598 C355 612 318 592 '
               '296 556 L268 500 C260 484 258 468 265 452 Z', '#333437', stroke='#a3a5a9', sw=4),
          path('M455 835 L497 814 L578 778 L592 758 L622 750 L646 776 L668 764 L690 766 L742 830 '
               'L776 852 L855 942 L790 995 L745 962 L680 914 L606 954 L632 1006 L560 1036 L544 1024 '
               'L520 954 L480 940 L464 884 Z', '#4c4d51', stroke='#9b9da1', sw=4),
          stroke('M478 850 L510 898', '#1f2022', 7, 0.9, 'round'),
          stroke('M690 1190 L968 1056', '#3c3d40', 12), stroke('M700 1200 L975 1067', '#b9bbbf', 4, 0.8)]
    for d, op in (('M455 465 Q500 500 520 560', 0.35), ('M385 670 L415 775', 0.25),
                  ('M475 690 L498 790', 0.3), ('M612 690 Q690 672 750 645', 0.25),
                  ('M330 322 L420 316', 0.3), ('M600 445 L612 462', 0.5), ('M690 372 L712 384', 0.4)):
        s.append(stroke(d, '#55575c', 3.4, op, 'round'))
    # dark foot left of the plate
    s.append(path('M490 1048 L560 1055 L640 1102 L692 1194 L738 1254 L640 1253 Q590 1245 560 1206 Z',
                  '#55565a', stroke='#28292b', sw=6))
    # torsion spring
    wire = ('M905 650 C915 668 930 682 945 696 L1135 955 L1205 1012 C1265 1080 1230 1160 1145 1168 '
            'C1070 1172 1032 1110 1040 1055 C1050 990 1110 962 1160 975 M1205 990 L1440 990 '
            'L1480 978 L1620 924')
    s += [circle(910, 648, 24, '#0c0c0d', op=0.75), circle(1142, 1068, 62, '#ffffff', fop=0.08),
          path(wire, stroke='#121315', sw=24, sop=0.7, cap='round', extra='transform="translate(8 10)"'),
          stroke(wire, '#b4b6ba', 20, 1, 'round'), stroke(wire, '#ffffff', 10, 1, 'round')]
    return zoom(150, 122, 6, s)


def glyphs():
    """HQ231207 in the squared face of the sticker; cells are 6 x 9."""
    shapes = {
        'H': 'M0 0V9 M6 0V9 M0 4.5H6',
        'Q': 'M1.2 0H4.8Q6 0 6 1.2V7.8Q6 9 4.8 9H1.2Q0 9 0 7.8V1.2Q0 0 1.2 0Z M3.5 6.5L6.6 10',
        '2': 'M0 0H4.8Q6 0 6 1.2V3.3Q6 4.5 4.8 4.5H1.2Q0 4.5 0 5.7V9H6',
        '3': 'M0 0H4.8Q6 0 6 1.2V7.8Q6 9 4.8 9H0 M1.5 4.5H6',
        '1': 'M0 0H2.5V9',
        '0': 'M1.2 0H4.8Q6 0 6 1.2V7.8Q6 9 4.8 9H1.2Q0 9 0 7.8V1.2Q0 0 1.2 0Z',
        '7': 'M0 0H6V1.5L2.5 9',
    }
    s, x = [], 0.0
    for ch in 'HQ231207':
        s.append(group([stroke(shapes[ch], '#dcb458', 1.7)], f'translate({x:.1f} 0)'))
        x += 5.6 if ch == '1' else 9.4
    return group(s, 'translate(521.8 132.4) scale(0.79 0.83)')


def window_middle():
    """Traced at crop (410, 122) x6."""
    s = [rect(0, 205, 190, 345, '#101112', op=0.35), rect(0, 690, 500, 18, '#000000', op=0.18),
         rect(0, 1135, 495, 130, '#ffffff', rx=8, op=0.04, stroke='#b9bbbf', sw=3, sop=0.2)]
    plate = ('M0 18 L620 30 L1060 34 L1500 150 L1500 550 L1448 550 L1448 598 L1428 598 L1428 890 '
             'L1500 896 L1500 1138 L1420 1138 L1415 1256 L1305 1256 L1298 1125 Q1290 1086 1245 1085 '
             'L855 1085 L745 975 L745 765 L838 765 L838 830 L935 830 L935 652 Q932 645 925 645 '
             'L578 645 L578 768 L462 768 L462 645 L248 645 L248 545 L185 540 L185 215 L0 200 Z')
    s += [path(plate, '#000000', op=0.4, extra='transform="translate(6 8)"'), path(plate, 'url(#cp13_plate)'),
          # lit tongue below the head, and its pin
          path('M745 765 L838 765 L838 830 L905 830 L905 1085 L855 1085 L745 975 Z', '#ffffff'),
          rect(906, 838, 26, 247, 'url(#cp13_post)'),
          stroke('M990 1090 V1130 L1065 1245', '#232427', 8, 0.8),
          poly(((775, 1253), (860, 1196), (950, 1253)), '#b9bbbf'),
          # brushed silver strip under the top panel
          poly(((0, 20), (620, 32), (620, 78), (500, 66), (470, 76), (345, 58), (290, 24), (0, 40)), '#a7a9ad',
               op=0.85),
          stroke('M285 22 Q320 70 380 66 L470 78 Q500 60 540 66 L625 76', '#3e4044', 11, 0.9, 'round'),
          stroke('M292 14 Q330 56 385 52 L470 62 Q505 44 545 52 L625 60', '#ffffff', 5, 0.9)]
    # scratches in the metal: dense by the top left, sparse to the right
    tones = (('#2d2f33', 3.6, 0.6), ('#4a4d53', 2.6, 0.6), ('#85888e', 2.2, 0.55))
    for i, (color, sw, op) in enumerate(tones):
        d = []
        for cx, cy, sx, sy, n, length in ((150, 75, 150, 35, 44, 44), (330, 260, 150, 120, 24, 70),
                                          (420, 440, 160, 100, 9, 34), (1160, 520, 110, 190, 9, 56)):
            for _ in range(n):
                x, y = rng.gauss(cx, sx), rng.gauss(cy, sy)
                if not (10 < x < 1420 and 38 < y < 620) or 610 < x < 1080 and y < 250:
                    continue
                a = math.radians(rng.gauss(28 if cx < 900 else -35, 16))
                ln = rng.uniform(4, length * (1.6 if i == 2 else 1))
                d.append(f'M{x:.0f} {y:.0f}q{ln * math.cos(a) / 2:.0f} {ln * math.sin(a) / 2 - 4:.0f} '
                         f'{ln * math.cos(a):.0f} {ln * math.sin(a):.0f}')
        s.append(stroke(''.join(d), color, sw, op, 'round'))
    # dark slide with its translucent boss
    s += [path('M0 205 L182 215 L182 540 L246 545 L246 700 L0 700 Z', '#505155'),
          rect(14, 265, 150, 290, 'none', stroke='#85888e', sw=4, sop=0.35),
          circle(85, 565, 92, 'url(#cp13_boss)', stroke='#9a9da3', sw=5, sop=0.4),
          stroke('M0 558 H176', '#a6a9ae', 3, 0.4), circle(72, 550, 22, 'url(#cp13_boss)')]
    # the far end of the spring
    for d in ('M-10 955 L450 752', 'M578 706 Q640 676 722 662 C760 650 772 690 742 688 C722 684 728 668 742 662'):
        s += [path(d, stroke='#2a2b2e', sw=20, sop=0.4, cap='round', extra='transform="translate(5 10)"'),
              stroke(d, '#c3c5c9', 18, 1, 'round'), stroke(d, '#ffffff', 9, 1, 'round')]
    # serial sticker on its clip
    s += [rect(625, 22, 17, 225, '#b7b9bd'), rect(1046, 22, 20, 160, '#b7b9bd'),
          stroke('M640 176 Q845 218 1065 174', '#55575c', 9, 0.9),
          stroke('M642 192 Q845 234 1060 188', '#85888e', 4, 0.8),
          path('M645 22 H1045 V150 Q1044 162 1028 162 H662 Q648 162 645 148 Z', '#57585c'),
          stroke('M648 165 H1040', '#d9dadd', 4, 0.8)]
    return zoom(410, 122, 6, s)


def window_right():
    """Traced at crop (650, 122) x6."""
    s = [rect(260, 40, 780, 310, '#000000', op=0.16, stroke='#6c6f76', sw=5, sop=0.3),
         stroke('M262 344 H1036', '#000000', 10, 0.5),
         stroke('M1272 30 V990', '#8f9298', 5, 0.22), rect(1276, 30, 220, 950, '#000000', op=0.16),
         rect(95, 270, 155, 420, '#000000', op=0.18, stroke='#85888e', sw=4, sop=0.25)]
    # the metal bracket beside the top screw
    s += [path('M0 30 L140 30 L140 175 L80 182 L80 520 L18 545 L0 590 Z', 'url(#cp13_white)'),
          path('M143 30 H250 V175 L205 222 V272 H147 Z', 'url(#cp13_metal)'),
          rect(255, 45, 92, 130, 'url(#cp13_metal)'),
          stroke('M80 182 V520 L18 545', '#55575c', 6, 0.7), stroke('M0 200 Q40 290 78 320', '#6b6d72', 4, 0.6)]
    # slide and boss
    s += [path('M18 545 H95 V470 H250 V705 H15 Z', '#ffffff', fop=0.05, stroke='#85888e', sw=5, sop=0.3),
          circle(182, 560, 92, 'url(#cp13_boss)', stroke='#8d9096', sw=6, sop=0.35),
          stroke('M95 532 H272', '#a6a9ae', 3, 0.4), circle(180, 548, 30, 'url(#cp13_boss)'),
          rect(815, 52, 218, 182, '#ffffff', rx=4), stroke('M860 80 L890 215', '#9a9ca1', 3, 0.6),
          path('M0 900 L188 900 Q208 902 208 920 V1256 H90 V1140 L0 1136 Z', '#ffffff'),
          stroke('M0 898 L188 898 Q210 900 210 920 V1256 M88 1256 V1138 H0', '#27282a', 5, 0.85),
          # the slot with the circuit pieces
          rect(517, 575, 348, 690, '#000000', op=0.1, stroke='#7b7e84', sw=5, sop=0.5),
          stroke('M519 828 H864 M519 930 H864', '#ffffff', 12),
          rect(690, 580, 130, 97, '#ffffff'),
          path('M519 658 H618 L660 690 L700 678 H818 V731 H690 L672 722 V850 H615 V735 L590 712 H519 Z',
               '#ffffff'),
          path('M780 806 H835 V922 H820 L780 866 Z', '#ffffff'),
          stroke('M700 681 H818', '#55575c', 9),
          path('M528 1256 C545 1140 635 1080 720 1080 L855 1080 V1256 Z', '#ffffff', fop=0.08),
          poly(((686, 1256), (712, 1226), (740, 1256)), '#1b1c1e')]
    for x, y, dx, dy, op in ((1276, 780, 24, -14, 0.9), (1270, 978, 7, -3, 0.9), (1215, 935, -6, 16, 0.0),
                             (1150, 1170, -14, 12, 0.0)):
        s.append(stroke(f'M{x} {y}l{dx} {dy}', '#ffffff' if op else '#121213', 9, op or 0.9, 'round'))
    return zoom(650, 122, 6, s)


def window():
    s = [path(WINDOW, 'url(#cp13_deep)'),
         group([window_left(), window_middle(), window_right()], clip='cp13_window'),
         # cut edge of the deck
         stroke('M901 126 L900 157 L857.5 319 Q854.5 330.5 843 330.5 L256 330.5 Q247 330.5 243 323 '
                'L157.5 160 L157 126', '#16171a', 2.2, 0.75),
         stroke('M904 127 L903 158 L860.5 320 Q857 333.5 843 333.5 L256 333.5 Q245 333.5 240 325 '
                'L154.5 161 L154 127', '#ffffff', 1.4, 0.45)]
    return s


def notch():
    """The metal tongue the top screw holds, and the screw itself."""
    tongue = ('M597 106 C598 90 608 80 621.5 80 C637 80 649 90 650.5 106 L651 115 Q664 118 664 130 '
              'Q663 144 652 148 L622 150 L589 144 Q586 132 592 122 Z')
    s = [path(tongue, 'url(#cp13_metal)'),
         stroke('M589 144.5 L622 150 L652 148.5 Q664 144 664.5 129', '#17181a', 3.2, 0.85, 'round'),
         stroke('M595 115.5 H637.5', '#5d6066', 2, 0.8), stroke('M596 118 H638', '#ffffff', 1.4, 0.9),
         stroke('M597 108 C598 90 608 80.5 621.5 80.5 C637 80.5 649 90 650.5 108', '#9c9fa5', 2.4, 0.7),
         *[circle(621.8, 99.5, r, '#2c2e33', op=op) for r, op in ((24, 0.14), (22, 0.28), (20.4, 0.6))],
         circle(622, 99.5, 18.8, 'url(#cp13_black)'),
         path('M604.5 103 Q615 96 624 101 Q632 95 640 98 Q640 118 621 118 Q608 117 604.5 103 Z',
              'url(#cp13_chrome)'),
         path('M608 88 Q615 81 627 82 Q618 87 613 96 Q608 97 608 88 Z', '#9fa2a8', op=0.55)]
    for a in (45, 135):
        dx, dy = 8 * math.cos(math.radians(a)), 8 * math.sin(math.radians(a))
        d = f'M{621.5 - dx:.1f} {97 - dy:.1f} L{621.5 + dx:.1f} {97 + dy:.1f}'
        s += [stroke(d, '#a9acb2', 3.8, 0.95, 'round'), stroke(d, '#2b2c30', 1.4, 0.9, 'round')]
    s += [circle(612, 103, 2.4, '#ffffff', op=0.85), circle(631.5, 105, 1.8, '#ffffff', op=0.7)]
    s.append(path('M633 93 Q638 100 635 106 Q630 101 633 93 Z', '#f2f2f4', op=0.8))
    return s


# ---------------------------------------------------------------- hardware
def black_screw(cx, cy):
    s = [circle(cx, cy, 25.5, '#1d1e22', op=0.55), circle(cx, cy, 23, '#2c2d31'),
         circle(cx, cy, 20.5, '#08090b'), circle(cx, cy, 18, stroke='#8e9197', sw=1.2, sop=0.65),
         circle(cx, cy, 16.5, 'url(#cp13_black)'), circle(cx, cy + 1, 10.5, '#8e9197', op=0.4)]
    s += [path(f'M{cx - 12} {cy + 3} Q{cx - 9} {cy + 15} {cx + 5} {cy + 13} Q{cx - 3} {cy + 8} '
               f'{cx - 3} {cy} Z', '#d7d9dd', op=0.9),
          path(f'M{cx + 2} {cy - 13} Q{cx + 12} {cy - 10} {cx + 13} {cy} Q{cx + 7} {cy - 4} '
               f'{cx + 1} {cy - 3} Z', '#a9acb2', op=0.75),
          stroke(f'M{cx - 12} {cy + 11} Q{cx} {cy + 18} {cx + 12} {cy + 11}', '#b9bcc2', 1.6, 0.6, 'round')]
    for dx, dy in ((7.6, 7), (-7.6, 7)):
        d = f'M{cx - dx} {cy - dy} L{cx + dx} {cy + dy}'
        s += [stroke(d, '#c9ccd2', 6.6, 0.3, 'round'), stroke(d, '#040405', 5.2, 1, 'round')]
    return s


def silver_screw(cx, cy):
    s = [circle(cx, cy, 24, '#c4c6ca', stroke='#a4a6ab', sw=1.4),
         circle(cx, cy, 19.5, '#9b9ea3'), circle(cx, cy, 17, '#dfe0e3'),
         circle(cx, cy, 14.5, 'url(#cp13_chrome)', stroke='#6c6f75', sw=1.2),
         path(f'M{cx - 12} {cy - 5} Q{cx} {cy - 16} {cx + 12} {cy - 5} Q{cx} {cy - 10} {cx - 12} {cy - 5} Z',
              '#ffffff', op=0.9)]
    for dx, dy in ((5.6, 5), (-5.6, 5)):
        d = f'M{cx - dx} {cy - dy} L{cx + dx} {cy + dy}'
        s += [stroke(d, '#f4f4f6', 5, 0.8, 'round'), stroke(d, '#35363a', 2.8, 1, 'round')]
    return s


def clip_square(x, light_x):
    return [rect(x - 2, 182.5, 73.5, 71, '#33363c', 11, op=0.25),
            rect(x, 184.5, 69.5, 67, '#4e525a', 9, op=0.5, stroke='#3b3e44', sw=3, sop=0.75),
            rect(x + 6, 190, 58, 56, '#8d9298', 6, op=0.7),
            rect(light_x, 196.5, 39.5, 45, '#c6c9cd', 8, stroke='#e4e6e9', sw=1.4, sop=0.8),
            stroke(f'M{x + 6} 253 H{x + 64}', '#ffffff', 1.4, 0.55)]


def corners():
    s = black_screw(75, 155) + black_screw(1028.7, 155.5) + clip_square(56, 76) + clip_square(977.5, 988.5)
    # clear latch posts standing in front of the squares
    for x, sign in ((63, 1), (1039, -1)):
        far = x + 13 * sign
        s += [rect(min(x, far), 195, 13, 70, 'url(#cp13_clear)', 2, stroke='#3f4248', sw=1.4, sop=0.6),
              stroke(f'M{x + 4 * sign} 198 V262', '#2f3237', 2.2, 0.6),
              stroke(f'M{x + 10 * sign} 196 V258', '#ffffff', 1.4, 0.75),
              rect(min(x, far) + 1, 243, 11, 6, '#e9eaed', 1.5, stroke='#34363b', sw=1.2),
              stroke(f'M{x + 5 * sign} 262 L{x + 12 * sign} 285', '#3f4248', 1.4, 0.5)]
    # wire catches
    s += [stroke('M62 219 H42', '#63666d', 3, 0.8), rect(30, 215.5, 12, 7, '#dfe1e4', 2, stroke='#63666d', sw=1),
          rect(1056.5, 149, 7, 52, 'url(#cp13_clear)', 2, stroke='#4a4d54', sw=1.1, sop=0.6),
          rect(1056, 192, 8, 6, '#e4e5e8', 2, stroke='#45484e', sw=1),
          rect(106.5, 270, 7, 27, '#5d6470', 2, op=0.55), rect(989.5, 270, 7, 27, '#5d6470', 2, op=0.55),
          rect(106, 790 - 524, 3, 16, '#ffffff', 1, op=0.5)]
    return s


def disc():
    return [group([circle(136.5, 431, 120.5, '#222326'), circle(137.2, 431.5, 116.6, '#f3f4f6'),
                   circle(138, 432, 114.5, '#ffffff'),
                   circle(135.5, 431, 26.8, '#fafafb', stroke='#55585e', sw=1.5),
                   stroke('M113 446 A27 27 0 0 0 158 446', '#b9bbbf', 1.2, 0.7)], clip='cp13_disc')]


def lever():
    """The left spindle's swing arm, with its rack and the star gear."""
    s = [*soft(LEVER, '#55585e', (9, 5), 0.17), path(LEVER, 'url(#cp13_lever)'),
         path('M263.5 397 Q263 389 271 383 C286 372 311 363 337 359 L352 359 Q358 360 361 367 L372 391 '
              'L362 388 L352 369 L336 372 C310 380 285 398 270 422 Z', '#46474b')]
    # toothed rack: an arc of small teeth
    for start, ctrl, end, n in (((272, 422), (287, 397), (318, 389), 11), ((352, 376), (360, 378), (368, 382), 3)):
        d = f'M{start[0]} {start[1]}'
        for i in range(n):
            t, u = (i + 0.5) / n, (i + 1) / n
            mx, my = (((1 - t) ** 2 * start[k] + 2 * t * (1 - t) * ctrl[k] + t ** 2 * end[k]) for k in (0, 1))
            ex, ey = (((1 - u) ** 2 * start[k] + 2 * u * (1 - u) * ctrl[k] + u ** 2 * end[k]) for k in (0, 1))
            d += f' L{mx + 2.6:.1f} {my + 3.6:.1f} L{ex:.1f} {ey:.1f}'
        s.append(stroke(d, '#3e3f43', 2.4, 0.95))
    s.append(stroke('M270 419 Q284 392 319 383', '#2b2c30', 2.4, 0.8))
    # the bright metal strip
    strip = 'M301.7 366 L341.7 358 L345 366 L379.7 441 L363 440.5 L356.7 433 L309.5 376 Z'
    s += [path(strip, '#1d1e21', op=0.55, extra='transform="translate(2 1.5)"'), path(strip, '#fbfbfc'),
          stroke('M308 374 L343.5 362.5', '#3a3c40', 3), stroke('M309.5 377.5 L344.5 366', '#c6c8cc', 1)]
    # star gear under the spindle
    cx, cy = SPINDLES[0]
    star = []
    for i in range(6):
        for da, r in ((-9, 34), (0, 41), (9, 34), (20, 32.5), (30, 33.5), (40, 32.5)):
            a = math.radians(i * 60 + da)
            star.append((round(cx + r * math.cos(a), 1), round(cy + r * math.sin(a), 1)))
    s.append(poly(star, '#54555a', stroke='#46474c', sw=1))
    for a0, color, op in ((-60, '#6f7075', 0.6), (120, '#46474b', 0.6), (180, '#727378', 0.75),
                          (-1, '#75767b', 0.75)):
        pts = [(cx, cy)] + [(round(cx + 34 * math.cos(math.radians(a0 + t)), 1),
                             round(cy + 34 * math.sin(math.radians(a0 + t)), 1)) for t in (-30, -10, 10, 30)]
        s.append(poly(pts, color, op=op))
    s.append(circle(cx, cy, 43, stroke='#55565b', sw=1, sop=0.55))
    return s


def right_well():
    cx, cy = SPINDLES[1]
    s = [circle(cx, cy + 0.5, 52.5, '#4a4d54', op=0.25), circle(cx, cy, 50.8, '#4e4f53'),
         circle(cx, cy, 42, '#3f4043', stroke='#222326', sw=2), circle(cx, cy, 35, '#353639')]
    star = []
    for i in range(6):
        for da, r in ((-12, 35), (0, 41), (12, 35)):
            a = math.radians(i * 60 + da)
            star.append((round(cx + r * math.cos(a), 1), round(cy + r * math.sin(a), 1)))
    s.append(poly(star, '#38393c', stroke='#29292c', sw=1))
    s += [circle(cx, cy, 31, '#333437'),
          stroke(f'M{cx - 47} {cy + 8} A48 48 0 0 0 {cx + 47} {cy + 8}', '#6a6c71', 1.2, 0.35)]
    return s


def small_parts():
    # slotted idler
    slot = ('M480.5 399 C474 386 479 375 491 372.5 C501 371 508 375 513 383 L529 410 C536 423 531 437 519 440.5 '
            'C509 443 501 438 496 430 Z')
    s = [*soft(slot, '#6a6d73', (6, 3), 0.18), path(slot, '#3b3c40'),
         path('M481 395 C478 384 484 375 494 374.5 C503 374 509 379 513 386 C500 378 486 383 481 395 Z',
              '#1f2023'),
         circle(509, 415, 20.5, '#2e2f32'), circle(507.5, 411.5, 20.5, '#48494d'),
         circle(505.5, 406.5, 20.5, '#3d3e42', stroke='#65676c', sw=1.3, sop=0.9),
         circle(505, 405.5, 14, '#55565a', stroke='#2a2b2e', sw=2), circle(504.5, 405, 9, '#ffffff'),
         stroke('M497 436 C506 444 522 442 529 431', '#77797e', 1.4, 0.8, 'round')]
    # bean-shaped opening with the pinion
    bean = ('M545 477 C545 462 556 452 566 452 C574 451 579 447 586 442 C598 434 616 439 621 452 '
            'C626 466 617 477 603 484 C594 489 588 495 575 497.5 C560 500 545 492 545 477 Z')
    gear = []
    for i in range(12):
        for da, r in ((-14, 15.5), (0, 23), (14, 15.5)):
            a = math.radians(-92 + i * 30 + da)
            gear.append((round(580.7 + r * math.cos(a), 1), round(470.8 + r * math.sin(a), 1)))
    s += [*soft(bean, '#6a6d73', (6, 3), 0.18), path(bean, '#505155'),
          poly(gear, '#d6d7da', stroke='#3b3c40', sw=0.8),
          circle(580.7, 470.8, 12.4, '#ffffff', stroke='#9b9da2', sw=1.4)]
    # washer
    s += [circle(485.5, 522.5, 24.5, '#8d9095', op=0.3), circle(485.5, 522.5, 23, '#7d7f84'),
          circle(485.5, 522.5, 15.2, '#d5d6d9', stroke='#6a6c71', sw=1),
          circle(485.7, 522.8, 8.6, '#ffffff', stroke='#85878c', sw=1.3)]
    return s


def latch():
    body = ('M515.5 732 Q515.5 722.3 525 722.3 H579 Q588.3 722.3 588.3 732 V782 Q588.3 783.5 586 783.5 '
            'H518 Q515.5 783.5 515.5 782 Z')
    return [*soft(body, '#85888e', (4,), 0.25), path(body, '#4c4d51'),
            rect(524.5, 747, 54.5, 4, '#2b2c2f'),
            rect(524.5, 751, 54.5, 13, '#dcdde0'), rect(524.5, 764, 54.5, 7, '#67686c'),
            rect(524.5, 771, 54.5, 11.5, '#8b8d91'), stroke('M524.5 770.5 H579', '#55565a', 1.4),
            stroke('M516 708.5 H588', '#6b6d72', 2.2, 0.9, 'round')]


def floor():
    """The ledge along the bottom of the well."""
    s = [rect(33, 776.5, 1038, 17, '#dddee1'),
         stroke('M34 776 H1070', '#9b9da2', 3.2, 0.75), stroke('M34 779 H1070', '#ffffff', 1.4, 0.35),
         stroke('M19 794 H1085', '#ffffff', 1.4, 0.55)]
    for x, w in ((220.5, 11.5), (871.5, 11.5)):
        s += [rect(x - 1.5, 756, w + 3, 22, '#7d8086', 2, op=0.25),
              rect(x, 754.5, w, 23, '#e6e7e9', 2, stroke='#a9abb0', sw=1),
              stroke(f'M{x + w - 1} 757 V776', '#9a9ca1', 1.6, 0.7)]
    return s


def side_upper_left():
    """Traced at crop (0, 270) x4."""
    bracket = 'M132 768 H320 Q342 770 342 792 V1090 H132 Z'
    return zoom(0, 270, 4, [
        path(bracket, '#d4d5d8', stroke='#8a8d93', sw=4, sop=0.8),
        stroke('M136 774 H318 Q336 776 336 794', '#ffffff', 4, 0.8),
        rect(213, 872, 84, 210, 'url(#cp13_white)', stroke='#85888e', sw=4),
        path('M215 945 L296 1000 V1045 H215 Z', 'url(#cp13_cavity)'),
        path('M215 960 L296 1012', '#000000', stroke='#c8cacd', sw=8),
        rect(241, 945, 30, 80, 'url(#cp13_post)', rx=15), circle(256, 972, 8, '#ffffff'),
        stroke('M136 0 V765', '#eff0f2', 10, 0.5)])


def side_upper_right():
    """Traced at crop (730, 270) x4."""
    bracket = 'M1135 790 Q1138 755 1175 750 H1365 V1090 H1135 Z'
    return zoom(730, 270, 4, [
        path(bracket, '#d9dadd', stroke='#8a8d93', sw=4, sop=0.8),
        stroke('M1155 1085 V800 Q1158 776 1185 774 H1355', '#ffffff', 4, 0.8),
        rect(1201, 822, 78, 260, '#222326', stroke='#8a8d93', sw=4, sop=0.8),
        rect(1224, 945, 30, 125, 'url(#cp13_post)', rx=15), circle(1238, 968, 7, '#ffffff'),
        rect(1201, 1045, 78, 40, '#dfe0e3')])


def side_lower_left():
    """Traced at crop (0, 540) x4."""
    s = [  # cavity with the spring pin
        rect(136, 0, 170, 500, 'url(#cp13_cavity)'), rect(136, 0, 62, 130, '#d4d5d8'),
        path('M215 0 H296 V128 H255 L240 80 L215 75 Z', '#c4c6c9'),
        path('M222 40 L252 70 L248 150 L205 160 L212 120 L235 110 Z', 'url(#cp13_metal)', stroke='#1c1d20', sw=5),
        stroke('M215 130 Q185 170 192 262', '#c3c5c9', 12, 0.9, 'round'),
        stroke('M238 25 L240 135', '#ffffff', 7, 0.8, 'round'),
        # clear slider with its ridges
        rect(155, 265, 115, 240, '#c3c6ca', rx=6, op=0.4, stroke='#e9ebee', sw=5),
        *[stroke(f'M196 {y} H268', '#eef0f2', 14, 0.8) for y in (298, 338, 374)],
        *[stroke(f'M198 {y} H268', '#55575c', 5, 0.8) for y in (312, 352, 388)],
        rect(158, 280, 32, 225, '#eeeff1', stroke='#6a6d73', sw=4),
        path('M200 425 H268 Q288 425 288 404 V370', stroke='#6a6d73', sw=24, cap='round'),
        path('M200 425 H268 Q288 425 288 404 V370', stroke='#e9eaed', sw=13, cap='round'),
        circle(205, 425, 18, '#f4f4f6', stroke='#6a6d73', sw=4),
        # dark corner behind the moulding
        path('M72 690 H135 V1010 H110 Q74 1006 72 975 Z', '#5a5b5f'),
        path('M72 700 V975 Q74 1008 112 1012', stroke='#232427', sw=12),
    ]
    body = ('M132 505 H305 V488 H360 V925 Q362 960 398 962 H600 V1012 H150 Q133 1010 133 990 V878 '
            'H133 V700 H78 V665 H132 Z')
    s += [path(body, '#dcdde0', stroke='#85888e', sw=4, sop=0.8),
          stroke('M325 500 V925 Q328 948 352 952', '#ffffff', 5, 0.75),
          stroke('M136 511 H300', '#ffffff', 5, 0.8),
          # latch window
          rect(130, 583, 140, 292, '#bfc0c4', stroke='#85888e', sw=4),
          path('M135 668 L268 690 V873 H156 V760 L135 700 Z', 'url(#cp13_cavity)'),
          path('M152 708 L262 686 L268 782 L158 800 Z', '#e4e6e9', stroke='#3a3c40', sw=5),
          stroke('M165 735 L262 718 M166 766 L264 754', '#55575c', 10, 0.85),
          stroke('M170 750 L262 736', '#ffffff', 10, 0.9), circle(190, 745, 15, '#2c2d30'),
          rect(185, 925, 63, 48, '#b7b9bd', rx=17, stroke='#85888e', sw=4),
          rect(202, 945, 40, 16, '#999ca1', rx=7),
          rect(72, 0, 63, 690, '#dcdde0'), stroke('M135 0 V500 M135 520 V690', '#85888e', 4, 0.8),
          stroke('M78 0 V665', '#ffffff', 5, 0.7)]
    return zoom(0, 540, 4, s)


def side_lower_right():
    """Traced at crop (730, 540) x4."""
    s = [rect(1190, 0, 175, 500, 'url(#cp13_cavity)'), rect(1290, 0, 75, 128, '#d6d7da'),
         rect(1190, 0, 65, 36, '#d6d7da'),
         path('M1232 30 L1278 40 L1288 150 L1250 145 Z', 'url(#cp13_metal)', stroke='#1c1d20', sw=5),
         stroke('M1298 140 Q1310 190 1302 262', '#c3c5c9', 11, 0.9, 'round'),
         stroke('M1236 20 L1262 130', '#ffffff', 7, 0.75, 'round'),
         rect(1228, 265, 115, 240, '#c3c6ca', rx=6, op=0.4, stroke='#e9ebee', sw=5),
         *[stroke(f'M1230 {y} H1298', '#eef0f2', 14, 0.8) for y in (290, 330, 366)],
         *[stroke(f'M1230 {y} H1296', '#55575c', 5, 0.8) for y in (305, 345, 381)],
         rect(1306, 280, 34, 225, '#eeeff1', stroke='#6a6d73', sw=4),
         path('M1292 425 H1225 Q1198 422 1198 396 V370', stroke='#6a6d73', sw=24, cap='round'),
         path('M1292 425 H1225 Q1198 422 1198 396 V370', stroke='#e9eaed', sw=13, cap='round'),
         circle(1294, 425, 18, '#f4f4f6', stroke='#6a6d73', sw=4),
         path('M1360 690 H1424 V975 Q1420 1008 1384 1012 H1355 Z', '#5a5b5f'),
         path('M1421 690 V975 Q1418 1008 1382 1012', stroke='#232427', sw=12)]
    body = ('M1135 497 H1228 V505 H1368 V690 H1420 V725 H1362 V985 Q1360 1010 1335 1010 H900 V962 H1118 '
            'Q1136 958 1136 925 Z')
    s += [path(body, '#dcdde0', stroke='#85888e', sw=4, sop=0.8),
          stroke('M1170 505 V925 Q1168 948 1142 952', '#ffffff', 5, 0.75),
          rect(1228, 583, 140, 295, '#bfc0c4', stroke='#85888e', sw=4),
          path('M1228 668 L1362 672 V873 H1228 Z', 'url(#cp13_cavity)'),
          path('M1230 688 L1338 706 L1342 792 L1232 782 Z', '#e4e6e9', stroke='#3a3c40', sw=5),
          stroke('M1236 728 L1336 744 M1236 762 L1336 772', '#55575c', 10, 0.85),
          stroke('M1236 746 L1334 758', '#ffffff', 10, 0.9), circle(1280, 740, 15, '#2c2d30'),
          rect(1246, 928, 62, 47, '#b7b9bd', rx=17, stroke='#85888e', sw=4),
          rect(1262, 946, 40, 16, '#999ca1', rx=7),
          rect(1366, 0, 58, 690, '#dcdde0'), stroke('M1366 0 V690', '#85888e', 4, 0.8),
          stroke('M1418 0 V665', '#ffffff', 5, 0.7)]
    return zoom(730, 540, 4, s)


# ---------------------------------------------------------------- the clear lid
def rib(d, op=0.6, dx=0, dy=2.2):
    return [stroke(d, '#62666d', 1.6, op * 0.8, 'round'),
            path(d, stroke='#ffffff', sw=1.5, sop=round(0.2 + op * 0.55, 2), cap='round',
                 extra=f'transform="translate({dx} {dy})"')]


def lid():
    s = [  # haze between the double walls
        rect(100, 350, 898, 7, '#ffffff', op=0.12), rect(106, 708, 892, 9, '#ffffff', op=0.1),
        rect(990, 360, 8, 345, '#ffffff', op=0.18), rect(107, 372, 8, 336, '#ffffff', op=0.25)]
    # horizontal ribs with rounded junctions into the uprights
    s += rib('M115.5 272 V333 Q116 349 133 349.5 H973 Q989 349 990 332 V268', 0.55, dy=-2)
    s += rib('M115.5 750 V375 Q116 357.5 134 357 H973 Q991 357.5 992 375 V712', 0.55, dx=2.2, dy=0)
    s += rib('M106.5 268 V752', 0.45, dx=2, dy=0)
    s += rib('M998 262 V712', 0.28, dx=-2, dy=0)
    s += rib('M68 256 V378 L76 394 V462', 0.5, dx=2.4, dy=0) + rib('M77 262 V372 L85 390 V455', 0.3, dx=2, dy=0)
    s += rib('M1035.5 258 V377 L1021 395 V455 Q1020 461 1012 463', 0.5, dx=-2.4, dy=0)
    s += rib('M1026 265 V370 L1015 390 V452', 0.3, dx=-2, dy=0)
    # bottom ledge of the lid
    s += rib('M108 707.5 H996', 0.5) + rib('M122 717 H982', 0.28)
    # clear bosses and the big circles over the lower screws
    for x, y, r in ((88.5, 489, 13.2), (88.7, 580, 13.6), (1015, 489, 13.2), (1015.5, 580, 13.4)):
        s += [circle(x, y, r, '#ffffff', fop=0.16, stroke='#5f636a', sw=1.2, sop=0.4),
              stroke(f'M{x - r + 2} {y + 5} A{r} {r} 0 0 0 {x + r - 2} {y + 5}', '#ffffff', 1.4, 0.8)]
    for x in (110, 994):
        s += [circle(x, 754.5, 28.3, '#ffffff', fop=0.05, stroke='#63676e', sw=1.3, sop=0.5),
              circle(x, 754.5, 26.5, stroke='#ffffff', sw=1.1, sop=0.6)]
    # glints on the rib corners
    for d in ('M119 341 Q122 348 131 349', 'M975 349.5 Q987 348 989.5 337', 'M119 367 Q122 358.5 132 357.5',
              'M977 358 Q989 361 991.5 372'):
        s.append(stroke(d, '#ffffff', 1.8, 0.8, 'round'))
    return s


def grain():
    s = []
    for color, count, op in (('#ffffff', 2600, 0.16), ('#3a3d43', 2600, 0.055)):
        d = ''.join(f'M{rng.uniform(36, 1068):.0f} {rng.uniform(137, 772):.0f}h1' for _ in range(count))
        s.append(stroke(d, color, 1.2, op))
    return s


def glare():
    """The lid's reflection: a veil that stops on one hard diagonal."""
    return group([path('M0 0 H645 L489.3 351.5 H0 Z', 'url(#cp13_glare)'),
                  path('M0 351.5 H489.3 L286 811 H0 Z', 'url(#cp13_glare_low)'),
                  stroke('M645 0 L489.3 351.5', '#ffffff', 1.4, 0.18),
                  stroke('M489.3 351.5 L286 811', '#ffffff', 1.4, 0.1)], clip='cp13_body')


def body():
    s = frame() + well() + grain()
    s += window() + panel() + notch() + [glyphs()]
    s += disc() + lever() + right_well() + small_parts() + latch() + floor()
    s += corners() + [side_upper_left(), side_upper_right(), side_lower_left(), side_lower_right()]
    s += silver_screw(113, 722) + silver_screw(990, 722.5)
    s += lid() + [glare()]
    return svg(defs(), s, view=f'0 0 {W} {H}')


# ---------------------------------------------------------------- spindle
def spindle():
    """Turns in the app: every shade here is the same all the way round or turns with its spline."""
    d = (rad('cp13_sp_body', [(0, '#1b1c1f', 1), (0.8, '#28292d', 1), (1, '#3a3c41', 1)])
         + rad('cp13_sp_collar', [(0, '#eceef0', 1), (0.75, '#dfe0e4', 1), (1, '#c3c5ca', 1)])
         + rad('cp13_sp_pin', [(0, '#ffffff', 1), (0.65, '#f6f7f8', 1), (1, '#c9cbd0', 1)]))
    s = []
    half = math.degrees(math.asin(15 / 100))  # splines 30 wide, tips on the 100 circle
    tip = (100 * math.cos(math.radians(half)), 100 * math.sin(math.radians(half)))
    spline = (f'M50 -19 L{tip[0] - 6:.2f} -15.6 Q{tip[0] - 0.6:.2f} -15.4 {tip[0]:.2f} {-tip[1]:.2f} '
              f'A100 100 0 0 1 {tip[0]:.2f} {tip[1]:.2f} Q{tip[0] - 0.6:.2f} 15.4 {tip[0] - 6:.2f} 15.6 L50 19 Z')
    for a in (-90, 30, 150):
        s.append(group([path(spline, '#46484d', stroke='#17181a', sw=2.5),
                        stroke('M62 -12 L93 -10.5 V10.5 L62 12', '#85888f', 4, 0.9)],
                       f'translate(100 100) rotate({a})'))
    s += [circle(100, 100, 72, 'url(#cp13_sp_body)', stroke='#141517', sw=2),
          circle(100, 100, 68, stroke='#6c6f75', sw=2, sop=0.55),
          circle(100, 100, 61, '#141518'),
          circle(100, 100, 55.5, 'url(#cp13_sp_collar)'),
          circle(100, 100, 27.5, '#74767c'), circle(100, 100, 23, 'url(#cp13_sp_pin)')]
    return svg(d, s, view='0 0 200 200')


def inner(doc):
    return doc[doc.index('>') + 1:doc.rindex('</svg>')]


def main():
    out = os.path.join(ROOT, 'assets', 'cassette', 'players', 'cp13')
    tmp = os.path.join(ROOT, '.tmp', 'players', 'cp13')
    os.makedirs(out, exist_ok=True)
    os.makedirs(tmp, exist_ok=True)
    layers = {'body': body(), 'spindle': spindle()}
    for name, doc in layers.items():
        with open(os.path.join(out, f'{name}.svg'), 'w') as f:
            f.write(doc + '\n')
    spindles = [group([inner(layers['spindle'])],
                      f'translate({x - SPINDLE_R} {y - SPINDLE_R}) scale({SPINDLE_R / 100})')
                for x, y in SPINDLES]
    with open(os.path.join(tmp, 'preview.svg'), 'w') as f:
        f.write(svg('', [inner(layers['body']), *spindles], view=f'0 0 {W} {H}'))
    print({name: len(doc) for name, doc in layers.items()})


if __name__ == '__main__':
    main()
