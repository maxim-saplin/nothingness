# /// script
# dependencies = ["fonttools"]
# ///
"""Vector layers of the "Maxell SX II 90" cassette: tinted clear shell, oval window, gold print.

All geometry is in the 928x586 space of the rectified photo.

Stacking: shell (the clear body, what is printed on its back, rollers and the
holes seen through), tape, packs, bore (the light through the spool holes),
hubs, hub light (the silver collar), front (glare, mouldings, print, screws).
"""
import math
import random

from art import H, W, arc, build, circle, fitted_text, grain, group, line, path, rect, sliver, svg
from svg_util import lin, rad, text_path, text_width

HUBS = ((272, 264), (658, 265))
HUB_R = 98
PACK_MIN_R, PACK_MAX_R = 100, 238
LEFT_FILL = 0.855
DRUMS = ((100.5, 529.5), (828.5, 528.5))
DRUM_R = 38
WINDOW = (14, 14, 900, 436, 22)

OUTLINE = 'M22 0 H906 Q928 0 928 22 V564 Q928 586 906 586 H22 Q0 586 0 564 V22 Q0 0 22 0 Z'
OVAL = ('M240 44 H682 C790 44 864 138 864 246 C864 330 838 396 790 438 '
        'M240 44 C130 46 48 140 48 250 C48 336 84 402 140 438')


def poly(points, fill, op=None, **kw):
    return path('M' + ' L'.join(f'{x} {y}' for x, y in points) + ' Z', fill, op=op, **kw)


def capsule(d, w, color, op):
    """A moulded slot: two walls and a pale floor."""
    return [path(d, stroke=color, sw=w, sop=op, cap='round'),
            path(d, stroke='#d3d9dd', sw=w - 4, sop=0.85, cap='round')]


def edge(d, dark=1.6, op=0.5, light=0.75, dx=1.6, dy=1.6):
    """A moulded step in clear plastic: a dark line and its bright lip."""
    return [path(d, stroke='#3f4a4e', sw=dark * 2.6, sop=round(op * 0.16, 2), cap='round'),
            path(d, stroke='#3f4a4e', sw=dark, sop=op, cap='round'),
            path(d, stroke='#f6f8f8', sw=dark, sop=light, cap='round',
                 extra=f'transform="translate({dx} {dy})"')]


def hole(cx, cy, w, h, rx):
    return rect(cx - w / 2, cy - h / 2, w, h, '#fbfcfc', rx)


ROUND_HOLES = ((246, 553.5), (686, 554))
SQUARE_HOLES = ((338.5, 538.5), (594.5, 539))


# ---------------------------------------------------------------- the maxell logo
def maxell(fill, extra=''):
    """Squared lowercase lettering; baseline 284, x from 67.5 to 192."""
    letters = [
        'M67.5 284 V259.5 H94 Q99.5 259.5 99.5 265 V284 H92.5 V266.5 H86.8 V284 H80.2 V266.5 H74.5 V284 Z',
        'M102.5 259.5 H119 Q124.5 259.5 124.5 265 V284 H106 Q101.5 284 101.5 279.5 V274.5 Q101.5 270 106 270 '
        'H117.5 V266 H102.5 Z M108.5 275.5 V278.5 H117.5 V275.5 Z',
        'M126 259.5 H134.3 L137 265.5 L139.7 259.5 H148 L141.2 271.7 L148.3 284 H140 L137 277.5 L134 284 '
        'H125.7 L132.8 271.7 Z',
        'M154.5 259.5 H168 Q173.5 259.5 173.5 265 V275 H157 V278 H173 V284 H155 Q150 284 150 279 V264 '
        'Q150 259.5 154.5 259.5 Z M157 265.5 V269.8 H166.5 V265.5 Z',
        'M176 254 H182.6 V284 H176 Z',
        'M185.8 254 H192.4 V284 H185.8 Z']
    return [path(d, fill, extra=f'fill-rule="evenodd" {extra}') for d in letters]


# ---------------------------------------------------------------- back of the shell
def smear(d, transform, color='#59524e', op=0.2):
    """Print on the far side of the shell: soft blobs in the shape of mirrored lettering."""
    s = []
    for dx, dy, sw, o in ((0, 1.6, 5.5, 0.34), (3.2, -1.4, 3.6, 0.42), (-3, -0.6, 3.6, 0.36)):
        s.append(group([path(d, stroke=color, sw=sw, sop=round(op * o * 1.6, 3))],
                       f'translate({dx} {dy}) {transform}'))
    s.append(group([path(d, color, fop=round(op * 0.55, 3))], transform))
    return s


def mirrored(text, font, x0, x1, baseline, cap, op):
    size = cap / 0.716
    sx = (x1 - x0) / text_width(text, font, size)
    return smear(text_path(text, font, size), f'translate({x1} {baseline}) scale({-sx:.4f} 1)', op=op)


def roller(cx, cy):
    s = [circle(cx, cy, 44, '#e4e8ea', op=0.55),
         circle(cx, cy, 38, '#d2d4d2'),
         circle(cx, cy, 38, stroke='#5d6768', sw=1.6, sop=0.6),
         circle(cx, cy, 33.5, stroke='#eceeeb', sw=4, sop=0.5),
         circle(cx, cy, 29, '#85857f', op=0.78),
         circle(cx, cy, 29, stroke='#5f625e', sw=2, sop=0.6),
         circle(cx, cy, 14, '#6a6d69'),
         circle(cx, cy, 14, stroke='#b9bbb6', sw=2.4),
         circle(cx + 1, cy - 1, 6, '#4d5350'),
         path(arc(cx, cy, 22, 185, 285), stroke='#eef0ee', sw=2.4, sop=0.5, cap='round'),
         path(arc(cx, cy, 30.5, 20, 120), stroke='#f8f9f7', sw=2, sop=0.6, cap='round')]
    for a in range(20, 360, 60):
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.append(line(round(cx + 16 * c, 1), round(cy + 16 * n, 1), round(cx + 26 * c, 1), round(cy + 26 * n, 1),
                      '#b4b6b1', 2.2, 0.55))
    return s


def shell():
    defs = (f'<clipPath id="sh_body"><path d="{OUTLINE}"/></clipPath>'
            + lin('sh_base', [(0, '#bfc5c7', 1), (0.18, '#cbd0d4', 1), (0.5, '#cfd3db', 1), (0.72, '#c3cad1', 1),
                              (1, '#bbc2c9', 1)])
            + rad('sh_light', [(0, '#e6e8ee', 1), (1, '#e6e8ee', 0)])
            + rad('sh_dim', [(0, '#5f6d70', 1), (1, '#5f6d70', 0)]))
    glow = lambda x, y, rx, ry, g, op: f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{g})" opacity="{op}"/>'
    s = [rect(0, 0, W, H, 'url(#sh_base)'),
         glow(520, 300, 130, 260, 'sh_light', 0.8), glow(720, 90, 200, 90, 'sh_light', 0.5),
         glow(0, 300, 90, 330, 'sh_dim', 0.35), glow(928, 300, 90, 330, 'sh_dim', 0.35),
         glow(80, 90, 130, 110, 'sh_dim', 0.2), glow(870, 420, 90, 130, 'sh_dim', 0.14),
         # the clear disc the reels run in
         circle(*HUBS[0], 243, '#dde1e4', op=0.22), circle(*HUBS[1], 222, '#dde1e4', op=0.22)]

    # print on the back of the shell, seen mirrored
    s += mirrored('Tinted Oval Window Cassette Shell', 'Arial Bold.ttf', 398, 632, 95, 15, 0.52)
    s += mirrored('POSITION\u00b7HIGH', 'Arial.ttf', 400, 545, 119, 15, 0.46)
    s += mirrored('SXII90', 'Times New Roman.ttf', 415, 552, 397, 42, 0.17)
    s += smear(' '.join(['M67.5 284 V262 H99 V284 M83 284 V264', 'M103 262 H124 V284 H103 V272 H124',
                         'M127 261 L148 283 M148 261 L127 283', 'M173 282 H152 V262 H173 V272 H154',
                         'M179 255 V284', 'M189 255 V284']),
               'translate(937.7 2) scale(-1.1 0.92) translate(0 22)', '#3f3d3c', 0.55)

    # the head opening behind the bay: light passes straight through its middle
    s += [poly(((178, 450), (748, 450), (772, 586), (154, 586)), '#dfe3e7', op=0.5),
          rect(182, 462, 562, 50, '#eef0f3', op=0.4)]
    for cx, cy in ROUND_HOLES:
        s.append(hole(cx, cy, 43, 43, 21.5))
    for cx, cy in SQUARE_HOLES:
        s.append(hole(cx, cy, 38, 40, 13))
    # pressure pad and its spring
    s += [rect(380, 524, 168, 9, '#8c9497', 3, op=0.75),
          path('M385 533 L398 558 M543 533 L530 558', stroke='#5b6569', sw=3, sop=0.5),
          rect(441, 553, 50, 20, '#b9bcbc', 2, op=0.8),
          rect(448, 558, 37, 5, '#4a3a2c', 1, op=0.85), rect(448, 567, 37, 5, '#5d4a38', 1, op=0.75)]
    for cx, cy in DRUMS:
        s += roller(cx, cy)
    return svg(defs, [group(s, clip='sh_body')])


# ---------------------------------------------------------------- tape pack
def pack():
    """Wound tape: blue-black, barely any sheen, a thin lit rim."""
    defs = rad('pk_face', [(0, '#10131d', 1), (0.9, '#0a0d17', 1), (0.985, '#090b13', 1), (1, '#1a1c25', 1)])
    s = [circle(100, 100, 100, 'url(#pk_face)')]
    for mid, half, color, op in ((210, 28, '#8f93a8', 0.022), (238, 10, '#a3a7ba', 0.018), (40, 22, '#8f93a8', 0.012),
                                 (145, 18, '#000000', 0.08), (330, 14, '#000000', 0.06)):
        for k in (1, 0.72, 0.46, 0.22):
            a0, a1 = (math.radians(mid + sign * half * k) for sign in (-1, 1))
            s.append(path(f'M100 100 L{100 + 99 * math.cos(a0):.2f} {100 + 99 * math.sin(a0):.2f} '
                          f'A99 99 0 0 1 {100 + 99 * math.cos(a1):.2f} {100 + 99 * math.sin(a1):.2f} Z',
                          color, fop=op))
    s += [circle(100, 100, 99.5, stroke='#c9cdd6', sw=0.5, sop=0.16),
          path(arc(100, 100, 99.2, 150, 250), stroke='#e8eaf0', sw=0.6, sop=0.22)]
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- hubs
def bore():
    """The white table seen through the spool holes."""
    defs = rad('br_seen', [(0, '#ffffff', 1), (0.72, '#fefefe', 1), (1, '#dcdcda', 1)])
    return svg(defs, [circle(cx, cy, 54, 'url(#br_seen)') for cx, cy in HUBS])


def ring(r0, r1, fill, op):
    """Annulus around the hub sprite's centre."""
    d = ''.join(f'M{100 - r} 100 a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0 Z' for r in (r1, r0))
    return path(d, fill, fop=op, extra='fill-rule="evenodd"')


def hub(slot):
    """Rotating sprite: white flange, the tape-clip window at `slot` degrees and six teeth."""
    c = (100, 100)
    s = [ring(64, 100, '#c6c8c0', 0.66),
         circle(*c, 99.2, stroke='#e6e7e0', sw=1.4, sop=0.45),
         circle(*c, 95, stroke='#8d8f88', sw=6, sop=0.18),
         circle(*c, 80, stroke='#d9dbd3', sw=16, sop=0.1)]
    # the clip window: three bright openings and the thin walls round them
    clip = [path('M168 88 Q172 100 168 112 L178 114 Q183 100 178 86 Z', '#3a3d3a', fop=0.35)]
    for y, h in ((84.5, 7), (94.5, 13), (110.5, 6)):
        clip.append(rect(172 - (1 if h > 10 else 0), y, 9, h, '#f4f5f0', 2.5, op=0.85))
    clip += [path('M164 82 Q169 100 164 118', stroke='#55584f', sw=1.6, sop=0.45),
             path('M186 80 Q192 100 186 120', stroke='#eef0e8', sw=1.4, sop=0.6)]
    s.append(group(clip, f'rotate({slot} 100 100)'))
    s += [ring(48, 64, '#a9aba3', 0.82), ring(45.5, 55, '#d2d3cd', 0.95)]
    for k in range(6):
        tooth = [path('M93.2 51 L106.8 51 L106 63.2 Q106 64.6 104.6 64.6 L95.4 64.6 Q94 64.6 94 63.2 Z',
                      '#c3bfb8', stroke='#8b857e', sw=0.9),
                 rect(95.6, 59.5, 8.8, 4, '#a59d96', 1),
                 line(95.4, 53, 96, 62, '#eeece6', 1.4, 0.8)]
        s.append(group(tooth, f'rotate({60 * k} 100 100)'))
    return svg('', s, '0 0 200 200')


def hub_light():
    """The silver collar round the bore and the highlights that stay put."""
    c = (100, 100)
    defs = (lin('hl_ring', [(0, '#f6f7f2', 0.95), (0.4, '#f6f7f2', 0.3), (0.7, '#f6f7f2', 0.25),
                            (1, '#f6f7f2', 0.9)], 0.15, 0, 0.85, 1))
    s = [circle(*c, 66.5, stroke='#e9ebe4', sw=1.6, sop=0.35),
         circle(*c, 64, stroke='#5e615a', sw=2.4, sop=0.7),
         circle(*c, 60.8, stroke='#d5d6cf', sw=4, sop=0.85),
         circle(*c, 60.8, stroke='url(#hl_ring)', sw=2.2),
         circle(*c, 57.2, stroke='#53564f', sw=2.6, sop=0.72),
         circle(*c, 54.4, stroke='url(#hl_ring)', sw=2.4),
         circle(*c, 47, stroke='#9a9b95', sw=1, sop=0.45)]
    for r, a0, a1, sw, op in ((60.8, 195, 262, 2, 0.95), (54.4, 30, 105, 1.8, 0.9), (97, 200, 250, 1, 0.35),
                              (88, 25, 70, 0.8, 0.18)):
        s.append(path(arc(*c, r, a0, a1), stroke='#ffffff', sw=sw, sop=op, cap='round'))
    rng = random.Random(5)
    for tone, op in (('#f4f5ee', 0.22), ('#3c3d38', 0.14)):
        d = ''
        for _ in range(180):
            r, a = rng.uniform(68, 97), rng.uniform(0, 2 * math.pi)
            d += f'M{100 + r * math.cos(a):.1f} {100 + r * math.sin(a):.1f}h{rng.choice((0.8, 1.2, 1.8))}'
        s.append(path(d, stroke=tone, sw=1, sop=op))
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- front
def glare():
    """The sky in the upper half of the shell: it turns the packs there from black to slate."""
    return [rect(15, 12, 898, 300, 'url(#fr_sky)', 18),
            rect(15, 12, 898, 300, 'url(#fr_violet)', 18),
            path('M66 420 C40 340 44 210 96 132 C64 240 66 330 92 424 Z', '#ffffff', fop=0.08),
            path('M840 110 C882 170 894 280 862 372 C870 270 862 180 840 110 Z', '#ffffff', fop=0.1)]


def mouldings():
    s = []
    # the oval window, doubled by the plastic's thickness
    s += edge(OVAL, 1.4, 0.34, 0.7, 0, 2.2)
    s += [path('M242 52 H680 C782 52 854 142 854 246 C854 322 830 386 790 424', stroke='#48555a', sw=0.9, sop=0.22),
          path('M240 52 C136 54 58 142 58 250 C58 328 90 392 136 428', stroke='#48555a', sw=0.9, sop=0.14)]
    # the rings behind the reels
    s += [path(arc(*HUBS[0], 232, 205, 320), stroke='#e9ecee', sw=1.2, sop=0.28),
          path(arc(*HUBS[1], 212, 325, 45), stroke='#46545a', sw=1.1, sop=0.24),
          path(arc(*HUBS[1], 205, 10, 50), stroke='#46545a', sw=1.6, sop=0.3)]
    # label recess
    for d, dy in (('M120 122 H806 V201 H796', 1), ('M120 122 V199 H330 M598 199 H806', -1)):
        s += [path(d, stroke='#2f383d', sw=1.1, sop=0.3),
              path(d, stroke='#f2f4f6', sw=1.1, sop=0.28, extra=f'transform="translate({dy * 1.6} 1.6)"')]
    s += [line(330, 199, 598, 199, '#20262b', 1.4, 0.36), line(330, 201.2, 598, 201.2, '#eef1f3', 1, 0.25),
          path('M796 128 V190', stroke='#46545a', sw=1, sop=0.3)]
    # level marks between the reels
    for x in (370.5, 394.2, 418, 441.6, 465.2, 489, 512.8, 536, 559.5):
        s += [line(x, 222, x, 314, '#2b3338', 2.2, 0.26, 'round'),
              line(x + 1.3, 224, x + 1.3, 312, '#eef0f4', 1.4, 0.24, 'round'),
              circle(x + 0.4, 313, 1.7, '#d8dce2', op=0.45)]
    # the ribs running from the window down to the rollers
    for d, d2 in (('M18 176 C24 330 34 410 60 470', 'M24 196 C30 320 38 392 56 444'),
                  ('M908 180 C904 330 894 420 868 478', 'M900 200 C897 320 890 392 872 446')):
        s += edge(d, 1.3, 0.34, 0.6, 1.8, 0)
        s.append(path(d2, stroke='#44525a', sw=0.8, sop=0.2))
    for d in ('M22 404 Q40 446 88 482', 'M907 400 Q890 446 840 482'):
        s += capsule(d, 14, '#647277', 0.7)
    for x, y in ((47.5, 486), (882, 486.5)):
        s += [circle(x, y, 10.5, '#485358', op=0.85), circle(x, y, 10.5, stroke='#2c3538', sw=1.2, sop=0.6)]
    for d in ('M51 520 C48 496 62 478 90 478', 'M877 520 C880 496 866 478 838 478'):
        s += [path(d, stroke='#3a474c', sw=1.2, sop=0.55)]
    s += [path('M50 486 V520', stroke='#3a474c', sw=0.9, sop=0.3), path('M880 487 V520', stroke='#3a474c', sw=0.9, sop=0.3)]
    return s


def frame():
    s = [path(OUTLINE, stroke='#4c585a', sw=5),
         # side and top walls seen edge on
         rect(2, 12, 11, 562, '#56656a', 3, op=0.6), rect(915, 12, 11, 562, '#56656a', 3, op=0.6),
         rect(13, 60, 4, 470, '#dfe5e7', op=0.55), rect(910, 60, 4, 470, '#dfe5e7', op=0.55),
         line(18, 58, 18, 528, '#56656a', 1.4, 0.5), line(909, 58, 909, 528, '#56656a', 1.4, 0.5),
         rect(10, 1, 908, 9, '#37413f', 3, op=0.9), rect(160, 9, 607, 6, '#43555a', op=0.55),
         line(162, 17, 766, 17, '#eef2f3', 1.4, 0.65), line(12, 2.5, 916, 2.5, '#b7c0c0', 1, 0.45),
         rect(2, 150, 5, 70, '#dfe5e7', 2, op=0.45), rect(921, 250, 5, 90, '#dfe5e7', 2, op=0.35)]
    # stepped write-protect corners
    left = 'M58 7 H160 V32 H124 V51 H58 Z'
    right = 'M766 7 H868 V52 H803 V33 H766 Z'
    for d in (left, right):
        s += [path(d, '#dde2e5', fop=0.5),
              path(d, stroke='#33433f', sw=9, sop=0.12),
              path(d, stroke='#3c4b49', sw=3.4, sop=0.72),
              path(d, stroke='#eef2f3', sw=1.2, sop=0.75, extra='transform="translate(2.4 2.6)"')]
    s += [path('M16 8 H58 V51 H124 V32 H162 V9', stroke='#46565a', sw=5, sop=0.5),
          path('M912 8 H869 V53 H802 V34 H765 V9', stroke='#46565a', sw=5, sop=0.5),
          path('M16 60 H52 L62 52 H122', stroke='#46565a', sw=1.4, sop=0.5),
          path('M912 61 H874 L866 54 H804', stroke='#46565a', sw=1.4, sop=0.5),
          rect(72, 12, 76, 14, '#f2f4f5', 2, op=0.35), rect(778, 12, 78, 14, '#f2f4f5', 2, op=0.3)]
    # the small hole under the top edge
    s += [circle(464.5, 93.5, 12.5, '#aeb4b4', op=0.7), circle(464.5, 93.5, 9.5, '#23282b', op=0.9),
          path(arc(464.5, 93.5, 11.5, 30, 160), stroke='#f4f6f6', sw=1.4, sop=0.7)]
    return s


def screw(cx, cy, r, slot):
    s = [circle(cx, cy, r + 8, '#5f6e70', op=0.5),
         circle(cx, cy, r + 8, stroke='#2f3b3d', sw=1.2, sop=0.45),
         path(arc(cx, cy, r + 6, 20, 150), stroke='#e4eaeb', sw=1.8, sop=0.6, cap='round'),
         circle(cx, cy, r + 3, '#121618'),
         circle(cx, cy, r - 1, '#1d2023', stroke='#060708', sw=2),
         path(arc(cx, cy, r + 1, 190, 300), stroke='#7d878a', sw=1.4, sop=0.7, cap='round'),
         circle(cx, cy, r * 0.62, '#2b2e31')]
    for a in (slot, slot + 90):
        dx, dy = r * 0.56 * math.cos(math.radians(a)), r * 0.56 * math.sin(math.radians(a))
        s += [line(round(cx - dx, 1), round(cy - dy, 1), round(cx + dx, 1), round(cy + dy, 1), '#030303', 4, 1, 'round'),
              line(round(cx - dx + 0.8, 1), round(cy - dy + 1.6, 1), round(cx + dx + 0.8, 1),
                   round(cy + dy + 1.6, 1), '#6a7174', 1, 0.45, 'round')]
    s.append(path(arc(cx, cy, r * 0.76, 200, 260), stroke='#a8b0b3', sw=1.6, sop=0.55, cap='round'))
    return s


def bay():
    body = 'M176 446 H749 L779 586 H150 Z'
    s = [path(body, '#c2cad0', fop=0.14)]
    rng = random.Random(31)
    # fine ribs across the clear face
    for y, op in ((466, 0.24), (472, 0.4), (481, 0.3), (489, 0.45), (494, 0.22), (504, 0.35), (529, 0.25),
                  (546, 0.3), (561, 0.2), (574, 0.3)):
        x0, x1 = 176 - (y - 446) * 0.18, 750 + (y - 446) * 0.2
        s += [line(round(x0 + rng.uniform(0, 12), 1), y, round(x1 - rng.uniform(0, 12), 1), y, '#39444c', 1.1, op),
              line(round(x0 + 8, 1), y + 1.8, round(x1 - 8, 1), y + 1.8, '#f5f7f9', 1.1, round(op, 2))]
    # outer walls
    s += [path(body, stroke='#1f282c', sw=7, sop=0.22),
          path('M150 586 L176 447 H749 L779 586', stroke='#222a2f', sw=4, sop=0.82),
          path('M160 586 L185 456 H740 L768 586', stroke='#2b353a', sw=1.8, sop=0.6),
          path('M155 586 L181 452 H744 L773 586', stroke='#e9eef0', sw=1.6, sop=0.65),
          path('M180 452 L160 556', stroke='#20282c', sw=6, sop=0.5),
          path('M746 452 L766 556', stroke='#20282c', sw=7, sop=0.65)]
    # the shadowed lip where the window ends
    s += [path('M148 436 H776', stroke='#1c232b', sw=2, sop=0.35),
          rect(168, 444, 590, 9, '#151b22', 1, op=0.7), line(172, 455.5, 752, 455.5, '#f2f4f6', 1.6, 0.7),
          path('M190 458 H362 Q330 476 262 474 Q214 474 190 458 Z', '#0c1016', fop=0.7),
          path('M214 462 H330 Q300 482 250 480 Z', '#0c1016', fop=0.28)]
    for x0, x1 in ((186, 262), (300, 352), (430, 500), (602, 690)):
        s.append(line(x0, 440, x1, 440, '#f4f6f8', 2, 0.55))
    # struts
    for x0, y0, x1, y1 in ((317, 456, 331, 520), (619.5, 448, 607.5, 520)):
        s += [line(x0, y0, x1, y1, '#37454c', 9, 0.5), line(x0 - 3.5, y0, x1 - 3.5, y1, '#1e282e', 1.4, 0.6),
              line(x0 + 2, y0, x1 + 2, y1, '#dfe5e8', 1.4, 0.5)]
    # the dark ledge, broken round the holes
    s += [path('M166 520 H300 L312 515 H356 L366 520 H378 L390 513 H540 L552 520 H566 L576 515 H616 '
               'L628 520 H762', stroke='#141b20', sw=6.5, sop=0.88),
          path('M170 527 H296 M372 527 H560 M634 527 H758', stroke='#eef2f4', sw=1.4, sop=0.55)]
    for d in ('M214 522 H284 L292 532 L300 560 H290 L282 536 L272 530 H222 L214 538 Z',
              'M716 522 H650 L642 532 L636 560 H646 L652 536 L662 530 H708 L716 538 Z'):
        s.append(path(d, '#151c20', fop=0.7))
    # hole rims
    for cx, cy in ROUND_HOLES:
        s += [circle(cx, cy, 22, stroke='#4c585e', sw=1.6, sop=0.6),
              path(arc(cx, cy, 24.5, 200, 340), stroke='#1c2327', sw=2.4, sop=0.45)]
    for cx, cy in SQUARE_HOLES:
        s += [rect(cx - 20, cy - 21, 40, 42, 'none', 14, stroke='#4c585e', sw=1.6, sop=0.65),
              rect(cx - 26, cy - 26, 52, 53, 'none', 18, stroke='#4c585e', sw=2, sop=0.45),
              rect(cx - 23, cy - 24, 46, 48, 'none', 16, stroke='#f4f6f8', sw=2, sop=0.5)]
    # pressure-pad cradle
    s += [path('M378 586 V528 Q378 524 384 524 H544 Q550 524 550 528 V586', stroke='#57656b', sw=2, sop=0.6),
          path('M395 586 V540 H534 V586', stroke='#3f4b51', sw=2, sop=0.5),
          rect(397, 528, 132, 9, '#e9edef', 3, op=0.45),
          circle(385, 549, 5, '#1a2226', op=0.75), circle(547, 548, 5, '#1a2226', op=0.75),
          rect(380, 541, 9, 26, '#2a353a', 2, op=0.5), rect(540, 541, 9, 26, '#2a353a', 2, op=0.5)]
    # bottom tabs
    for x0, x1 in ((282, 312), (356, 400), (532, 564), (628, 661)):
        s.append(rect(x0, 578, x1 - x0, 8, '#1d2428', op=0.82))
    s += [line(160, 576, 770, 576, '#f1f4f5', 1.4, 0.5), line(300, 572, 372, 572, '#3a454a', 1, 0.4)]
    # cavity numbers, moulded rings
    for x, y, text, x0, x1, flip in ((196, 558, '010', 185, 207, True), (734, 558, 'OM', 722, 745, False)):
        s += [circle(x, y, 17, stroke='#69757a', sw=1.4, sop=0.5), circle(x + 1, y + 1.4, 17, stroke='#f4f6f7', sw=1, sop=0.55)]
        size = 13 / 0.716
        sx = (x1 - x0) / text_width(text, 'Arial.ttf', size)
        t = f'translate({x1 if flip else x0} {y + 6}) scale({-sx if flip else sx:.4f} 1)'
        s.append(group([path(text_path(text, 'Arial.ttf', size), stroke='#5c686d', sw=1, sop=0.5)], t))
    # centre screw
    s += [circle(464.5, 489, 23, '#69767a', op=0.8), circle(464.5, 489, 23, stroke='#222a2d', sw=2, sop=0.75),
          path(arc(464.5, 489, 20.5, 20, 160), stroke='#dbe2e4', sw=2, sop=0.65),
          circle(464.5, 489, 17, '#101315'), circle(464.5, 489, 11, '#08090a', stroke='#33393c', sw=2),
          path(arc(464.5, 489, 13.5, 195, 285), stroke='#8b9497', sw=1.6, sop=0.7, cap='round'),
          line(459, 485, 470, 493, '#000000', 3.4, 1, 'round'), line(460, 494, 469, 484, '#000000', 3.4, 1, 'round'),
          rect(461, 448, 7, 20, '#37454c', op=0.6)]
    return s


def printed(text, font, x0, x1, baseline, cap, color, shadow='#2a2422'):
    """Gold print on the front of the shell, with its shadow on the tape behind."""
    at = lambda dx, dy: ((x0 + dx, baseline + dy), (x1 + dx, baseline + dy))
    return [fitted_text(text, font, *at(1.6, 2), cap, shadow, halo=False, op=0.5),
            fitted_text(text, font, *at(0, 0), cap, color, halo=False)]


def lettering():
    s = printed('Tinted Oval Window Cassette Shell', 'Arial Bold.ttf', 293, 646, 86, 16, '#93867c')
    s += printed('POSITION\u00b7HIGH', 'Arial.ttf', 383.5, 547.5, 112, 17, '#8b7f76')
    s += printed('SX', 'Times New Roman.ttf', 389, 452.5, 396, 44, '#ac9988')
    s += printed('II', 'Times New Roman.ttf', 455, 487, 396, 44, '#ac9988')
    s += printed('90', 'Times New Roman.ttf', 500, 544, 396, 43, '#a8947f')

    s.append(group(maxell('#241d1a', 'fill-opacity="0.5"'), 'translate(1.6 2)'))
    s += maxell('#bcada2')

    # side A
    s += [circle(820.5, 268.8, 27, '#93806f', op=0.94),
          path('M816.6 247.5 H824.2 L837.4 284.5 H828.8 L826.2 276 H814.4 L811.6 284.5 H803.6 Z '
               'M816.6 268.6 H824.2 L820.4 255.5 Z', '#e2ded9', extra='fill-rule="evenodd"')]
    return s


def wear():
    rng = random.Random(9)
    s = []
    for color, n, op in (('#ffffff', 260, 0.3), ('#1d2226', 200, 0.22)):
        d = ''.join(f'M{rng.uniform(14, 914):.1f} {rng.uniform(14, 576):.1f}h{rng.choice((0.8, 1.1, 1.6))}'
                    for _ in range(n))
        s.append(path(d, stroke=color, sw=1.1, sop=op))
    for x0, y0, x1, y1, op in ((150, 405, 196, 372, 0.3), (700, 150, 742, 118, 0.25), (96, 150, 122, 128, 0.3),
                               (580, 318, 603, 334, 0.35), (330, 470, 352, 462, 0.2)):
        s.append(sliver(x0, y0, x1, y1, 0.9, '#f4f6f8', op))
    s += grain(rng, (('#ffffff', 700, 12, 1, 0.09), ('#10141a', 700, 12, 1, 0.07)))
    return s


def front():
    defs = (f'<clipPath id="fr_body"><path d="{OUTLINE}"/></clipPath>'
            + lin('fr_sky', [(0, '#e9eaf2', 0.2), (0.55, '#e0e0ea', 0.25), (0.78, '#d6d4e2', 0.24),
                             (0.86, '#d6d4e2', 0.09), (1, '#d6d4e2', 0)])
            + lin('fr_violet', [(0, '#8a5f86', 0.03), (0.5, '#6e6a86', 0.03), (1, '#6e6a86', 0)], 0, 0, 1, 0))
    s = glare() + mouldings() + bay() + frame() + lettering()
    for x, y, r, a in ((31.5, 28, 16, 12), (896.5, 28, 16, 40), (32, 561, 14.5, 25), (899, 559.5, 14.5, 65)):
        s += screw(x, y, r, a)
    s += wear()
    return svg(defs, [group(s, clip='fr_body')])


def main():
    layers = dict(shell=shell(), pack=pack(), bore=bore(), hub=hub(204), hub_right=hub(128),
                  hub_light=hub_light(), front=front())
    build('maxell_sx', layers, hubs=HUBS, hub_r=HUB_R, pack_min=PACK_MIN_R, pack_max=PACK_MAX_R, window=WINDOW,
          drums=DRUMS, drum_r=DRUM_R, label=(204, 12, 520, 52), on_label=False, under_hubs=('bore',),
          left_fill=LEFT_FILL, hub_art=('hub', 'hub_right'))


if __name__ == '__main__':
    main()
