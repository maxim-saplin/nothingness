# /// script
# dependencies = ["fonttools"]
# ///
"""The transparent yellow TOMASHI player drawn behind the cassette.

The art is 1095x777 cassette units. Writes the body, the rotating drive spindle,
the white lid print the app draws over the cassette, and
.tmp/players/tomashi/preview.svg. To check against the photo:
    uv run tool/cassette/compare_skin.py --svg .tmp/players/tomashi/preview.svg \
        --ref .tmp/refs/new/tomashi.png --out .tmp/players/tomashi/compare
"""
import math
import os
import random
import re

from art import ROOT, arc, circle, fitted_text, grain, group, line, path, rect, sliver, svg
from svg_util import lin, rad

W, H = 1095, 777
SPINDLES = ((349, 473), (739, 473))
SPINDLE_R = 31
# the shell: 36 radius on the left, 48 on the right, the lid proud of it by the hinge
OUTLINE = ('M36 0 H1042 C1070 0 1090 20 1090 48 V96 Q1095 104 1095 124 V236 Q1095 250 1091 258 '
           'L1089 360 V729 C1089 756 1068 777 1040 777 H37 C17 777 0 760 0 740 V36 C0 16 16 0 36 0 Z')


# ---------------------------------------------------------------- helpers
def poly(points):
    return 'M' + ' L'.join(f'{x} {y}' for x, y in (p.split(',') for p in points.split())) + ' Z'


def patch(points, color, op=1.0):
    """A part seen through the shell: flat colour with a slightly soft edge."""
    d = poly(points)
    return path(d, color, stroke=color, sw=2.2, sop=round(op * 0.4, 2), fop=op)


def box(x0, y0, x1, y1, color, op=1.0, r=0):
    return rect(x0, y0, x1 - x0, y1 - y0, color, r, op=op)


def ring(cx, cy, r, color, sw, op=1.0):
    return circle(cx, cy, r, stroke=color, sw=sw, sop=op)


def screw(cx, cy, r, angle=0, face='#e6cf3a', dim=1.0):
    """A pale screw head in a ring, as it glows through the yellow plastic."""
    s = [circle(cx, cy, r + 5, '#6b5410', op=0.45 * dim), ring(cx, cy, r + 5, '#ecd640', 2.4, 0.75 * dim),
         circle(cx, cy, r, face, op=dim), ring(cx, cy, r, '#7a6012', 1.6, 0.8),
         path(arc(cx, cy, r - 2, 180, 300), stroke='#fbf0a0', sw=2, sop=0.85, cap='round')]
    for a in range(angle, angle + 360, 90):
        x, y = cx + r * 0.52 * math.cos(math.radians(a)), cy + r * 0.52 * math.sin(math.radians(a))
        s.append(rect(round(x - r * 0.15, 1), round(y - r * 0.15, 1), round(r * 0.3, 1), round(r * 0.3, 1),
                      '#7c620e', 1, op=0.9 * dim))
    s.append(circle(cx, cy, r * 0.2, '#f9ee80', op=dim))
    return s


def eyelet(cx, cy, r):
    return [circle(cx, cy, r + 1.5, '#6d5a1c', op=0.6), circle(cx, cy, r, '#edd846'),
            ring(cx, cy, r * 0.6, '#a98f1e', 1.8, 0.8), circle(cx + 1, cy + 1, r * 0.48, '#dcc955')]


# ---------------------------------------------------------------- definitions
def defs():
    return (
        f'<clipPath id="tomashi_body"><path d="{OUTLINE}"/></clipPath>'
        + '<clipPath id="tomashi_knurl"><path d="M101 108 V80 Q102 52 130 50 L233 49 L246 45 H286 L292 49 H962 '
          'Q981 52 982 72 V108 Z"/></clipPath>'
        + lin('tomashi_shell', [(0, '#e9c208', 1), (0.18, '#edd01c', 1), (0.55, '#e4cd38', 1),
                                (0.86, '#dcbc22', 1), (1, '#d39a0e', 1)])
        + lin('tomashi_rim', [(0, '#d58c06', 1), (0.25, '#ca8006', 1), (0.55, '#ac6004', 1),
                              (0.8, '#b87208', 1), (1, '#8a5c06', 1)])
        + lin('tomashi_foot', [(0, '#e3bb1c', 0), (0.35, '#dc9a08', 0.9), (0.6, '#c9a022', 1),
                               (0.78, '#b4630b', 1), (1, '#98600a', 1)])
        + lin('tomashi_edge_l', [(0, '#d8d3a6', 1), (0.35, '#efe9c4', 1), (0.7, '#d6c562', 0.8),
                                 (1, '#d8bc20', 0)], 0, 0, 1, 0)
        + lin('tomashi_edge_r', [(0, '#a88510', 0), (0.35, '#cfc078', 0.9), (0.65, '#e9e8d2', 1),
                                 (1, '#cfcdb8', 1)], 0, 0, 1, 0)
        + lin('tomashi_door', [(0, '#95803c', 1), (0.2, '#827140', 1), (0.65, '#836d3b', 1), (1, '#897236', 1)])
        + lin('tomashi_disc', [(0, '#e8df8c', 1), (0.25, '#f0e9a6', 1), (0.6, '#e4d468', 1), (1, '#dfd38e', 1)],
              0, 0, 1, 0)
        + lin('tomashi_gear', [(0, '#f6dc2c', 1), (0.45, '#e5ca35', 1), (1, '#cdb645', 1)], 0, 0, 0.8, 1)
        + rad('tomashi_well', [(0, '#1f1e1c', 1), (0.62, '#2c2a23', 1), (0.82, '#37332a', 1),
                               (0.92, '#4a432b', 0.96), (1, '#665628', 0.85)])
        + rad('tomashi_boss', [(0, '#c8861a', 1), (0.6, '#d79312', 1), (1, '#e7ac14', 1)])
        + rad('tomashi_glow', [(0, '#fff6a0', 0.5), (1, '#fff6a0', 0)])
    )


# ---------------------------------------------------------------- shell and interior
def shell():
    return [
        rect(0, 0, W, H, 'url(#tomashi_shell)'),
        # upper housing behind the grip
        box(20, 24, 99, 110, '#e8ca08', 0.5), box(66, 110, 100, 180, '#e2cc30'),
        box(98, 110, 148, 176, '#e6d044'),
    ]


def interior():
    """Chassis, board and mechanism inside the door, all tinted by the plastic."""
    s = [
        patch('72,176 148,176 148,110 984,110 984,640 930,700 115,700 115,528 72,528', 'url(#tomashi_door)'),
        box(72, 176, 99, 330, '#a48a37', 0.9), box(99, 176, 177, 300, '#937b39', 0.8),
        box(148, 110, 375, 136, '#9d853d'),
    ]
    # yellow chassis plates above and behind the label
    s += [
        patch('375,110 490,110 490,136 438,138 438,265 375,265', '#d9b53c', 0.35),
        patch('375,110 490,110 490,137 375,137', '#e4bb3a'),
        patch('438,137 490,137 490,110 530,132 530,110 683,110 683,137 645,137 645,258 600,265 438,265',
              '#d9bc41'),
        patch('693,110 797,110 797,181 850,181 850,288 832,288 832,333 762,333 762,243 720,243 720,137 693,137',
              '#dcbd3e'),
        patch('530,110 683,110 683,137 530,137', '#e0b93a'), patch('693,110 797,110 797,137 693,137', '#e2ba38'),
        path('M492 110 V122 Q494 136 512 137 Q528 136 530 122 V110 Z', '#8c7538'),
        box(682, 110, 693, 137, '#857038'),
        patch('797,137 870,137 866,181 797,181', '#7e6d3e'), box(832, 181, 850, 252, '#c6a93c'),
    ]
    # the shaded trapezoid and the dark slot under the label
    s += [
        patch('168,135 438,137 438,265 213,265', '#716544'),
        patch('213,265 555,265 561,287 597,287 597,310 227,310', '#574f3b'),
        patch('438,188 547,188 556,265 438,265', '#776940', 0.35),
        patch('645,137 720,137 720,242 762,242 762,257 645,257', '#7e6f42'),
        patch('645,265 762,265 762,310 645,310', '#56503b'),
        path('M177 632 V276 Q177 267 186 267 H214', stroke='#5d5030', sw=2.4, sop=0.55),
        path('M178 632 V276 Q178 268 186 268 H214', stroke='#b7a04e', sw=1.2, sop=0.35,
             extra='transform="translate(2 1)"'),
        # the chassis stem reaching down between the wheels
        patch('555,265 645,265 645,378 603,378 597,368 597,287 561,287', '#d2bd48'),
        box(598, 312, 645, 372, '#dbbd38'), box(762, 265, 832, 332, '#d6c24c'), box(762, 312, 832, 333, '#dabe38'),
        patch('832,288 850,300 850,392 832,386', '#b99c3a'),
        patch('850,392 866,330 866,520 850,520', '#6f5d36', 0.7),
    ]
    # holes and screw shadows in the plates
    s += [circle(323, 188, 9, '#c7ac3e'), ring(323, 188, 10, '#6a5a32', 1.4, 0.5),
          circle(412, 207, 12, '#574c2e', op=0.75), circle(415, 205, 7, '#84723c', op=0.8),
          circle(669, 206, 12, '#574c2e', op=0.75), circle(666, 204, 7, '#7d6d3c', op=0.8),
          circle(220, 122, 10, '#b59a3c', op=0.7)]
    # lower plates
    s += [
        box(115, 528, 177, 628, '#c9b234', 0.75), box(115, 626, 177, 700, '#d0ae2a', 0.4),
        box(177, 530, 850, 586, '#806b3a', 0.55),
        box(177, 584, 452, 614, '#d6c84a'), box(452, 586, 700, 614, '#93793a'),
        box(177, 613, 810, 632, '#856f37', 0.85, 6), path('M196 612 H640', stroke='#5e5130', sw=1.4, sop=0.35),
        box(115, 626, 745, 700, '#c1a73f', 0.65), box(452, 632, 723, 700, '#bda443'),
        box(810, 596, 893, 633, '#7b6838'), box(810, 632, 945, 742, '#917a38'),
        box(723, 637, 810, 744, '#dccc42'), box(738, 624, 752, 642, '#d9c545', 1, 2),
        box(723, 664, 733, 702, '#766334'), box(731, 674, 758, 682, '#766334'),
        box(115, 700, 723, 727, '#ceaa3c', 0.8), box(810, 700, 945, 727, '#a38440', 0.9),
        box(945, 673, 1030, 742, '#efd534'), box(990, 690, 1007, 700, '#d9901a', 0.7),
        rect(729, 708, 43, 44, '#f2c01c', 12, op=0.8, stroke='#eea90c', sw=4),
        rect(739, 718, 22, 24, '#dcc23c', 6),
        box(934, 718, 945, 744, '#f3e469', 0.8),
    ]
    return s


def flywheel():
    """The big pale wheel at the left, notched by the chassis wall."""
    d = ('M71 332 C88 315 109 307 132 307 C194 307 243 357 243 418 C243 479 194 529 132 529 '
         'C112 529 92 524 78 515 L68 508 V508 C38 487 21 455 21 418 C21 390 32 366 52 345 L62 338 Z')
    return [
        path(d, stroke='#b1951f', sw=9, sop=0.8), path(d, 'url(#tomashi_disc)'),
        path(arc(132, 418, 112, 250, 360), stroke='#6d5a22', sw=1.6, sop=0.65),
        path(arc(132, 418, 110, 95, 215), stroke='#98801e', sw=3, sop=0.6),
        # tinted strips of the walls above it
        box(100, 310, 133, 528, '#f4eeb0', 0.4), box(134, 310, 178, 528, '#e2cc3c', 0.4),
        box(40, 360, 55, 490, '#d9c84a', 0.35),
        circle(132, 422, 19, '#efdb3e'), ring(132, 422, 19.5, '#d9c43a', 2, 0.6),
    ]


def gears():
    s = []
    # upper idler, flattened at its lower left
    d = ('M497 329 C533 329 562 358 562 394 C562 430 533 459 497 459 C477 459 459 450 447 436 L433 416 '
         'C431 410 432 402 432 394 C432 358 461 329 497 329 Z')
    s += [circle(500, 400, 69, '#6a5830', op=0.18), path(d, '#b59a3b'), path(d, stroke='#cbb046', sw=1.4, sop=0.7),
          box(452, 337, 530, 367, '#c9ab38', 0.35)]
    s += [path('M482 378 Q496 372 508 382 L524 402 Q532 420 518 426 Q504 430 496 416 L482 400 Q474 388 482 378 Z',
               '#9c883c', fop=0.75), circle(495, 393, 15, '#c3ad48')]
    rng = random.Random(495)
    for color in ('#ecd66a', '#8d7a30'):
        d = ''
        for _ in range(70):
            a, r = rng.uniform(0, 6.283), 14 * math.sqrt(rng.random())
            d += f'M{495 + r * math.cos(a):.1f} {393 + r * math.sin(a):.1f}h1'
        s.append(path(d, stroke=color, sw=1, sop=0.6))
    # lower idler
    d = ('M479 474 C503 474 521 493 521 516 C521 539 503 558 479 558 C463 558 450 550 443 538 L438 529 '
         'L447 504 C451 486 462 474 479 474 Z')
    s += [path(d, '#a68f3d'), path(d, stroke='#bfa540', sw=1.2, sop=0.6),
          rect(461, 482, 36, 51, '#8f8040', 15, op=0.85), circle(479, 516, 5.5, '#4a3d24'),
          ring(479, 516, 7, '#bba440', 1.4, 0.6)]
    # the bright wheel in front, with its pale hub
    s += [circle(578, 462, 66, '#5c4c28', op=0.22), circle(571, 452, 59, 'url(#tomashi_gear)'),
          path(arc(571, 452, 58, 150, 280), stroke='#fbe230', sw=2.4, sop=0.8),
          path('M533 478 Q532 455 552 445 Q560 420 582 420 Q606 424 602 446 Q594 466 580 470 '
               'Q575 492 558 495 Q538 498 533 478 Z', '#cbbd68', fop=0.7),
          circle(573, 456, 23, '#b5a244', op=0.5), circle(571, 453, 21, '#d6ca6e'),
          path(arc(571, 453, 21, 170, 300), stroke='#efe59a', sw=2, sop=0.8),
          circle(571, 452, 5.8, '#43362a'), ring(571, 452, 7.4, '#e8da7a', 1.4, 0.7)]
    return s


def wells():
    s = []
    for cx, cy in SPINDLES:
        s += [circle(cx, cy, 52, '#6d5c2c', op=0.4), circle(cx, cy, 49, 'url(#tomashi_well)'),
              path(arc(cx, cy, 43, 140, 235), stroke='#6a5a2a', sw=8, sop=0.4, cap='round'),
              circle(cx, cy, 34, '#383834'), ring(cx, cy, 34, '#1a1917', 2.4, 0.8),
              path(arc(cx, cy, 36, 200, 340), stroke='#6c6a5e', sw=1.4, sop=0.4),
              circle(cx, cy, 30, '#242422')]
    return s


# ---------------------------------------------------------------- circuit board
def board():
    s = [
        patch('850,182 873,110 984,110 984,640 945,640 893,633 850,600', '#9b803d'),
        box(850, 380, 867, 632, '#846d38', 0.9), box(867, 265, 908, 632, '#7c6638'),
        box(908, 200, 984, 640, '#a78c39', 0.6), box(893, 633, 945, 700, '#8d7536'),
        box(946, 400, 984, 632, '#937b38', 0.7),
        line(873, 112, 850, 182, '#6e5c2e', 2, 0.6), line(849, 110, 849, 380, '#b7983a', 2.4, 0.7),
    ]
    gold, dim = '#dcc04a', '#c3a642'

    def outline(x0, y0, x1, y1, op=0.8):
        return rect(x0, y0, x1 - x0, y1 - y0, 'none', 2, stroke=gold, sw=1.3, sop=op)

    def pads(x0, y0, x1, y1):
        if x1 - x0 >= y1 - y0:
            n = (x1 - x0) * 0.28
            return [box(x0, y0, x0 + n, y1, gold, 0.9, 1), box(x1 - n, y0, x1, y1, gold, 0.9, 1)]
        n = (y1 - y0) * 0.28
        return [box(x0, y0, x1, y0 + n, gold, 0.9, 1), box(x0, y1 - n, x1, y1, gold, 0.9, 1)]

    for x0, y0, x1, y1 in ((891, 220, 916, 254), (897, 272, 911, 304), (912, 305, 942, 319),
                           (913, 270, 925, 305), (931, 270, 943, 305), (965, 262, 978, 300),
                           (962, 340, 976, 362), (903, 386, 920, 430), (896, 466, 923, 486),
                           (868, 472, 876, 496), (878, 472, 886, 496), (888, 474, 896, 494),
                           (934, 542, 952, 566), (934, 572, 950, 592), (864, 585, 880, 620),
                           (893, 590, 908, 616), (914, 590, 928, 616), (940, 578, 970, 600),
                           (860, 682, 884, 695), (958, 355, 974, 370), (1000, 395, 1018, 402)):
        s.append(outline(x0, y0, x1, y1))
    for x0, y0, x1, y1 in ((933, 233, 941, 250), (953, 230, 962, 248), (967, 233, 976, 247),
                           (900, 278, 908, 298), (915, 274, 922, 287), (915, 290, 922, 301),
                           (933, 274, 940, 287), (933, 290, 940, 301), (915, 308, 925, 316),
                           (930, 308, 940, 316), (967, 268, 976, 280), (967, 285, 976, 296),
                           (962, 343, 974, 350), (964, 353, 974, 359), (905, 392, 912, 424),
                           (898, 470, 905, 482), (911, 470, 919, 482), (896, 598, 905, 604),
                           (896, 610, 905, 615), (916, 598, 926, 604), (916, 610, 926, 615),
                           (928, 606, 945, 611), (938, 548, 948, 554), (938, 578, 946, 586),
                           (866, 596, 877, 603), (863, 686, 869, 692), (875, 686, 881, 692),
                           (957, 612, 965, 636), (972, 620, 980, 634), (1008, 655, 1016, 668)):
        s += pads(x0, y0, x1, y1)
    s += [rect(930, 222, 21, 30, 'none', 9, stroke=gold, sw=2, sop=0.9),
          rect(955, 222, 24, 30, 'none', 9, stroke=gold, sw=2, sop=0.75),
          ring(897, 553, 9, gold, 3, 0.9), path('M905 545 Q915 540 919 548 Q922 558 910 560', stroke=gold, sw=1.6),
          circle(862, 655, 10, dim, op=0.75), ring(862, 655, 5, '#8a7230', 1.6),
          circle(899, 654, 10, dim, op=0.75), ring(899, 654, 5, '#8a7230', 1.6),
          ring(837, 684, 9, '#57482a', 5, 0.85),
          path('M976 345 V392 H1000 M988 150 V720 M978 520 H996 L1002 528 V600 M966 650 H1020',
               stroke=dim, sw=1.4, sop=0.55)]
    for text, x0, x1, y, cap in (('R16', 898, 918, 631, 8), ('R23', 861, 877, 676, 7), ('R21', 870, 884, 572, 7),
                                 ('D3', 877, 888, 290, 6), ('ZD5', 884, 897, 292, 5), ('X1', 903, 912, 262, 6),
                                 ('C20', 951, 964, 316, 6), ('E10', 1006, 1018, 465, 6), ('SW', 989, 1008, 537, 10),
                                 ('1607Z-1', 968, 1016, 651, 9), ('R+', 995, 1006, 667, 8)):
        s.append(fitted_text(text, 'Arial Bold.ttf', (x0, y), (x1, y), cap, gold, halo=False, op=0.85))
    # rows of tiny parts and silkscreen too fine to read
    rng = random.Random(1607)
    ink = {(gold, 0.8): '', (dim, 0.65): '', ('#5f4e24', 0.5): ''}
    for x0, y0, x1, y1 in ((950, 197, 982, 232), (952, 256, 982, 345), (905, 322, 945, 372),
                           (936, 362, 972, 410), (898, 434, 934, 462), (858, 448, 900, 464),
                           (940, 440, 982, 530), (924, 524, 960, 545), (986, 152, 1008, 238),
                           (984, 300, 1012, 372), (978, 420, 1022, 460), (982, 556, 1024, 640),
                           (850, 690, 935, 698), (962, 640, 984, 668), (910, 194, 925, 214)):
        y = y0
        while y < y1:
            x = x0 + rng.uniform(0, 3)
            while x < x1:
                w = rng.choice((3, 4, 6, 9))
                key = rng.choice(list(ink))
                if rng.random() < 0.6:
                    ink[key] += f'M{x:.1f} {y:.1f}h1.6v4.6h-1.6zM{x + w - 1.6:.1f} {y:.1f}h1.6v4.6h-1.6z'
                else:
                    ink[key] += f'M{x:.1f} {y + rng.uniform(0, 3):.1f}h{w}v1.2h-{w}z'
                x += w + rng.uniform(1.6, 4)
            y += rng.uniform(6.4, 9)
    s += [path(d, color, op=op) for (color, op), d in ink.items()]
    return s


def fasteners():
    s = screw(913, 186, 19, 5)
    s.append(ring(913, 186, 29, '#e8d34a', 3, 0.7))
    s += screw(48, 242, 13, 20, '#d9c86a', 0.9)
    s += screw(113, 575, 15, 12, '#dcc64c', 0.85)
    s.append(ring(108, 575, 24, '#b89a14', 1.6, 0.5))
    s += screw(963, 712, 16, 30, '#e8d456')
    s += eyelet(105, 256, 14) + eyelet(205, 564, 14) + eyelet(746, 606, 10.5)
    return s


# ---------------------------------------------------------------- side walls
def left_wall():
    s = [
        box(20, 110, 48, 760, '#ecd52c', 0.45),
        # wall of the cassette bay
        patch('56,153 70,153 72,300 66,335 56,345', '#9a780c', 0.95), box(62, 300, 72, 335, '#b08f10'),
        path('M56 160 V745', stroke='#b6960f', sw=3, sop=0.45),
        path('M57 350 L72 328 L74 355 L90 362 L90 508 L75 512', stroke='#a8911c', sw=1.8, sop=0.7),
        path('M68 175 V330 M73 520 V690', stroke='#f7e866', sw=2.4, sop=0.6),
        line(99, 110, 99, 706, '#6a5a16', 1.6, 0.55), line(102, 110, 102, 704, '#f3e987', 1.4, 0.45),
        path('M14 152 H52 M10 165 H58', stroke='#a8860c', sw=2.6, sop=0.6),
        path('M10 98 L34 112 H60 M30 96 V110', stroke='#a88a10', sw=2, sop=0.6),
    ]
    for x, w, y0, y1, color, op in ((16, 7, 112, 500, '#c39a06', 0.45), (24, 5, 40, 720, '#fbef62', 0.6),
                                     (33, 9, 130, 490, '#d0a808', 0.35), (44, 4, 168, 498, '#fdf080', 0.5),
                                     (79, 6, 112, 300, '#fae766', 0.45), (88, 5, 520, 730, '#b8960c', 0.35),
                                     (20, 14, 30, 108, '#b48a02', 0.3), (42, 6, 40, 108, '#fff07a', 0.55),
                                     (60, 14, 60, 104, '#c79f04', 0.35), (10, 5, 515, 730, '#a87c04', 0.55),
                                     (36, 12, 515, 728, '#f8d916', 0.6), (63, 3, 520, 740, '#8f6c06', 0.6)):
        s.append(rect(x, y0, w, y1 - y0, color, 2, op=op))
    # latch ledge and the spring parts below it
    s += [
        path('M4 503 L40 506 L76 515 L76 530', stroke='#8a6c0a', sw=4, sop=0.85),
        path('M4 498 L40 501 L72 509', stroke='#f8ee90', sw=2, sop=0.7),
        box(68, 527, 78, 550, '#7d5c08', 0.85), box(68, 534, 78, 538, '#f0d860'),
        box(22, 520, 38, 600, '#a88a18', 0.45), box(50, 585, 58, 590, '#a07c0c'),
        box(52, 610, 60, 618, '#8f6c08'), box(68, 612, 80, 616, '#a8840e', 0.8),
        box(0, 631, 22, 641, '#7a6020', 0.9), box(29, 631, 60, 642, '#f8e21c'),
        box(40, 645, 56, 657, '#8a6608'), path('M2 662 H50 M8 670 H40', stroke='#7f5c06', sw=3, sop=0.6),
        box(76, 653, 102, 661, '#6e5c28'), box(102, 620, 112, 692, '#8e7422', 0.65, 2),
        box(44, 672, 58, 690, '#8a5c04'), box(52, 674, 68, 705, '#6c4204', 0.9),
        box(0, 688, 52, 704, '#8c6408', 0.75), path('M60 705 L64 745 H80', stroke='#b07c08', sw=5, sop=0.65),
        path('M80 730 V718 H100 M80 730 V752', stroke='#a58510', sw=1.6, sop=0.8),
    ]
    return s


def right_wall():
    s = [
        box(984, 110, 1036, 673, '#84702c', 0.72),
        box(1033, 118, 1060, 482, '#4f3a08', 0.92), box(1060, 118, 1068, 690, '#b39a34', 0.8),
        box(1023, 118, 1033, 482, '#806612', 0.75),
        box(1037, 130, 1043, 470, '#2f2304', 0.55), box(1050, 140, 1055, 470, '#8a6c10', 0.6),
        patch('1016,196 1048,196 1048,214 1036,224 1030,234 1016,234', '#e8c931', 0.95),
        patch('1026,340 1036,328 1062,330 1060,346 1030,348', '#e6c62c', 0.95),
        box(1032, 478, 1064, 560, '#e5d348'), box(1028, 556, 1062, 628, '#d98b06'),
        box(1042, 560, 1060, 625, '#b06204', 0.7), box(1033, 558, 1038, 626, '#f8c232', 0.75), box(1030, 630, 1062, 742, '#c08c0c'),
        box(1040, 300, 1050, 318, '#d0a916', 0.9), box(1030, 480, 1040, 550, '#f4e672', 0.8),
        path('M1013 236 V580 L1006 590 V660', stroke='#c7ad3c', sw=2, sop=0.8),
    ]
    # slots through the wall
    for x0, x1, y in ((1034, 1076, 210), (1030, 1089, 548), (1040, 1082, 632)):
        s += [box(x0, y - 4, x1, y + 4, '#241a04', 0.92, 3), line(x0, y + 7, x1, y + 7, '#f4df6a', 1.8, 0.6)]
    s += [path('M1030 648 H1068 M1030 658 H1078 M1030 672 H1066 M1030 695 H1074 M1030 708 H1060',
               stroke='#5a3c04', sw=4.6, sop=0.7),
          path('M1030 653 H1068 M1034 665 H1078 M1034 701 H1074', stroke='#f8dc50', sw=2.2, sop=0.75)]
    return s


def hinge():
    """The clear clasp standing proud of the right edge."""
    return [
        path('M1044 112 Q1078 116 1082 140 V168', stroke='#6a4e06', sw=2, sop=0.65),
        circle(1077, 132, 4.5, '#4c4420', op=0.7),
        rect(1074, 172, 17, 160, '#efe6a0', 8, op=0.55, stroke='#a98e14', sw=1.6, sop=0.8),
        line(1083, 186, 1083, 316, '#fbf7d4', 3, 0.8),
    ]


# ---------------------------------------------------------------- edges of the shell
def edges():
    s = [
        # clear walls left and right
        box(0, 100, 30, 745, 'url(#tomashi_edge_l)'), box(1055, 100, 1095, 752, 'url(#tomashi_edge_r)'),
        line(3, 110, 3, 735, '#a9a78c', 2.4, 0.8), line(9, 106, 9, 730, '#fbf6d8', 2.6, 0.85),
        line(15, 112, 15, 726, '#a48c28', 1.4, 0.55), line(30, 112, 30, 722, '#f7e970', 2, 0.55),
        line(1069, 110, 1069, 742, '#a08618', 1.6, 0.6), line(1080, 340, 1080, 735, '#fbfbea', 3, 0.9),
        line(1087, 262, 1087, 730, '#aaa894', 2.2, 0.75),
    ]
    # top rim, glittering orange
    s += [box(0, 0, 1095, 22, 'url(#tomashi_rim)'), line(40, 3, 1040, 3, '#f3b416', 2.4, 0.7),
          line(30, 12.5, 1050, 12.5, '#8f4e02', 1.8, 0.5), line(30, 22.5, 1060, 22.5, '#4f3a06', 2.4, 0.7)]
    rng = random.Random(22)
    for color, op in (('#ffd640', 0.6), ('#7c3c00', 0.5)):
        d = ''.join(f'M{rng.uniform(20, 1070):.1f} {rng.triangular(2, 22, 11):.1f}h1.1' for _ in range(800))
        s.append(path(d, stroke=color, sw=1.1, sop=round(op * 0.8, 2)))
    # ledges under the rim
    s += [
        box(232, 22, 300, 31, '#c9a622', 0.7), box(136, 22, 192, 30, '#a8760a', 0.85),
        box(330, 22, 450, 32, '#b5941e'), box(316, 24, 332, 34, '#5a430a', 0.8),
        box(555, 22, 570, 33, '#c8a524'), box(645, 22, 700, 30, '#4e3c0c', 0.8),
        box(780, 24, 800, 34, '#7a5c0a', 0.8), box(850, 24, 980, 34, '#9a7c10', 0.75),
        path('M245 29 H330 M460 28 H540 M860 38 H975 M880 30 H1010', stroke='#e9d452', sw=2, sop=0.75),
        path('M142 38 H192 M232 38 H260 M40 46 H95 M330 31 H650 M848 44 H920', stroke='#5c4606', sw=2.6,
             sop=0.55),
        path('M138 24 V40 H154 V50 H160', stroke='#8a6a08', sw=1.6, sop=0.75),
        path('M20 40 Q24 24 40 22 H100 M100 22 V32 H130', stroke='#fbe560', sw=2.4, sop=0.7),
        path('M933 24 V44 H948 V30', stroke='#f0d850', sw=2, sop=0.8),
    ]
    s += [box(300, 33, 420, 49, '#8a7430', 0.55), box(420, 31, 584, 50, '#75643a', 0.92),
          box(643, 31, 790, 50, '#75643a', 0.92), box(850, 40, 984, 50, '#7c6424', 0.85),
          box(584, 28, 643, 50, '#dcc344', 0.9),
          line(300, 34, 584, 34, '#4a3a0a', 2.4, 0.5), line(643, 34, 980, 34, '#4a3a0a', 2.4, 0.5)]
    # ribbed drive under the top-right corner
    d = ''.join(f'M{x} 26V44' for x in range(986, 1056, 5))
    s += [box(984, 25, 1058, 45, '#a8860c', 0.85), path(d, stroke='#f1d848', sw=2, sop=0.9),
          box(984, 45, 1080, 108, '#6e5608', 0.82)]
    d = ''.join(f'M{x} 48V106' for x in range(1000, 1078, 6))
    s += [path(d, stroke='#d4b028', sw=1.6, sop=0.55), box(1033, 58, 1055, 108, '#2a1e02', 0.85, 4),
          box(1018, 66, 1032, 108, '#5a4204', 0.6),
          path('M1040 14 Q1078 20 1080 60 V100', stroke='#f7e98c', sw=4, sop=0.65),
          path('M1046 2 C1072 6 1088 24 1088 52', stroke='#e9e6cc', sw=5, sop=0.85),
          path('M36 2 C16 4 3 18 2 38', stroke='#a86a04', sw=4, sop=0.85),
          path('M38 9 C24 10 11 22 10 40 V96', stroke='#fbe26a', sw=2.4, sop=0.7)]
    # the foot
    s += [box(0, 742, 1095, 777, 'url(#tomashi_foot)'),
          line(30, 744, 1060, 744, '#fbe552', 3, 0.6), line(70, 752, 1040, 752, '#c07806', 3.4, 0.7),
          line(40, 762, 1050, 762, '#c3b544', 4, 0.85), line(34, 773, 1045, 773, '#8a4a02', 3, 0.6),
          path('M3 720 C4 752 18 772 44 773', stroke='#8f5a04', sw=6, sop=0.75),
          path('M11 718 C12 744 24 763 48 764', stroke='#f4eab0', sw=4, sop=0.7),
          path('M1086 724 C1084 752 1068 770 1042 773', stroke='#e9e6cc', sw=5, sop=0.85),
          path('M1068 718 C1068 740 1056 754 1034 756', stroke='#b07606', sw=4, sop=0.6)]
    # centre latch and the one at the right
    s += [box(505, 730, 579, 777, '#7a5a0a', 0.22),
          path('M515 744 H536 V753 H515 Z M539 746 H568 M546 753 H568', stroke='#5a3c04', sw=2.4, sop=0.85),
          path('M516 749 H534 M548 750 H566', stroke='#fbe468', sw=2.2, sop=0.85),
          box(537, 752, 546, 768, '#231804', 0.85), box(515, 766, 571, 774, '#4a2c02', 0.75),
          path('M488 756 H600', stroke='#6a3c02', sw=2.4, sop=0.55),
          box(1062, 736, 1084, 752, '#b99c3c', 0.7, 2), box(1066, 740, 1082, 745, '#5a3c04', 0.7),
          box(0, 742, 20, 752, '#8a5c04', 0.5)]
    for d, color, sw, op in (('M22 706 C22 734 34 744 60 745', '#fbe875', 3, 0.7),
                             ('M1060 690 C1062 728 1050 742 1020 744', '#8c6404', 3, 0.55),
                             ('M1076 712 C1076 748 1060 763 1030 764', '#fbf4c8', 2.4, 0.8),
                             ('M1056 26 C1072 34 1076 48 1076 70', '#8a5a02', 7, 0.55),
                             ('M18 70 V46 Q20 20 46 18', '#a87402', 3, 0.6),
                             ('M30 100 V52 Q31 32 52 31 H96', '#fdf29a', 2, 0.7)):
        s.append(path(d, stroke=color, sw=sw, sop=op, cap='round'))
    return s


def bosses():
    """The two amber screw posts moulded into the shell."""
    s = []
    for x, cx, cy in ((192, 214, 39), (802, 825, 36)):
        d = (f'M{x} 20 H{x + 45} V46 Q{x + 45} 55 {x + 34} 55 H{x + 11} Q{x} 55 {x} 46 Z')
        s += [path(d, 'url(#tomashi_boss)', fop=0.95), path(d, stroke='#f4c024', sw=1.4, sop=0.7),
              circle(cx, cy, 18, '#5e3e04'), ring(cx, cy, 15, '#8d5e06', 3),
              circle(cx + 1, cy + 1, 11, '#d6a818'), ring(cx + 1, cy + 1, 9, '#f6dc4c', 2, 0.9),
              circle(cx + 1, cy + 2, 6, '#8a6408'),
              path(arc(cx, cy, 16, 190, 280), stroke='#f3c63c', sw=1.8, sop=0.7),
              circle(cx - 2, cy - 5, 3, '#fbeb8a', op=0.9)]
    return s


# ---------------------------------------------------------------- knurled grip
def knurl():
    """Rows of small pyramids: a flat tint of what lies behind, then the facets."""
    s = [box(98, 44, 984, 109, '#d9ba34')]
    # what shows through: light at the left end, then shadows of the parts behind
    s += [box(98, 44, 147, 109, '#dcc93c'), box(147, 62, 355, 109, '#5a4a26', 0.92),
          box(233, 44, 355, 63, '#6a5628', 0.85), box(147, 45, 233, 62, '#c4a83c', 0.7),
          box(291, 45, 984, 62, '#6b5a2e', 0.8)]
    for x0, y0, x1, y1 in ((427, 49, 437, 109), (455, 49, 494, 109), (494, 98, 590, 109), (590, 49, 631, 109),
                           (682, 49, 692, 109), (780, 49, 984, 109)):
        s.append(box(x0, y0, x1, y1, '#65532a', 0.9))
    s += [circle(x, y, r, '#c9a430', op=0.65) for x, y, r in ((860, 82, 11), (914, 94, 10), (957, 86, 13))]
    s.append(box(98, 92, 984, 109, '#e0a416', 0.18))

    facets = {'dark': '', 'mid': '', 'light': ''}
    ridge = ''
    for x in range(96, 985, 7):
        for y in range(45, 109, 7):
            facets['dark'] += f'M{x + 7} {y}v6.4l-5-1.2z'
            facets['mid'] += f'M{x} {y + 7}l3.6-3.6l3.4 3.6z'
            facets['light'] += f'M{x} {y}l3.4 3.4l-3.4 3.6z'
    for c in range(96 + 45, 985 + 109, 7):
        ridge += f'M{c - 45} 45L{c - 109} 109'
    s += [path(facets['dark'], '#241800', op=0.62), path(facets['mid'], '#2c1e00', op=0.36),
          path(facets['light'], '#fff4b0', op=0.3), path(ridge, stroke='#f6e39a', sw=1.4, sop=0.55)]
    return [group(s, clip='tomashi_knurl'),
            path('M101 108 V80 Q102 52 130 50 L233 49 L246 45 H286 L292 49 H962 Q981 52 982 72 V108',
                 stroke='#8a6a0c', sw=1.6, sop=0.55)] + [
        circle(922, 60, 8, '#6e5a16', op=0.7), path(arc(922, 60, 7, 70, 320), stroke='#ecd968', sw=2.6),
        circle(921, 61, 2.6, '#f1e38a'), circle(959, 61, 13, '#6b5612', op=0.75),
        path(arc(959, 61, 10.5, 40, 330), stroke='#efdc66', sw=3.4), circle(961, 58, 4, '#f7eb9a')]


# ---------------------------------------------------------------- door and reflections
def door():
    """Seams of the clear lid, and the tints its layers add."""
    s = [
        # the band along the top of the door
        line(4, 109.5, 1048, 109.5, '#4a3804', 2.6, 0.8), line(8, 113, 1044, 113, '#f6e36a', 1.6, 0.55),
        line(100, 141, 980, 141, '#5f4c14', 1.2, 0.22), box(100, 111, 983, 140, '#d7a91c', 0.08),
    ]
    d = 'M99 110 V690 Q99 728 140 728 H954 Q984 728 984 696 V110'
    s += [path(d, stroke='#4d3c08', sw=1.8, sop=0.6),
          path(d, stroke='#fae975', sw=1.4, sop=0.45, extra='transform="translate(2.4 2)"'),
          path('M984 730 H1024 M100 731 H980', stroke='#fbe95c', sw=1.4, sop=0.4),
          box(115, 658, 945, 727, '#e1b81a', 0.07),
          box(20, 728, 1060, 743, '#edd12c', 0.35)]
    return s


def glare():
    s = ['<ellipse cx="66" cy="66" rx="90" ry="70" fill="url(#tomashi_glow)"/>',
         '<ellipse cx="70" cy="620" rx="70" ry="130" fill="url(#tomashi_glow)" opacity="0.5"/>']
    for x1, y1, x2, y2, w, color, op in ((650, 20, 760, 20, 2.6, '#fff3b0', 0.9), (60, 6, 380, 6, 1.4, '#ffd95a', 0.8),
                                         (880, 5, 1040, 6, 1.6, '#fff0a8', 0.7), (10, 130, 10, 480, 2, '#ffffff', 0.7),
                                         (1082, 360, 1082, 700, 2, '#ffffff', 0.85),
                                         (200, 763, 520, 763, 1.4, '#fff0a0', 0.7),
                                         (620, 763, 980, 763, 1.2, '#fff0a0', 0.6)):
        s.append(sliver(x1, y1, x2, y2, w, color, op))
    for x, y, r in ((712, 20, 4.5), (731, 19, 3), (777, 16, 2.6)):
        s += [circle(x, y, r * 2.6, '#fff2a8', op=0.3), circle(x, y, r, '#fffbe0')]
    return s


def body():
    parts = (shell() + interior() + flywheel() + gears() + wells() + left_wall() + right_wall() + board()
             + fasteners() + edges() + knurl() + door() + hinge() + bosses() + glare())
    rng = random.Random(1095)
    parts += grain(rng, (('#fff2a0', 1500, 4, 1.3, 0.07), ('#2c1c00', 1500, 4, 1.4, 0.08)),
                   x=(4, 1090), bottom=773)
    return tidy(svg(defs(), [group(parts, clip='tomashi_body')], f'0 0 {W} {H}'))


def tidy(doc):
    # glyph outlines and products come out with a dozen decimals each
    return re.sub(r'\d+\.\d{3,}', lambda m: f'{float(m[0]):.2f}', doc)


# ---------------------------------------------------------------- white print on the lid
WHITE = '#faf7ec'


def printed(d, sw, fill='none'):
    """A white line of print with the faint shadow it casts into the clear lid."""
    stroke = WHITE if sw else None
    return [path(d, fill if fill == 'none' else '#3a2c06', stroke='#3a2c06' if sw else None, sw=sw + 1.6,
                 op=0.16, extra='transform="translate(0.6 1)"'),
            path(d, fill, stroke=stroke, sw=sw, cap='round' if sw else None)]


def wordmark():
    d = ('M417 198.4 H451.6 V205.8 H439 V224.4 H428.5 V205.8 H417 Z '
         # O, with its counter wound the other way
         'M461 198.4 H486.5 Q490 198.4 490 202 V221 Q490 224.4 486.5 224.4 H461 Q457.6 224.4 457.6 221 V202 '
         'Q457.6 198.4 461 198.4 Z M466.4 205.6 V217 H481 V205.6 Z '
         'M495.6 198.4 H505.5 L516 212 L526.4 198.4 H536 V224.4 H527.5 V209.5 L519 220 H513 L504.3 209.5 V224.4 '
         'H495.6 Z '
         'M542 224.4 L554 198.4 H571.6 L583.2 224.4 H574.2 L565.8 206.2 H559.4 L554.6 216.8 H565.6 V224.4 Z '
         'M595 198.4 H620.6 V204.6 H598.4 V208 H617 Q621.4 208 621.4 212 V220.4 Q621.4 224.4 617 224.4 H589.4 '
         'V218 H612.8 V214.8 H594 Q590 214.8 590 210.6 V202.6 Q590 198.4 595 198.4 Z '
         'M627.2 198.4 H636 V207.6 H651.4 V198.4 H660.2 V224.4 H651.4 V214.8 H636 V224.4 H627.2 Z '
         'M665.6 198.4 H674 V224.4 H665.6 Z')
    return printed(d, 0, WHITE)


def subtitle():
    top, bot, mid = 645.8, 660.4, 652.8

    def glyph(ch, x0, x1):
        a, b = x0 + 1.8, x1 - 1.8
        c, m = 3.4, (a + b) / 2
        return {
            'S': f'M{b} {top} H{a + c} Q{a} {top} {a} {top + c} Q{a} {mid} {a + c} {mid} H{b - c} '
                 f'Q{b} {mid} {b} {mid + c} Q{b} {bot} {b - c} {bot} H{a}',
            'T': f'M{a} {top} H{b} M{m} {top} V{bot}',
            'E': f'M{b} {top} H{a} V{bot} H{b} M{a} {mid} H{b - 1}',
            'R': f'M{a} {bot} V{top} H{b - c} Q{b} {top} {b} {top + c} Q{b} {mid + 1} {b - c} {mid + 1} H{a} '
                 f'M{b - 5} {mid + 1} L{b} {bot}',
            'O': f'M{a + 5} {top} H{b - 5} Q{b} {top} {b} {mid} Q{b} {bot} {b - 5} {bot} H{a + 5} '
                 f'Q{a} {bot} {a} {mid} Q{a} {top} {a + 5} {top} Z',
            'C': f'M{b} {top} H{a + 5} Q{a} {top} {a} {mid} Q{a} {bot} {a + 5} {bot} H{b}',
            'A': f'M{a} {bot} L{m - 1.5} {top} H{m + 1.5} L{b} {bot} M{a + 3.6} {mid + 2.6} H{b - 3.6}',
            'P': f'M{a} {bot} V{top} H{b - c} Q{b} {top} {b} {top + c} Q{b} {mid + 1} {b - c} {mid + 1} H{a}',
            'L': f'M{a} {top} V{bot} H{b}',
            'Y': f'M{a} {top} L{m} {mid} L{b} {top} M{m} {mid} V{bot}',
        }[ch]

    letters = (('S', 337.6, 353.4), ('T', 357, 375), ('E', 379, 394), ('R', 399, 415.6), ('E', 420, 434),
               ('O', 436, 453.4), ('C', 469, 485.6), ('A', 488, 510), ('S', 512, 529), ('S', 533, 550),
               ('E', 553.6, 568.4), ('T', 571.6, 589.6), ('T', 592, 610), ('E', 612.6, 627),
               ('P', 643, 659), ('L', 663.6, 677), ('A', 679, 702), ('Y', 701.6, 721), ('E', 721, 734),
               ('R', 737, 753.4))
    return printed(' '.join(glyph(*g) for g in letters), 3.3)


def cassette_outline():
    s = printed('M133.5 178 Q133.5 161.8 150 161.8 H940 Q956.6 161.8 956.6 178 V683 Q956.6 698 941 698 '
                'H148 Q133.5 698 133.5 683 Z', 5.6)
    # label window
    s += printed('M273.5 163 L302 235 Q312 260 340 260 H749 Q776 260 785.5 236 L816.5 163', 5.6)
    # the window round the two reels
    s += printed('M354 367.4 H739 C797 367.4 844 414 844 472.6 C844 531 797 577.8 739 577.8 H354 '
                 'C296 577.8 249.6 531 249.6 472.6 C249.6 414 296 367.4 354 367.4 Z', 5.4)
    return s


def reel_rings():
    """The outer ring and three sectors; everything inside the spindle's radius belongs to spindle.svg."""
    def polar(cx, cy, r, a):
        return f'{cx + r * math.cos(math.radians(a)):.1f} {cy + r * math.sin(math.radians(a)):.1f}'

    s = []
    for cx, cy in SPINDLES:
        s += printed(f'M{cx - 69} {cy} a69 69 0 1 0 138 0 a69 69 0 1 0 -138 0 Z', 2.8)
        for a in (-90, 30, 150):
            d = (f'M{polar(cx, cy, 33.2, a - 20.5)} L{polar(cx, cy, 62, a - 19.5)} '
                 f'A62 62 0 0 1 {polar(cx, cy, 62, a + 19.5)} L{polar(cx, cy, 33.2, a + 20.5)} '
                 f'A33.2 33.2 0 0 0 {polar(cx, cy, 33.2, a - 20.5)} Z '
                 f'M{polar(cx, cy, 51, a - 19.8)} A51 51 0 0 1 {polar(cx, cy, 51, a + 19.8)}')
            s += printed(d, 2.8)
    return s


def lid():
    return tidy(svg('', cassette_outline() + reel_rings() + wordmark() + subtitle(), f'0 0 {W} {H}'))


# ---------------------------------------------------------------- spindle
def spindle():
    """Turns in the app, so every shade is centred: no directional light."""
    d = rad('tomashi_sp_hub', [(0, '#2a2a28', 1), (0.72, '#3a3a37', 1), (0.92, '#333330', 1), (1, '#1e1d1b', 1)])
    s = []
    spline = 'M-15 -60 L-12 -93 Q-11 -100 0 -100 Q11 -100 12 -93 L15 -60 Z'
    for a in (0, 120, 240):
        s.append(group([path(spline, '#8a877c'), path(spline, stroke='#17160f', sw=3),
                        path('M0 -93 V-82', stroke='#c2bfb2', sw=7, cap='round')],
                       f'translate(100 100) rotate({a})'))
    s += [circle(100, 100, 76, 'url(#tomashi_sp_hub)', stroke='#151513', sw=3),
          ring(100, 100, 63, '#dedbd0', 7, 0.95)]
    # centre pin: a white collar with three lugs, as printed in the photo
    for a in (-90, 30, 150):
        s.append(circle(round(100 + 38 * math.cos(math.radians(a)), 1),
                        round(100 + 38 * math.sin(math.radians(a)), 1), 10, '#eeebe0'))
    s += [circle(100, 100, 35, '#30302d', stroke='#eeebe0', sw=7), circle(100, 100, 22, '#45443f'),
          circle(100, 100, 10.5, '#f6f3e8')]
    return svg(d, s, '0 0 200 200')


def main():
    out = os.path.join(ROOT, 'assets', 'cassette', 'players', 'tomashi')
    tmp = os.path.join(ROOT, '.tmp', 'players', 'tomashi')
    os.makedirs(out, exist_ok=True)
    os.makedirs(tmp, exist_ok=True)
    layers = {'body': body(), 'spindle': spindle(), 'lid': lid()}
    for name, doc in layers.items():
        with open(os.path.join(out, f'{name}.svg'), 'w') as f:
            f.write(doc + '\n')

    def inner(doc):
        return doc[doc.index('>') + 1:doc.rindex('</svg>')]

    preview = [inner(layers['body'])]
    for cx, cy in SPINDLES:
        preview.append(group([inner(layers['spindle'])],
                             f'translate({cx - SPINDLE_R} {cy - SPINDLE_R}) scale({SPINDLE_R / 100})'))
    preview.append(inner(layers['lid']))
    with open(os.path.join(tmp, 'preview.svg'), 'w') as f:
        f.write(svg('', preview, f'0 0 {W} {H}'))
    print({name: len(doc) for name, doc in layers.items()})


if __name__ == '__main__':
    main()
