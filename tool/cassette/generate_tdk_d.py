# /// script
# dependencies = ["fonttools"]
# ///
"""Hand-authored vector layers of the clear TDK D 90 cassette.

Geometry is in the 928x586 space of the rectified photo. Shapes inside
`dz(ox, oy, k, body)` use the pixels of a k-times crop at (ox, oy) that carries a
40 x 24 ruler margin.

Stacking order: shell (everything behind the packs), packs, hubs, hub light,
front (clear shell, print, ribbed bay).
"""
import math
import random

from art import (H, W, arc, build, circle, crescent, fitted_text, group, line, path, rect, sliver, svg,
                 zoom)
from svg_util import lin, rad

HUBS = ((268.5, 266), (660, 266))
HUB_R = 101
PACK_MAX_R = 225

OUTLINE = ('M22 0.5 H68 L69 7 H72 L73 0.5 H117 L118 8 H122 L123 0.5 H812 L813 8 H817 L818 0.5 H861 '
           'L862 7 H866 L867 0.5 H905 Q927 1.5 927.5 24 V560 Q926 584 901 585.5 H27 Q2 584 0.5 560 '
           'V24 Q1 1.5 22 0.5 Z')


def dz(ox, oy, k, body):
    return zoom(ox - 40 / k, oy - 24 / k, k, body)


def soft(d, color, w, op, cap='round'):
    """A blurred stroke, built from three translucent ones."""
    return ''.join(path(d, stroke=color, sw=round(w * f, 1), sop=round(op * a, 3), cap=cap)
                   for f, a in ((2.0, 0.22), (1.35, 0.4), (0.75, 0.75)))


def ellipse(cx, cy, rx, ry, fill, op=1):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" opacity="{op}"/>'


def blurred(x, y, w, h, color, rx, op, spread=3.0):
    """A soft-edged rectangle: something seen through a wall of clear plastic."""
    return ''.join(rect(round(x - g, 1), round(y - g, 1), round(w + 2 * g, 1), round(h + 2 * g, 1), color, rx + g,
                        op=round(op * a, 3)) for g, a in ((spread, 0.18), (spread / 3, 0.35), (-spread / 3, 0.62)))


# ---------------------------------------------------------------- behind the packs
def shell():
    defs = (f'<clipPath id="sh_body"><path d="{OUTLINE}"/></clipPath>'
            + lin('sh_base', [(0, '#8d898f', 1), (0.07, '#b7b2b8', 1), (0.11, '#d0ccd0', 1), (0.29, '#b9b4ba', 1),
                              (0.33, '#a7a3a6', 1), (0.56, '#969092', 1), (0.62, '#aaa2a2', 1),
                              (0.72, '#9a9294', 1), (1, '#918b8e', 1)])
            + lin('sh_side', [(0, '#4a474e', 0.42), (0.12, '#4a474e', 0), (0.8, '#ffffff', 0),
                              (0.9, '#ffffff', 0.16), (1, '#55525a', 0.18)], 0, 0, 1, 0)
            + lin('sh_top', [(0, '#3f3a43', 0.34), (0.6, '#3f3a43', 0.24), (1, '#3f3a43', 0)])
            + lin('sh_bay', [(0, '#1d1a1c', 0.42), (0.3, '#242123', 0.6), (0.55, '#48434a', 0.25),
                             (1, '#48434a', 0)], 0, 0, 1, 0)
            + rad('sh_blob', [(0, '#1a1719', 0.8), (0.6, '#1a1719', 0.45), (1, '#1a1719', 0)])
            + rad('sh_lit', [(0, '#f2eef2', 0.7), (1, '#f2eef2', 0)])
            + lin('sh_roll', [(0, '#c6c1c4', 1), (1, '#a8a3a7', 1)], 0, 0, 0.4, 1))
    s = [rect(0, 0, W, H, 'url(#sh_base)'), rect(0, 0, W, 420, 'url(#sh_side)'), rect(0, 0, W, 130, 'url(#sh_top)'),
         ellipse(700, 140, 220, 70, 'url(#sh_lit)', 0.35), ellipse(885, 190, 90, 150, 'url(#sh_lit)', 0.6),
         ellipse(530, 100, 130, 60, 'url(#sh_lit)', 0.5), ellipse(515, 330, 90, 120, 'url(#sh_blob)', 0.22),
         ellipse(810, 320, 110, 80, 'url(#sh_blob)', 0.26),
         ellipse(870, 95, 110, 60, 'url(#sh_blob)', 0.16)]
    # slip sheet behind the reels, and its corner by the right wall
    s += [path('M26 72 H884 Q897 73 897 86 V405', stroke='#e8e4e8', sw=1.4, sop=0.35),
          path('M30 345 V405 H906', stroke='#5a555a', sw=1.2, sop=0.3)]
    # bay: shadowed on the left, clearer on the right
    s += [rect(0, 414, W, 172, '#6d686b', op=0.38), rect(0, 414, W, 172, 'url(#sh_bay)'),
          ellipse(230, 430, 360, 30, 'url(#sh_blob)'), ellipse(300, 428, 240, 20, 'url(#sh_blob)', 0.7),
          ellipse(700, 520, 180, 110, 'url(#sh_lit)', 0.35), ellipse(100, 478, 100, 62, 'url(#sh_lit)', 0.4),
          ellipse(896, 556, 34, 30, 'url(#sh_blob)', 0.7), ellipse(70, 560, 60, 30, 'url(#sh_lit)', 0.35)]
    # dark mouldings in the two bottom corners
    for x, y, w, h, op in ((12, 441, 30, 24, 0.55), (15, 468, 16, 14, 0.35), (14, 528, 44, 13, 0.6),
                           (20, 546, 52, 10, 0.55), (28, 561, 62, 11, 0.5), (888, 447, 20, 22, 0.45),
                           (884, 532, 24, 14, 0.5), (876, 549, 36, 11, 0.55), (880, 564, 24, 9, 0.5)):
        s.append(blurred(x, y, w, h, '#252124', 4, op * 0.9, 4))
    # head shield, pressure pad and the posts around the openings
    s += [circle(464, 486, 27, '#1d191c', op=0.35), circle(464, 486, 22, '#211c1f', op=0.85),
          rect(459.5, 479, 9, 14, '#9b9598', 2, op=0.9),
          soft('M336 507 L374 503 H556 L594 509', '#1f1b1d', 9, 0.6),
          blurred(392, 520, 140, 62, '#4a423c', 4, 0.55, 5), blurred(386, 528, 152, 7, '#1c1819', 2, 0.75, 2.5),
          blurred(404, 545, 22, 34, '#2a2426', 4, 0.35, 5), blurred(500, 543, 24, 36, '#2a2426', 4, 0.35, 5),
          blurred(448, 512, 34, 60, '#6d6260', 8, 0.18, 6), blurred(272, 512, 58, 9, '#262226', 3, 0.4, 4),
          blurred(610, 511, 62, 9, '#262226', 3, 0.35, 4), blurred(196, 470, 38, 46, '#2a262a', 14, 0.16, 8),
          blurred(700, 468, 30, 40, '#2a262a', 12, 0.14, 8)]
    for x, y, w, h, op in ((366, 533, 16, 38, 0.7), (535, 532, 20, 30, 0.65), (568, 536, 14, 26, 0.5),
                           (300, 538, 14, 40, 0.65), (622, 545, 10, 34, 0.55), (144, 528, 20, 44, 0.4),
                           (347, 573, 48, 10, 0.85), (529, 573, 50, 10, 0.85), (261, 578, 40, 7, 0.6),
                           (618, 578, 38, 7, 0.6)):
        s.append(blurred(x, y, w, h, '#201c1f', 3, op, 3))
    for x in (350, 445, 530, 640, 702):
        s.append(blurred(x, 512 if x in (445, 530) else 540, 5, 40, '#2a2528', 2, 0.45, 2.5))
    # the two guide rollers
    for cx, cy, face in ((97, 527, 0.72), (833, 525.5, 0.92)):
        s += [circle(cx, cy, 43, '#1f1b1e', op=0.3), circle(cx, cy, 40, 'url(#sh_roll)', op=face),
              circle(cx, cy, 39.4, stroke='#e9e5e8', sw=1.4, sop=0.24),
              path(arc(cx, cy, 41, -55, 30), stroke='#201c20', sw=2.2, sop=0.6),
              path(arc(cx, cy, 41, 150, 215), stroke='#201c20', sw=2.2, sop=0.45),
              circle(cx, cy, 15, stroke='#5d585c', sw=2, sop=0.5), circle(cx, cy, 14, '#b9b4b7', op=0.5),
              ellipse(cx, cy + 0.5, 7.5, 8, '#262125', 0.95),
              rect(cx - 7, cy - 2, 14, 2.4, '#a19b9f', op=0.8), circle(cx - 10, cy - 24, 6, '#ffffff', op=0.18)]
    return svg(defs, [group(s, clip='sh_body')])


# ---------------------------------------------------------------- tape pack
def pack():
    defs = (rad('pk_face', [(0, '#1c1816', 1), (0.55, '#24201c', 1), (0.8, '#1b1816', 1), (0.975, '#161312', 1),
                            (0.988, '#3a3735', 1), (1, '#121011', 1)])
            + lin('pk_light', [(0, '#000000', 0.4), (0.32, '#000000', 0.05), (0.55, '#8a8a86', 0.07),
                               (0.74, '#000000', 0), (1, '#000000', 0.1)], 0.15, 0, 0.35, 1)
            + rad('pk_sheen', [(0, '#a2a49a', 0), (0.38, '#a2a49a', 0.35), (0.68, '#a2a49a', 1),
                               (0.97, '#a2a49a', 0.5), (1, '#a2a49a', 0)]))
    s = [circle(100, 100, 100, 'url(#pk_face)'), circle(100, 100, 100, 'url(#pk_light)')]
    for centre, spread, op in ((168, 34, 0.034), (348, 24, 0.017), (122, 13, 0.02), (232, 9, 0.012)):
        for k in (1.0, 0.7, 0.45, 0.22):
            a0, a1 = math.radians(centre - spread * k), math.radians(centre + spread * k)
            s.append(path(f'M100 100 L{100 + 99 * math.cos(a0):.1f} {100 + 99 * math.sin(a0):.1f} '
                          f'A99 99 0 0 1 {100 + 99 * math.cos(a1):.1f} {100 + 99 * math.sin(a1):.1f} Z',
                          'url(#pk_sheen)', op=op))
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- hubs
SPOKES = (-98, -38, 22, 82, 142, 202)


def polar(r, a):
    return f'{r * math.cos(math.radians(a)):.1f} {r * math.sin(math.radians(a)):.1f}'


def sector(r0, r1, a0, a1):
    large = int(a1 - a0 > 180)
    return (f'M{polar(r1, a0)} A{r1} {r1} 0 {large} 1 {polar(r1, a1)} L{polar(r0, a1)} '
            f'A{r0} {r0} 0 {large} 0 {polar(r0, a0)} Z')


def ring(r, color, w, op=1):
    return circle(0, 0, r, stroke=color, sw=w, sop=op)


def hub(clip_turn=0):
    """Authored about (0, 0) in 5x photo pixels: 500 is the flange."""
    defs = rad('hb_flange', [(0, '#bbb8ae', 1), (0.74, '#bcb9af', 0.96), (0.9, '#cac8bf', 0.94),
                             (1, '#b4b1a8', 0.95)])
    s = [circle(0, 0, 500, 'url(#hb_flange)'), ring(496, '#eceae4', 6, 0.7), ring(470, '#a8a59c', 5, 0.5)]
    for a in SPOKES:
        s += [path(arc(0, 0, 402, a + 8, a + 52), stroke='#5e5b52', sw=30, sop=0.88, cap='round'),
              path(arc(0, 0, 423, a + 9, a + 51), stroke='#e7e5de', sw=7, sop=0.75, cap='round'),
              group([rect(366, -36, 82, 72, '#d6d4cb', 8), line(372, -36, 446, -36, '#f1efe9', 7, 0.9),
                     line(372, 37, 446, 37, '#85827a', 7, 0.8)], f'rotate({a})')]
    # the red leader clip, seen at the side of the reel
    s.append(group([path(sector(368, 500, -29, 19), '#b4142c', op=0.96),
                    path(arc(0, 0, 420, -23, 13), stroke='#5a0c19', sw=30, sop=0.85, cap='round'),
                    path(arc(0, 0, 482, -27, 17), stroke='#d5354a', sw=9, sop=0.75),
                    path(arc(0, 0, 384, -27, 17), stroke='#7c0f20', sw=9, sop=0.8)], f'rotate({clip_turn})'))
    # clear collar and white spool
    s += [circle(0, 0, 368, '#bdb9b0'), ring(369, '#f3f1ec', 10, 0.85), ring(352, '#8e8a81', 8, 0.75),
          circle(0, 0, 334, '#c8c5bd'), ring(318, '#f6f5f1', 9, 0.9), ring(301, '#89857c', 9, 0.8),
          circle(0, 0, 292, '#d3d1c9'), ring(280, '#fbfaf8', 20, 0.9), ring(262, '#a19d94', 8, 0.7),
          circle(0, 0, 254, '#c9c6be'), ring(236, '#99958c', 7, 0.65),
          circle(0, 0, 230, '#f7f6f3')]
    for a in SPOKES:
        s.append(group([
            path('M236 -40 L190 -34 Q178 -32 178 -20 V20 Q178 32 190 34 L236 40 Z', '#dbd8d0',
                 stroke='#a39f96', sw=5),
            line(186, -27, 230, -31, '#f7f6f2', 9, 0.9, 'round'),
        ], f'rotate({a})'))
    return svg(defs, [group(s, 'translate(100 100) scale(0.2)')], '0 0 200 200')


def hub_light():
    defs = (lin('hl_hole', [(0, '#4d453f', 0.8), (0.22, '#6b625a', 0.52), (0.52, '#8a817a', 0.14),
                            (0.72, '#ffffff', 0.2), (1, '#ffffff', 0.25)], 0.35, 0, 0.6, 1)
            + rad('hl_core', [(0, '#ffffff', 0.9), (0.6, '#ffffff', 0.5), (1, '#ffffff', 0)]))
    s = [circle(0, 0, 230, 'url(#hl_hole)'), ellipse(8, 90, 175, 135, 'url(#hl_core)')]
    for r, a0, a1, w, color, op in ((283, 215, 310, 20, '#ffffff', 0.9), (333, 190, 250, 9, '#ffffff', 0.7),
                                    (322, 55, 125, 10, '#ffffff', 0.8), (360, 300, 345, 9, '#ffffff', 0.6),
                                    (240, 20, 160, 12, '#77736b', 0.35), (484, 205, 262, 16, '#ffffff', 0.5),
                                    (476, 40, 100, 14, '#ffffff', 0.35)):
        s += [crescent(0, 0, r, a0 - 8, a1 + 8, w * 2, color, op * 0.2),
              crescent(0, 0, r, a0, a1, w, color, op)]
    for x, y, rot in ((-222, 262, 38), (212, 268, -40)):
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="46" ry="19" fill="#ffffff" opacity="0.75" '
                 f'transform="rotate({rot} {x} {y})"/>')
    return svg(defs, [group(s, 'translate(100 100) scale(0.2)')], '0 0 200 200')


# ---------------------------------------------------------------- print
def gold(d, extra='fill-rule="evenodd"', halo=9):
    return [path(d, stroke='#3a2f14', sw=halo, sop=0.45),
            path(d, 'url(#fr_gold)', stroke='#f6efc4', sw=1.2, extra=extra)]


def logo_tdk():
    emblem = 'M241 127 L334 126 L397 262 L343 339 L224 342 L151 262 Z'
    holes = ('M236 136 L272 166 L240 199 Z', 'M284 166 L320 140 L322 196 Z', 'M238 221 L302 220 L271 281 Z',
             'M164 262 L221 231 L207 268 Z', 'M334 264 L386 247 L347 277 Z', 'M209 280 L257 305 L216 322 Z',
             'M286 292 L341 285 L335 327 Z')
    letters = ('M392 129 H649 V176 H557 V338 H488 V176 H392 Z',
               'M660 130 H800 Q912 140 916 233 Q912 334 800 340 H660 Z M725 180 V290 H793 Q844 286 846 234 '
               'Q844 184 793 180 Z',
               'M925 130 H990 V214 L1105 130 H1177 L1062 232 L1177 344 H1105 L1012 254 L990 270 V342 H925 Z')
    s = []
    for d in (emblem,) + letters:
        s += gold(d, halo=24)
    s += [path(d, '#6d6424', op=0.9) for d in holes]
    s += [path(d, '#16120a') for d in holes[4:5] + holes[6:]]
    return dz(70, 80, 7, s)


def swirl():
    """The two red wave rosettes behind the D, traced at crop (370, 50) x6."""
    s = []
    for (cx, cy), a0, a1, radii in (((390, 327), 108, 322, (236, 178, 119, 60)),
                                    ((892, 424), 196, 420, (243, 186, 129, 72))):
        s.append(path(arc(cx, cy, 148, a0, a1), stroke='#c6697a', sw=206, sop=0.34))
        for i, r in enumerate(radii):
            end = a1 - (0, 6, 2, 10)[i]
            s += [path(arc(cx, cy, r, a0 + i * 2, end), stroke='#8f1a31', sw=29, sop=0.95, cap='round'),
                  path(arc(cx, cy, r + 6, a0 + 25, end - 20), stroke='#c14b60', sw=6, sop=0.6, cap='round')]
    return dz(370, 50, 6, s)


def logo_d():
    outer = ('M522 320 H765 C855 320 896 372 888 445 C874 575 760 682 610 688 H366 L376 666 '
             'C432 640 466 590 490 530 L548 345 Z')
    inner = ('M668 367 C735 355 777 380 773 438 C762 550 672 642 572 646 H550 L566 630 C585 612 596 590 605 560 '
             'L650 395 Z')
    s = []
    for d in (outer, inner):
        s += [path(d, stroke='#231b0c', sw=38, sop=0.55), path(d, stroke='url(#fr_gold)', sw=24),
              path(d, stroke='#faf5cf', sw=7, sop=0.8)]
    return dz(370, 50, 6, s)


def logo_90():
    nine = ('M436 468 C512 440 590 392 648 335 C590 356 525 340 520 270 C515 180 610 94 710 95 '
            'C778 96 798 140 791 205 C778 320 700 405 605 445 C548 469 482 480 436 468 Z '
            'M696 127 C735 120 748 150 737 203 C722 268 673 312 626 316 C588 318 582 282 595 237 '
            'C612 178 652 134 696 127 Z')
    zero = ('M956 101 C1030 98 1068 150 1054 225 C1032 355 940 476 838 480 C772 482 740 435 748 365 '
            'C764 235 858 105 956 101 Z M960 130 C995 126 1006 156 999 208 C982 315 912 433 838 446 '
            'C800 450 793 420 801 370 C818 260 888 138 960 130 Z')
    return dz(685, 90, 6, gold(nine, halo=17) + gold(zero, halo=17))


def pale_text(text, x0, x1, y, cap, font='Arial Narrow Bold.ttf', shadow='#6a5c30', op=0.34):
    return (fitted_text(text, font, (x0 + 0.9, y + 1.1), (x1 + 0.9, y + 1.1), cap, shadow, halo=False, op=op)
            + fitted_text(text, font, (x0, y), (x1, y), cap, '#fbf6ca', halo=False))


def iec_line():
    """'IEC I/TYPE I' with roman numerals drawn as barred strokes."""
    cap, numeral = 13.0, 7.5
    d = (f'M0.3 {-cap} H{numeral - 0.3} V{-cap + 2} H{numeral - 2} V-2 H{numeral - 0.3} V0 H0.3 V-2 H2 '
         f'V{-cap + 2} H0.3 Z')
    parts, x = [], 520.0
    for text, width in (('IEC', 30), (None, numeral), ('/TYPE', 56), (None, numeral)):
        if text:
            parts.append(pale_text(text, x, x + width, 133, cap))
        else:
            parts.append(group([path(d, stroke='#8c7f55', sw=2.2, sop=0.45), path(d, '#faf4c4')],
                               f'translate({x} 133)'))
        x += width + (6 if text else 2)
    return ''.join(parts)


def mirrored_tdk():
    """The far side's print through the shell: soft, and never quite legible."""
    strokes = ('M112 158 L205 212 L300 150 M108 262 L205 212 M292 152 V262',
               'M470 160 H380 Q335 170 340 215 Q345 255 400 258 H470 V160',
               'M500 158 H740 M610 162 V262', 'M860 185 L950 262 M860 185 L800 262')
    return dz(685, 90, 6, [soft(d, '#5c4514', 31, 0.72, 'butt') for d in strokes])


def side_marks():
    s = []
    # left: the red side letter showing through from the back
    s += [ellipse(83.6, 384.4, 21, 21.5, '#2b0a10', 0.55), ellipse(83.6, 384.4, 18.6, 19.6, '#a81428', 0.97),
          rect(62.5, 379, 9, 20, '#a81428', 4, op=0.85),
          soft('M77 373 V395 M77 373 Q92 372 91 379 Q90 384 79 384 Q94 384 93 390 Q92 396 78 395', '#3d0710',
               4.2, 0.95),
          path(arc(84, 384, 15.5, 20, 115), stroke='#e4596a', sw=1.8, sop=0.75, cap='round'),
          path(arc(84, 384, 17, 200, 290), stroke='#d23c4f', sw=1.4, sop=0.7, cap='round')]
    # right: the same print, deeper in the shell
    s += [ellipse(842, 396, 19, 21, '#6e1a2a', 0.22), ellipse(842, 394, 15, 17, '#6e1a2a', 0.3),
          soft('M832 402 Q826 383 842 379 Q858 380 855 400', '#6e1a2a', 6.5, 0.4),
          soft('M836 411 Q846 416 855 409', '#4a1c26', 5, 0.35),
          soft('M838 398 L843 386 L848 398', '#cfaab0', 3, 0.3)]
    return s


# ---------------------------------------------------------------- front
def stripes():
    """The two bright window reflections, feathered and uneven, and the pale edge of the slip sheet."""
    s = []
    # (y, height, gradient, opacity), each laid down three times, growing narrower
    for y, h, fill, op in ((201.5, 10, 'fr_glare', 0.82), (210.5, 11, 'fr_glare_dim', 0.34),
                           (221.5, 17, 'fr_glare', 0.9), (238.5, 7, 'fr_glare_dim', 0.4)):
        for grow, part in ((2.6, 0.22), (0.4, 0.42), (-2.2, 0.75)):
            s.append(rect(27, round(y - grow, 1), 884, round(h + 2 * grow, 1), f'url(#{fill})',
                          op=round(op * part, 3)))
    for x0, x1, y, sw, op in ((36, 158, 206, 3, 0.55), (372, 498, 207, 2.4, 0.5), (392, 590, 229, 7, 0.5),
                              (752, 905, 228, 8, 0.55), (46, 170, 231, 5, 0.4), (800, 890, 205, 2, 0.6),
                              (520, 600, 204, 1.6, 0.35)):
        s += [soft(f'M{x0} {y} H{x1}', '#ffffff', sw, op * 0.4), soft(f'M{x0 + 16} {y + 0.5} H{x1 - 24}', '#ffffff',
                                                                     sw * 0.4, op * 0.65)]
    s += [rect(905, 200, 9, 46, '#b8b3b8', op=0.4)]
    # lower slip-sheet band
    s += [rect(52, 388, 851, 5, 'url(#fr_band)', op=0.4), rect(52, 392, 851, 18.5, 'url(#fr_band)'),
          line(52, 410.6, 903, 410.6, '#f7f4f5', 3.4, 0.2), line(52, 410.6, 903, 410.6, '#f7f4f5', 1.3, 0.55),
          line(52, 414, 903, 414, '#221e21', 4, 0.13), line(52, 413, 903, 413, '#221e21', 1.8, 0.24),
          rect(862, 378, 40, 14, '#eee9ec', op=0.14)]
    for x0, x1, y, w, op in ((60, 190, 409.6, 1.5, 0.9), (420, 640, 410.4, 1.6, 0.8), (700, 880, 396, 2.6, 0.5),
                             (230, 330, 400, 2.2, 0.28)):
        s.append(soft(f'M{x0} {y} H{x1}', '#ffffff', w, op * 0.6))
    return s


def haze(rng):
    """Clear plastic is never evenly clear: broad patches of milk and shade."""
    s = []
    for x, y, rx, ry, kind, op in (
            (120, 96, 110, 40, 'lit', 0.2), (300, 44, 150, 26, 'shade', 0.16), (640, 104, 120, 70, 'shade', 0.15),
            (560, 60, 160, 22, 'lit', 0.3), (760, 140, 90, 50, 'lit', 0.17), (820, 70, 100, 30, 'shade', 0.18),
            (900, 260, 30, 140, 'lit', 0.22), (42, 300, 26, 150, 'lit', 0.16), (470, 180, 60, 90, 'shade', 0.07),
            (490, 292, 70, 44, 'lit', 0.16), (790, 268, 90, 52, 'lit', 0.24), (872, 330, 40, 46, 'shade', 0.15),
            (740, 372, 130, 22, 'shade', 0.18), (120, 430, 120, 30, 'lit', 0.16), (330, 462, 150, 34, 'shade', 0.14),
            (560, 472, 150, 30, 'lit', 0.22), (790, 450, 100, 26, 'lit', 0.25), (860, 500, 70, 44, 'shade', 0.16),
            (210, 560, 110, 24, 'shade', 0.15), (680, 566, 130, 22, 'lit', 0.2), (420, 352, 100, 12, 'lit', 0.3),
            (640, 30, 130, 16, 'lit', 0.25)):
        s.append(ellipse(x, y, rx, ry, f'url(#fr_{kind})', op))
    for _ in range(70):
        x, y = rng.uniform(30, 900), rng.uniform(40, 560)
        s.append(ellipse(round(x), round(y), round(rng.uniform(14, 60)), round(rng.uniform(4, 18)),
                         f"url(#fr_{rng.choice(('lit', 'shade'))})", round(rng.uniform(0.05, 0.16), 2)))
    return s


def clouds(rng):
    """Smeared, mottled plastic between the hubs and the lower band."""
    s = [rect(27, 347, 884, 43, '#d9d2cf', op=0.06), ellipse(180, 380, 120, 20, 'url(#fr_lit)', 0.22),
         ellipse(410, 392, 190, 17, 'url(#fr_lit)', 0.55), ellipse(610, 385, 110, 19, 'url(#fr_lit)', 0.4),
         ellipse(830, 372, 90, 30, 'url(#fr_lit)', 0.1)]
    # blotches, then wavy smears in clumps: (centre, spread, count)
    for cx, cy, spread, count in ((150, 372, 42, 16), (232, 384, 34, 22), (330, 366, 40, 14), (420, 398, 60, 20),
                                  (560, 372, 44, 14), (668, 392, 40, 12), (790, 384, 50, 10), (300, 420, 50, 9)):
        for _ in range(count):
            x, y = rng.gauss(cx, spread), rng.gauss(cy, 9)
            light = rng.random() < 0.65
            s.append(ellipse(round(x), round(y), round(rng.uniform(5, 18), 1), round(rng.uniform(1.5, 5), 1),
                             f"url(#fr_{'lit' if light else 'shade'})", round(rng.uniform(0.18, 0.5), 2)))
            n = rng.uniform(6, 26)
            d = f'M{x:.1f} {y:.1f}q{n * 0.5:.1f} {rng.uniform(-3, 3):.1f} {n:.1f} {rng.uniform(-3, 5):.1f}'
            color = rng.choice(('#eee9e4', '#d6d0cc', '#110e0f'))
            s += [path(d, stroke=color, sw=round(rng.uniform(2.5, 5), 1), sop=round(rng.uniform(0.03, 0.07), 2),
                       cap='round'),
                  path(d, stroke=color, sw=round(rng.uniform(0.7, 1.6), 1), sop=round(rng.uniform(0.05, 0.15), 2),
                       cap='round')]
    return s


def texture(rng):
    """Grain of the plastic and of the scan: uneven flecks, many with a shadow below-right."""
    clumps = [(rng.uniform(20, 910), rng.uniform(20, 570), rng.uniform(8, 45)) for _ in range(160)]
    light, dark = [[], [], []], [[], [], []]
    placed = 0
    while placed < 7000:
        if rng.random() < 0.45:
            cx, cy, r = rng.choice(clumps)
            x, y = rng.gauss(cx, r), rng.gauss(cy, r * 0.45)
        else:
            x, y = rng.uniform(6, 922), rng.uniform(6, 580)
        # the hub openings are light coming straight through, and stay clean
        if not (6 < x < 922 and 6 < y < 580) or any(math.hypot(x - hx, y - hy) < 62 for hx, hy in HUBS):
            continue
        # wound tape behind is nearly clean in the photo, and flecks on black read as dust
        if math.hypot(x - HUBS[0][0], y - HUBS[0][1]) < 222 and 190 > y and rng.random() < 0.8:
            continue
        if math.hypot(x - HUBS[0][0], y - HUBS[0][1]) < 222 and y < 420 and rng.random() < 0.6:
            continue
        placed += 1
        tone = rng.choices((0, 1, 2), (6, 3, 1))[0]
        n = rng.choice((0.8, 1, 1.3, 1.7, 2.4)[:3 + tone])
        dash = f'h{n}' if rng.random() < 0.75 else f'l{n * 0.8:.1f} {rng.choice((-0.9, 0.7))}'
        pair = rng.random()
        if pair < 0.72:
            light[tone].append(f'M{x:.1f} {y:.1f}{dash}')
        if pair > 0.34:
            dark[tone].append(f'M{x + 0.7:.1f} {y + 1.1:.1f}{dash}')
    s = []
    for paths, color, ops in ((light, '#fbf8fc', (0.08, 0.11, 0.15)), (dark, '#17121a', (0.07, 0.09, 0.12))):
        for d, sw, op in zip(paths, (0.8, 1.2, 1.7), ops):
            s.append(path(''.join(d), stroke=color, sw=sw, sop=op))
    return s


def liner_edge():
    """The moulded edge that curves round the upper left of the full reel."""
    outer = 'M47 238 C52 196 62 166 80 144 C104 117 128 107 146 92 Q170 62 204 59 H262'
    inner = 'M55 236 C60 197 70 170 86 150 C108 125 132 114 152 98 Q174 70 206 67 H250'
    return [group([soft(outer, '#efecf0', 3.4, 0.2), path(outer, stroke='#fbf9fc', sw=1.1, sop=0.36),
                   soft(inner, '#efecf0', 2, 0.1), path(inner, stroke='#fbf9fc', sw=0.8, sop=0.18)],
                  'translate(-3 -6)')]


def seams():
    s = []
    for y, x0, x1 in ((185, 13, 916), (343.8, 13, 916)):
        s += [line(x0, y - 3, x1, y - 3, '#ffffff', 1.3, 0.55), line(x0, y, x1, y, '#131014', 3.1, 0.92),
              line(x0, y + 2.8, x1, y + 2.8, '#f4f1f4', 1.4, 0.6)]
    s += [path('M880 405 V348 Q880 341 873 341 H830', stroke='#f4f1f4', sw=1.4, sop=0.7),
          path('M60 341 H120 L128 337 H300', stroke='#f4f1f4', sw=1.2, sop=0.45)]
    return s


def small_screw(cx, cy, r, slot):
    s = [circle(cx, cy + 2, r + 7, '#322f35', op=0.14), circle(cx, cy + 1, r + 5, '#322f35', op=0.3),
         circle(cx, cy, r + 3, '#322f35', op=0.92), circle(cx, cy, r, '#504d55'),
         circle(cx + 0.8, cy + 1, r * 0.72, '#252227'), circle(cx, cy, r * 0.6, 'url(#fr_dome)'),
         path(arc(cx, cy, r - 1.6, 180, 292), stroke='#d8d5da', sw=1.8, sop=0.7, cap='round'),
         path(arc(cx, cy, r - 1.2, 20, 100), stroke='#9d99a2', sw=1.3, sop=0.55, cap='round'),
         crescent(cx, cy, r * 0.47, 195, 285, 2.2, '#f1eef3', 0.65),
         circle(cx + r * 0.22, cy + r * 0.25, 1.2, '#dcd9df', op=0.7)]
    for a in (slot, slot + 90):
        dx, dy = r * 0.32 * math.cos(math.radians(a)), r * 0.32 * math.sin(math.radians(a))
        s.append(line(round(cx - dx, 1), round(cy - dy, 1), round(cx + dx, 1), round(cy + dy, 1), '#151217', 2.2,
                      0.55, 'round'))
    return s


def top_edge():
    s = []
    # dark rim along the top, broken by the latch tabs
    for x0, x1 in ((4, 67), (123, 812), (867, 924)):
        s.append(path(f'M{x0} 5 Q{x0 + 4} 1 {x0 + 20} 1 H{x1 - 16} Q{x1 - 2} 2 {x1} 9 L{x1 - 3} 12 H{x0 + 3} Z',
                      '#45424a', op=0.9))
    s += [line(126, 13.8, 810, 13.8, '#fbf9fb', 3.4, 0.9), line(126, 17.5, 810, 17.5, '#6e6a72', 2.4, 0.55),
          line(128, 24, 806, 24, '#eeeaee', 1.2, 0.5), line(62, 54.5, 870, 54.5, '#f3f0f3', 2.4, 0.6),
          line(62, 58, 870, 58, '#6a656c', 2, 0.5), line(27, 66, 900, 66, '#6f6970', 5, 0.22),
          line(27, 71, 900, 71, '#ece8ec', 1.2, 0.4)]
    # shade under the ledge, the tabs and the catches
    s += [rect(24, 57, 880, 12, 'url(#fr_drop)', op=0.5), rect(127, 18, 682, 7, 'url(#fr_drop)', op=0.35)]
    for x, y, w in ((14, 58, 45), (871, 58, 45), (72, 56, 48), (816, 56, 47), (368, 55, 52), (509, 55, 52)):
        s.append(blurred(x + 3, y + 3, w - 4, 4, '#2d2930', 2, 0.4, 4))
    for x in (370, 511):
        s += [path(f'M{x + 2} 20 V36 Q{x + 4} 49 {x + 15} 49 H{x + 36} Q{x + 50} 47 {x + 51} 34', stroke='#fdfbfd',
                   sw=1.2, sop=0.5), line(x + 8, 31, x + 40, 31, '#fdfbfd', 3.4, 0.22, 'round')]
    for x, w in ((72, 48), (816, 47)):
        s += [rect(x + 6, 12, w - 12, 32, 'url(#fr_sheet)', 6, op=0.4),
              line(x + 5, 12, x + 5, 44, '#ffffff', 1.4, 0.5), line(x + w - 5, 14, x + w - 5, 46, '#4e4952', 1.6, 0.4)]
    # screw bosses in the corners
    for x, flip in ((14, 1), (871, -1)):
        s += [rect(x, 7, 45, 51, '#6b676f', 5, op=0.36, stroke='#4c4850', sw=1.6, sop=0.7),
              rect(x + 2, 49, 41, 7, '#2f2c32', 2, op=0.55),
              line(x + 5, 60, x + 42, 60, '#f1eef1', 2, 0.75)]
    s += small_screw(31.5, 27.5, 16, 20) + small_screw(901.5, 29.5, 16, 55)
    s += [path('M17 38 Q24 52 47 47', stroke='#dcd9de', sw=2.4, sop=0.6),
          path('M886 45 Q872 30 884 13', stroke='#f1eef2', sw=2.4, sop=0.75, cap='round')]
    # clear raised tabs with a faint dimple
    for x, w, cx in ((72, 48, 92.5), (816, 47, 833.5)):
        s += [rect(x, 4, w, 53, '#dedbe0', 4, op=0.2, stroke='#6a666e', sw=1.3, sop=0.55),
              rect(x + 2, 4, w - 4, 7, '#77737b', 2, op=0.55), line(x + 3, 51, x + w - 3, 51, '#55515a', 2.4, 0.55),
              line(x + 3, 47.5, x + w - 3, 47.5, '#f6f4f7', 1.4, 0.7),
              circle(cx, 25, 11.5, stroke='#f4f2f5', sw=2, sop=0.55),
              path(arc(cx, 25, 11.5, 20, 130), stroke='#69656d', sw=2, sop=0.6)]
    # stepped latches beside the tabs
    for d in ('M128 58 V53 H136 Q140 52 140 47 V43 Q141 39 147 39 H170 L178 30 V14',
              'M807 58 V53 H801 Q797 52 797 47 V45 Q796 42 790 42 H773 Q764 41 762 33 V14'):
        s += [path(d, stroke='#5d5961', sw=3.4, sop=0.62), path(d, stroke='#f4f1f5', sw=1.4, sop=0.8,
                                                                 extra='transform="translate(2.5 2)"')]
    s += [rect(144, 16, 26, 17, '#5f5b63', 2, op=0.25), rect(766, 16, 26, 17, '#5f5b63', 2, op=0.25)]
    # two U-shaped catches in the middle
    for x in (370, 511):
        s += [path(f'M{x} 12 V37 Q{x + 1} 45 {x + 10} 46 H{x + 38} Q{x + 47} 45 {x + 48} 36 V12', stroke='#57535b',
                   sw=4, sop=0.6),
              path(f'M{x + 5} 14 V33 Q{x + 6} 37 {x + 11} 37 H{x + 37} Q{x + 42} 36 {x + 43} 31 V14',
                   stroke='#615d65', sw=2.4, sop=0.55),
              line(x + 7, 41.5, x + 40, 41.5, '#f7f5f8', 2, 0.85), line(x, 54.5, x + 48, 54.5, '#fdfcfd', 3.6, 0.9),
              rect(x - 3, 52, 7, 6, '#4a464d', 2, op=0.7), rect(x + 43, 52, 7, 6, '#4a464d', 2, op=0.7)]
    return s


def walls():
    s = [path(OUTLINE, stroke='#5f5b63', sw=3.2, sop=0.9),
         rect(1.5, 12, 9, 556, '#57545c', 4, op=0.62), line(11.5, 20, 11.5, 425, '#e9e6ea', 2, 0.75),
         rect(13, 60, 7, 360, '#6c6870', 2, op=0.38), line(21.5, 62, 21.5, 422, '#f6f3f7', 1.4, 0.65),
         line(26, 66, 26, 420, '#57525a', 1.4, 0.45), line(4, 24, 4, 556, '#bdb9c0', 1.2, 0.5),
         rect(916.5, 24, 9, 536, '#5b5860', 3, op=0.68), line(914.5, 40, 914.5, 425, '#f8f6f9', 2.2, 0.8),
         line(910, 66, 910, 420, '#6a656d', 1.3, 0.5), line(921.5, 30, 921.5, 550, '#2c292f', 2.4, 0.5),
         # stepped side tabs near the base
         path('M11 381 L19 390 V420 H11', stroke='#4b474f', sw=2, sop=0.5),
         rect(1.5, 476, 8, 60, '#c9c6cc', 2, op=0.45)]
    # locating holes on their little pads
    for x, cx, cy in ((12, 28.5, 155), (885, 901, 154)):
        s += [rect(x, cy - 20, 30, 40, '#f2eff2', 3, op=0.26, stroke='#77727a', sw=1, sop=0.35),
              circle(cx, cy, 9, '#57535a', stroke='#2f2b32', sw=1.6, sop=0.8),
              path(arc(cx, cy, 10.5, 30, 160), stroke='#f8f6f9', sw=1.6, sop=0.8)]
    # the inner face of each wall, seen through the outer one
    for d, color, op in (('M31 74 V330 M32.5 356 V418', '#f7f4f8', 0.4), ('M34 76 V416', '#4e4952', 0.3),
                         ('M905 78 V334 M905 352 V416', '#f7f4f8', 0.35), ('M902 80 V416', '#4e4952', 0.26),
                         ('M36 70.5 Q40 64 52 63 H880 Q896 64 898 76', '#fdfbfd', 0.35),
                         ('M38 75 Q42 69 54 68.5 H878 Q892 69 894 80', '#55505a', 0.22)):
        s += [path(d, stroke=color, sw=3.6, sop=round(op * 0.35, 2), cap='round'),
              path(d, stroke=color, sw=1.2, sop=op, cap='round')]
    for x in (5, 919):
        for y, n in ((70, 90), (220, 60), (300, 130), (470, 66)):
            s.append(soft(f'M{x} {y} v{n}', '#ffffff', 1.5, 0.45))
    # pin between the rosettes
    s += [circle(465, 81, 9, '#f1eef2', op=0.35), circle(465, 77, 7.4, '#5c4552', op=0.95),
          path(arc(465, 77, 5, 190, 290), stroke='#b9a6b2', sw=1.4, sop=0.8, cap='round'),
          path(arc(465, 82, 7.5, 20, 160), stroke='#f4f1f4', sw=1.5, sop=0.7)]
    return s


def ribs(rng):
    s = []
    y = 420.5
    while y < 583:
        top, low = round(y, 1), round(y + 2.2, 1)
        s += [line(8, top, 920, top, '#f1edf1', 3.4, 0.07), line(8, top, 920, top, '#f1edf1', 1.3, 0.17),
              line(8, low, 920, low, '#151216', 3.2, 0.06), line(8, low, 920, low, '#151216', 1.5, 0.11)]
        x = rng.uniform(8, 60)
        while x < 900:
            n = rng.uniform(16, 130)
            end = min(x + n, 920)
            kind = rng.random()
            if kind < 0.5:
                s.append(line(round(x), top, round(end), top, '#ffffff', 1.5, round(rng.uniform(0.06, 0.24), 2), 'round'))
            elif kind < 0.75:
                s.append(line(round(x), low, round(end), low, '#120d14', 1.7, round(rng.uniform(0.05, 0.17), 2), 'round'))
            x += n + rng.uniform(2, 40)
        y += 6.55
    return s


def opening(cx, cy, w, h, rx):
    """A hole through the shell, showing the light behind the cassette."""
    x, y = cx - w / 2, cy - h / 2
    u = f'M{x - 2} {cy + 6} Q{x - 1} {y + h + 6} {x + 12} {y + h + 6} H{x + w - 12} Q{x + w + 1} {y + h + 6} {x + w + 2} {cy + 6}'
    return [blurred(x - 4, y - 4, w + 8, h + 8, '#2b272b', rx + 3, 0.65, 4),
            rect(x, y, w, h, 'url(#fr_hole)', rx),
            rect(x + 1, y + 1, w - 2, h - 2, 'none', rx - 1, stroke='#454046', sw=2, sop=0.7),
            rect(x + 3, y + 2, w - 6, h / 2, 'url(#fr_drop)', rx - 3, op=0.55),
            path(u, stroke='#f7f4f7', sw=5.5, sop=0.24, cap='round'), path(u, stroke='#f7f4f7', sw=2, sop=0.75,
                                                                            cap='round'),
            crescent(cx, cy, w / 2 - 4, 30, 100, 2.6, '#ffffff', 0.5)]


def bay(rng):
    s = []
    trap = 'M173 446 Q174 443 180 443 L745 444 Q751 445 752 450 L783 585 H141 Z'
    s += [path(trap, '#cfc8ca', fop=0.06),
          path('M13 423 H55 V438 H13 Z', '#e9e5e9', fop=0.35, stroke='#332f34', sw=1.4, sop=0.5),
          path('M874 423 H916 V442 H874 Z', '#e9e5e9', fop=0.3, stroke='#332f34', sw=1.4, sop=0.6),
          line(15, 424.5, 54, 424.5, '#fbfafb', 2.6, 0.85), line(876, 424.5, 914, 424.5, '#fbfafb', 2.6, 0.85),
          rect(13, 438, 14, 120, '#f4f1f4', 3, op=0.2)]
    s += ribs(rng)
    # the raised head section: bright double ledge and two slanted side walls
    s += [path('M173 448 Q174 440 182 440 H744 Q751 441 752 449', stroke='#1c191d', sw=2.8, sop=0.8),
          line(182, 443.6, 743, 444.6, '#fdfcfd', 3.8, 0.95), line(178, 448.2, 750, 449.2, '#17141a', 3, 0.8),
          line(178, 453.4, 750, 454.4, '#fbf9fb', 4.4, 0.82), line(176, 459, 751, 460, '#17141a', 2, 0.45),
          line(174, 449, 142, 583, '#242025', 7, 0.72), line(178.5, 452, 147, 583, '#d9d5da', 1.3, 0.5),
          line(167, 500, 148, 578, '#131015', 9, 0.55),
          line(751, 449, 782, 583, '#242025', 7, 0.62), line(746.5, 452, 776, 581, '#f1eef2', 1.3, 0.55),
          line(761, 500, 778, 576, '#131015', 8, 0.45),
          line(160, 526, 240, 526, '#17141a', 4.5, 0.45), line(700, 525, 767, 525, '#17141a', 4.5, 0.45)]
    for i in range(12):
        y = 462 + i * 6.55
        s += [line(round(176 - i * 1.6, 1), y, round(184 - i * 1.6, 1), y, '#f4f1f4', 1.8, 0.65),
              line(round(742 + i * 1.6, 1), y, round(750 + i * 1.6, 1), y, '#f4f1f4', 1.8, 0.65)]
    # shade below the ledge, and the second face of the slanted walls
    s += [rect(180, 461, 566, 16, 'url(#fr_drop)', op=0.55), rect(150, 425, 620, 13, 'url(#fr_drop)', op=0.2),
          soft('M186 466 L157 581', '#f4f1f4', 2.6, 0.28), soft('M739 465 L767 581', '#f4f1f4', 2.6, 0.25),
          soft('M167 462 L136 580', '#19151b', 4, 0.22), soft('M760 462 L791 580', '#19151b', 4, 0.22)]
    for cx, cy in ((246.5, 551), (685.5, 551.5)):
        s += [circle(cx, cy, 24, '#28242a', op=0.16), circle(cx, cy, 21, '#28242a', op=0.3),
              circle(cx, cy, 18, 'url(#fr_hole)'), crescent(cx, cy, 15, 190, 350, 6, '#332e36', 0.3),
              crescent(cx, cy, 15, 30, 150, 3, '#ffffff', 0.4),
              circle(cx, cy, 18, stroke='#3f3a41', sw=1.8, sop=0.8),
              path(arc(cx, cy, 20.5, 25, 150), stroke='#f3f0f3', sw=1.5, sop=0.6)]
    s += opening(335, 535.5, 38, 36, 12) + opening(594.5, 535.5, 36, 36, 12)
    # lip of the pressure-pad window
    s += [path('M392 545 V521 Q393 517 398 517 H534 Q539 518 540 522 V545', stroke='#e9e5e9', sw=2.2, sop=0.65),
          line(400, 523.5, 532, 523.5, '#1a171b', 3, 0.6), line(388, 512.5, 544, 512.5, '#f4f1f4', 1.4, 0.4)]
    # arrow and frame moulded beside the right roller
    s += [rect(784, 462, 102, 50, 'none', 3, stroke='#453f46', sw=1.5, sop=0.5),
          path('M787 466 L819 491 L811 497 L787 510 Z', '#efecef', fop=0.3, stroke='#4b454c', sw=1.2, sop=0.5),
          path('M830 469 q10 -4 12 4 l-6 2 q-1 6 -8 6 q-3 -8 2 -12 Z', '#f8f6f8', op=0.75)]
    # small brackets over the rollers
    for x in (36, 883):
        s += [line(x, 424 + 1.5, x + 2, 424 + 1.5, '#222', 1, 0.1),
              rect(x - 12 if x > 500 else x - 12, 452, 40, 16, '#dcd8dd', 2, op=0.16),
              line(x - 13, 452, x + 29, 452, '#fbfafb', 2.4, 0.8),
              circle(x - 11 if x > 500 else x + 27, 455, 2.6, '#1d1a1e', op=0.85)]
    # the glass of the rollers' windows
    for cx, cy in ((97, 527), (833, 525.5)):
        s += [circle(cx, cy, 46, 'url(#fr_lit)', op=0.22), crescent(cx, cy, 33, 195, 285, 7, '#ffffff', 0.18),
              crescent(cx, cy, 35, 20, 130, 6, '#1d181f', 0.18), crescent(cx, cy, 11, 180, 330, 2, '#ffffff', 0.35)]
    # stamp in the moulding above the openings
    for i in range(22):
        s.append(rect(round(305 + i * 4.3 + rng.uniform(-0.5, 0.5), 1), round(416.5 + rng.uniform(-1, 1), 1),
                      3.2, round(rng.uniform(2, 5), 1), '#d9d3d2', op=round(rng.uniform(0.04, 0.12), 2)))
    # foot of the shell
    s += [line(30, 579.5, 898, 579.5, '#2a262b', 3.2, 0.48), line(34, 576, 140, 576, '#e9e5e9', 1.2, 0.5),
          rect(141, 578.5, 642, 5, '#d9d5d9', op=0.26)]
    return s


def surface(rng):
    s = []
    for y, x0, x1, strength in ((14, 130, 800, 0.8), (55, 70, 860, 0.5), (184, 30, 900, 0.14),
                                (343, 30, 900, 0.14), (445, 190, 740, 0.7), (581, 40, 890, 0.4)):
        x = x0
        while x < x1:
            n = rng.uniform(10, 80)
            if rng.random() < 0.5:
                s.append(sliver(x, y, min(x + n, x1), y + rng.uniform(-0.3, 0.5), rng.uniform(0.7, 1.5), '#ffffff',
                                strength * rng.uniform(0.35, 1)))
            x += n + rng.uniform(4, 34)
    for x, y, dx, dy, op in ((210, 96, 46, -3, 0.2), (330, 132, 4, 40, 0.16), (300, 150, 30, 3, 0.18),
                             (560, 130, 24, 20, 0.14), (742, 300, 31, 42, 0.14), (100, 118, 12, -26, 0.12),
                             (812, 486, 40, -7, 0.25), (210, 500, 52, -4, 0.18), (620, 470, 38, 5, 0.18),
                             (850, 96, 10, 30, 0.2), (392, 306, 5, 46, 0.1), (196, 420, 70, 4, 0.14)):
        s.append(path(f'M{x} {y} q{dx / 2} {dy / 2 + 2} {dx} {dy}', stroke='#ffffff', sw=0.65, sop=op, cap='round'))
    for _ in range(90):
        x, y = rng.uniform(14, 914), rng.uniform(12, 576)
        s.append(circle(round(x, 1), round(y, 1), round(rng.uniform(0.3, 0.8), 1),
                        '#ffffff' if rng.random() < 0.55 else '#141016', op=round(rng.uniform(0.15, 0.5), 2)))
    s.append(circle(750.5, 106.5, 2.1, '#3b3438', op=0.9))
    return s


def glare(name, color):
    """How the window reflection varies from wall to wall; weak over the hub openings, so the teeth read."""
    stops = ((27, 0.55), (74, 1), (142, 0.72), (196, 0.62), (226, 0.2), (268, 0.14), (312, 0.22), (346, 0.62),
             (410, 1), (468, 0.72), (548, 0.94), (606, 0.6), (624, 0.22), (660, 0.14), (700, 0.24), (736, 0.66),
             (826, 1), (872, 0.86), (911, 0.62))
    return lin(name, [(round((x - 27) / 884, 3), color, op) for x, op in stops], 0, 0, 1, 0)


def front():
    rng = random.Random(9090)
    defs = (lin('fr_gold', [(0, '#fefbd6', 1), (0.5, '#f8f0bb', 1), (1, '#e9dc9d', 1)], 0, 0, 0.3, 1)
            + lin('fr_band', [(0, '#dcd7d8', 0.5), (0.25, '#d6d1cf', 0.52), (0.55, '#ded9da', 0.66),
                              (0.75, '#f4eef0', 0.72), (1, '#f7f3f5', 0.82)], 0, 0, 1, 0)
            + lin('fr_hole', [(0, '#6b666b', 1), (0.5, '#8d888d', 1), (1, '#aaa5aa', 1)])
            + rad('fr_lit', [(0, '#e9e4e2', 1), (1, '#e9e4e2', 0)])
            + rad('fr_dome', [(0, '#6a6770', 1), (1, '#2a272d', 1)], '0.4', '0.35', '0.7')
            + rad('fr_shade', [(0, '#2c2632', 1), (0.55, '#2c2632', 0.5), (1, '#2c2632', 0)])
            + lin('fr_drop', [(0, '#221d26', 0.75), (0.45, '#221d26', 0.3), (1, '#221d26', 0)])
            + lin('fr_sheet', [(0, '#ffffff', 0.7), (0.5, '#ffffff', 0.1), (1, '#ffffff', 0.4)], 0, 0, 0.5, 1)
            + glare('fr_glare', '#fffdfd') + glare('fr_glare_dim', '#dcd8da')
            + f'<clipPath id="fr_body"><path d="{OUTLINE}"/></clipPath>')
    s = (liner_edge() + haze(rng) + clouds(rng) + stripes() + seams() + walls() + top_edge() + bay(rng)
         + texture(rng))
    s += [mirrored_tdk(), swirl(), logo_d(), logo_tdk(), logo_90(), iec_line(),
          pale_text('NORMAL POSITION', 520.5, 703, 162, 15),
          pale_text('DYNAMIC CASSETTE LOW NOISE HIGH OUTPUT', 206, 732, 387, 17.4, 'Arial Bold.ttf', '#1d1709', 0.75)]
    s += side_marks() + surface(rng)
    return svg(defs, [group(s, clip='fr_body')])


# ---------------------------------------------------------------- output
def main():
    layers = {'shell': shell(), 'pack': pack(), 'hub': hub(), 'hub_right': hub(clip_turn=95), 'hub_light': hub_light(), 'front': front()}
    build('tdk_d', layers, hubs=HUBS, hub_r=HUB_R, pack_max=PACK_MAX_R, window=(14, 66, 900, 360, 0),
          drums=((68, 522), (860, 522)), drum_r=43, label=(214, 428, 500, 56), on_label=False, left_fill=0.95,
          hub_art=('hub', 'hub_right'))


if __name__ == '__main__':
    main()
