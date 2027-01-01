# /// script
# dependencies = ["fonttools"]
# ///
"""Hand-authored vector layers of the BASF Chrome Maxima II 90 cassette.

All geometry lives in the 928x586 space of the rectified photo. Shapes inside
`zoom(x, y, k)` use the pixels of that k-times view with its origin at (x, y).

Stacking order: shell (what shows through the window), tape packs, glass (clear
window and its scale), hubs, hub light, front (black frame and name plate).
"""
import math
import random

from art import H, W, arc, build, circle, crescent, group, path, rect, sliver, svg, zoom
from svg_util import lin, rad

HUBS = ((272, 269), (657, 275))
HUB_R = 98
PACK_MAX_R = 235

OUTLINE = ('M31 9 L897 8 Q919 9 919 31 L919 556 Q918 578 896 578 L31 578 Q9 577 9 555 '
           'L9 31 Q10 10 31 9 Z')
# the clear window: its outer edge cuts into the frame, the name plate cuts into it
HOLE = ((48, 83), (53, 77), (874, 77), (879, 82), (879, 458), (875, 462), (768, 462), (762, 457),
        (746, 383), (740, 376), (184, 376), (178, 381), (161, 457), (156, 462), (53, 462), (48, 457))


def poly(points):
    return 'M' + ' L'.join(f'{x} {y}' for x, y in points) + ' Z'


def stroke(d, color, sw, op=1.0, cap='round'):
    return path(d, stroke=color, sw=sw, sop=op, cap=cap)


def taper(p0, c, p1, width, color, op):
    """A quadratic curve that swells in the middle and dies out at both ends."""
    left, right = [], []
    for i in range(13):
        t = i / 12
        x, y = ((1 - t) ** 2 * p0[j] + 2 * (1 - t) * t * c[j] + t ** 2 * p1[j] for j in (0, 1))
        dx = (1 - t) * (c[0] - p0[0]) + t * (p1[0] - c[0])
        dy = (1 - t) * (c[1] - p0[1]) + t * (p1[1] - c[1])
        k = width / 2 * math.sin(math.pi * t) ** 0.6 / (math.hypot(dx, dy) or 1)
        left.append(f'{x - dy * k:.1f} {y + dx * k:.1f}')
        right.append(f'{x + dy * k:.1f} {y - dx * k:.1f}')
    return path('M' + ' L'.join(left + right[::-1]) + ' Z', color, op=round(op, 3))


def soft(p0, c, p1, width, color, op):
    """A feathered reflection or shade: three tapers stacked."""
    return [taper(p0, c, p1, width * k, color, op) for k in (1, 0.64, 0.32)]


def number(tenths):
    text = f'{tenths / 10:g}'
    return text.replace('0.', '.', 1) if text.startswith(('0.', '-0.')) else text


def join(*numbers):
    out = ''
    for n in map(number, numbers):
        out += n if not out or n.startswith('-') else ' ' + n
    return out


def strokes_d(marks):
    """Compact path data for many tiny polylines, each (x, y, ((dx, dy), ...)) in tenths."""
    d, px, py = [], 0, 0
    for x, y, steps in marks:
        line_to = join(*(v for step in steps for v in step))
        # pairs after a capital M would be absolute, so the first mark spells its line out
        d.append(f'm{join(x - px, y - py)} {line_to}' if d else f'M{join(x, y)}l{line_to}')
        px, py = x + sum(step[0] for step in steps), y + sum(step[1] for step in steps)
    return ''.join(d)


# ---------------------------------------------------------------- behind the window
def shell():
    defs = (f'<clipPath id="sh_body"><path d="{OUTLINE}"/></clipPath>'
            + lin('sh_back', [(0, '#3f4245', 1), (0.027, '#4a4b4e', 1), (0.031, '#6d6e70', 1), (0.3, '#78797b', 1),
                              (0.47, '#919391', 1), (0.57, '#b9b9b5', 1), (0.7, '#c8c8c3', 1),
                              (0.9, '#c6c8c5', 1), (1, '#babcb9', 1)], 48, 0, 880, 0).replace(
                                  '<linearGradient ', '<linearGradient gradientUnits="userSpaceOnUse" ')
            + lin('sh_low', [(0, '#6d6a66', 0), (1, '#6d6a66', 0.22)])
            + rad('sh_glow', [(0, '#dedbd3', 0.3), (1, '#dedbd3', 0)])
            + rad('sh_warm', [(0, '#79716f', 0.75), (0.5, '#7d7674', 0.45), (1, '#7d7674', 0)]))
    s = [rect(0, 0, W, H, '#292b30'),
         rect(44, 72, 840, 396, 'url(#sh_back)'),
         rect(44, 260, 840, 208, 'url(#sh_low)'),
         '<ellipse cx="655" cy="265" rx="170" ry="150" fill="url(#sh_glow)"/>',
         '<ellipse cx="535" cy="385" rx="140" ry="100" fill="url(#sh_warm)"/>',
         '<ellipse cx="775" cy="350" rx="90" ry="70" fill="url(#sh_warm)" opacity="0.5"/>']
    return svg(defs, [group(s, clip='sh_body')])


# ---------------------------------------------------------------- tape pack
def pack():
    defs = (rad('pk_face', [(0, '#4d4f54', 1), (0.9, '#4b4d52', 1), (0.985, '#46484d', 1), (1, '#4a4c51', 1)])
            + lin('pk_light', [(0, '#14161a', 0.18), (0.4, '#14161a', 0.03), (0.75, '#ffffff', 0),
                               (1, '#ffffff', 0.03)]))
    s = [circle(100, 100, 100, 'url(#pk_face)'), circle(100, 100, 100, 'url(#pk_light)')]
    for mid, spread, color, op in ((128, 34, '#aeb4bd', 0.014), (305, 28, '#aeb4bd', 0.011),
                                   (248, 30, '#0d0e11', 0.028), (52, 26, '#0d0e11', 0.018)):
        for k in (1, 0.72, 0.46, 0.22):
            a0, a1 = mid - spread * k, mid + spread * k
            s.append(path(arc(100, 100, 99.4, a0, a1) + ' L100 100 Z', color, op=op))
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- clear window over the packs
def glass():
    rng = random.Random(11)
    defs = (lin('gl_top', [(0, '#1f2228', 0.9), (0.45, '#2b2f35', 0.82), (0.68, '#34383e', 0.4),
                           (1, '#34383e', 0)])
            + lin('gl_left', [(0, '#1d2025', 0.5), (1, '#1d2025', 0.32)], 0, 0, 1, 0)
            + lin('gl_tri', [(0, '#ffffff', 0.14), (1, '#ffffff', 0)], 0, 0, 0.8, 0.8))
    s = [rect(46, 75, 836, 33, 'url(#gl_top)'),
         rect(46, 77, 26, 386, 'url(#gl_left)'),
         # the moulded wall inside the left edge
         stroke('M61 80 V458', '#0e1014', 2.4, 0.4), stroke('M65 86 V232', '#aeb2b8', 1.4, 0.35),
         stroke('M70 238 V455', '#0e1014', 7, 0.13),
         stroke('M61 150 L62 168', '#d9dce0', 2.6, 0.45),
         path('M72 94 L116 93 L72 143 Z', 'url(#gl_tri)'),
         # horizontal mould line across the left half
         stroke('M52 190 L232 189 M496 188 L508 188', '#c7cacf', 1.1, 0.26),
         # dark lines along the bottom of the two lower lobes
         stroke('M64 448 H156 M768 449 H866', '#24272c', 1.4, 0.35),
         stroke('M64 452 H157 M768 453 H868', '#f0f1ee', 1.2, 0.25)]

    # centre scale
    for x in (369, 388, 407, 426, 444.5, 463, 481.5, 500, 518.5, 537.5, 556):
        dark = x < 505
        faint = 1 if x < 540 else 0.7
        s += [stroke(f'M{x + 1.8} 231 V303', '#1c1e22', 1.6, (0.4 if dark else 0.1) * faint),
              stroke(f'M{x} 231 V303', '#b7bbc0' if dark else '#f1f1ee', 1.9, (0.72 if dark else 0.85) * faint),
              circle(x + 4.2, 235, 1.3, '#d3d6da' if dark else '#f7f7f4', op=0.65 * faint)]
        if 420 < x < 490:
            s.append(stroke(f'M{x + 4} 281 V300', '#aeb2b7', 1.3, 0.45))
    s += [circle(462.5, 266, 12.3, '#585b60'), circle(462.5, 266, 12, stroke='#9ea2a8', sw=1, sop=0.55),
          circle(462.5, 266, 4.4, '#33363b', stroke='#d4d7da', sw=1.7),
          circle(451.5, 268, 1.4, '#e8eaec', op=0.85)]

    c = HUBS[0]
    white, dim = '#ffffff', '#2c2f32'
    # the thick moulded liner: wide soft bands of light and shade down the middle
    for p0, q, p1, w, color, op in (
            ((468, 82), (530, 128), (532, 232), 30, white, 0.055), ((452, 84), (510, 130), (514, 214), 18, dim, 0.035),
            ((524, 150), (556, 260), (516, 380), 32, white, 0.065), ((500, 128), (548, 268), (488, 398), 20, dim, 0.04),
            ((548, 180), (562, 290), (520, 392), 13, white, 0.07), ((492, 100), (548, 140), (552, 230), 12, white, 0.06),
            ((536, 262), (534, 312), (512, 356), 12, white, 0.12), ((486, 190), (506, 266), (490, 350), 12, dim, 0.07)):
        s += soft(p0, q, p1, w, color, op)
    # its sharper edges, brightest low down
    for p0, q, p1, w, color, op in (
            ((466, 79), (522, 124), (531, 198), 2.2, '#f2f3f1', 0.45), ((470, 84), (520, 128), (528, 196), 1.5, dim, 0.35),
            ((496, 190), (520, 270), (496, 362), 4, '#e9ebe9', 0.38), ((501, 214), (522, 282), (500, 352), 1.8, dim, 0.4),
            ((513, 286), (512, 316), (501, 345), 5, white, 0.88), ((521, 292), (518, 318), (505, 343), 2.4, white, 0.85),
            ((541, 268), (537, 304), (522, 332), 4, white, 0.62), ((509, 318), (503, 342), (488, 374), 2.2, white, 0.6),
            ((534, 226), (541, 274), (531, 318), 1.6, white, 0.4), ((503, 150), (534, 190), (540, 244), 1.2, white, 0.38),
            ((482, 176), (503, 222), (508, 268), 1.4, '#dfe1df', 0.35)):
        s.append(taper(p0, q, p1, w, color, op))
    s += [crescent(*c, 237, -31, 20, 3.4, '#dfe1df', 0.38), crescent(*c, 243, -12, 34, 1.8, '#f6f7f4', 0.55),
          path('M524 177 L534 176 L537 188 L527 189 Z M527 191 L537 190 L540 200 L530 202 Z', '#eef0ec', op=0.5),
          stroke('M524 190 L538 189', '#7c807f', 1, 0.55), stroke('M524 178 L529 200', white, 1, 0.7),
          stroke('M480 190 H500', '#e8eae8', 1.2, 0.45),
          taper((464, 77), (470, 86), (482, 95), 2.6, white, 0.5)]

    # right hand lobe: a crease running off the hub, shade below it, light above
    for p0, q, p1, w, color, op in (
            ((752, 318), (806, 386), (884, 452), 34, '#4e4a48', 0.05), ((766, 296), (850, 330), (880, 430), 36, white, 0.045),
            ((762, 382), (786, 424), (852, 458), 22, white, 0.055), ((792, 238), (862, 268), (868, 360), 44, white, 0.03),
            ((742, 356), (778, 374), (800, 420), 20, '#5d5856', 0.05), ((806, 372), (850, 406), (872, 444), 8, white, 0.16)):
        s += soft(p0, q, p1, w, color, op)
    for p0, q, p1, w, color, op in (
            ((737, 322), (770, 346), (790, 364), 2.8, white, 0.65), ((740, 320), (774, 343), (793, 362), 1.6, dim, 0.65),
            ((768, 343), (808, 372), (826, 392), 1.8, '#f6f6f2', 0.65), ((800, 372), (812, 380), (824, 390), 2.6, '#47494c', 0.85),
            ((814, 380), (856, 418), (875, 455), 1.8, white, 0.55), ((812, 383), (852, 422), (870, 457), 1.3, '#4c4f52', 0.45),
            ((773, 352), (800, 388), (818, 396), 1.2, dim, 0.25)):
        s.append(taper(p0, q, p1, w, color, op))
    # thick right wall: its lines break up along the way
    for x, y0, y1, w, color, op in ((875.5, 118, 196, 2, '#55585c', 0.7), (875.5, 252, 330, 2.4, '#3d4044', 0.8),
                                    (874.5, 372, 446, 1.8, '#55585c', 0.65), (871.5, 150, 300, 2.6, white, 0.55),
                                    (866, 222, 262, 1.6, white, 0.4), (870.5, 352, 420, 3.4, white, 0.6)):
        s.append(taper((x, y0), (x + 0.6, (y0 + y1) / 2), (x, y1), w, color, op))
    # left half: faint haze and the curved wall of the shell seen through it
    s += soft((52, 168), (180, 160), (330, 172), 16, '#0d0f12', 0.028)
    s += soft((74, 286), (78, 340), (92, 392), 7, white, 0.05)
    s += soft((76, 450), (86, 430), (120, 420), 22, white, 0.022)
    s += [taper((64, 282), (69, 330), (77, 378), 2.8, '#c9ccd0', 0.55),
          taper((69, 292), (74, 334), (81, 372), 1.4, '#0e1014', 0.45),
          taper((63, 96), (66, 130), (64, 168), 1.4, white, 0.3),
          taper((80, 352), (88, 420), (116, 456), 1.2, '#e0e2e4', 0.22)]

    # mould marks
    for i in range(4):
        x, y = 509.5 + i * 3.8, 332 - i * 6.8
        s.append(stroke(f'M{x} {y} l7 7', '#1d1e22', 1.7, 0.85))
        s.append(stroke(f'M{x + 1.4} {y - 0.8} l7 7', white, 0.8, 0.5))
    # soft horizontal brushing under the top edge
    for _ in range(44):
        x, y = rng.uniform(420, 830), rng.uniform(94, 110)
        s.append(stroke(f'M{x:.0f} {y:.0f}h{rng.uniform(14, 60):.0f}', rng.choice((white, '#4a4e52')),
                        round(rng.uniform(0.7, 1.6), 1), round(rng.uniform(0.08, 0.24), 2)))

    # sensor noise over everything seen in the window
    for color, count, op in (('#ffffff', 1500, 0.1), ('#000000', 1500, 0.1)):
        marks = []
        for _ in range(count):
            marks.append((rng.randrange(49, 878) * 10, rng.randrange(78, 461) * 10, ((rng.randrange(4, 10), 0),)))
        marks = [m for m in marks if within(HOLE, m[0] / 10, m[1] / 10)]
        s.append(path(strokes_d(sorted(marks, key=lambda m: (m[1] // 100, m[0]))), stroke=color, sw=1, sop=op))
    # dust and hairlines on the plastic
    for _ in range(90):
        x, y = rng.uniform(52, 876), rng.uniform(82, 458)
        if within(HOLE, x, y):
            s.append(circle(round(x, 1), round(y, 1), round(rng.uniform(0.35, 0.9), 2),
                            white if rng.random() < 0.7 else '#1b1d20', op=round(rng.uniform(0.18, 0.65), 2)))
    for x, y, dx, dy, op in ((566, 118, 19, -6, 0.5), (618, 352, 34, 9, 0.3), (700, 124, 8, 22, 0.35),
                             (150, 136, 26, -4, 0.2), (790, 168, 40, 3, 0.25), (330, 418, 22, 12, 0.18),
                             (842, 292, 5, 27, 0.35), (574, 392, 30, -2, 0.4)):
        s.append(taper((x, y), (x + dx / 2, y + dy / 2 - 2), (x + dx, y + dy), 0.9, white, op))
    return svg(defs, s, f'0 0 {W} {H}')


# ---------------------------------------------------------------- hubs
# The two hubs rest at different angles in the photo, so each has its own sprite:
# where the maroon insert sits (degrees, 0 = east) and what shows through it.
LEFT_HUB, RIGHT_HUB = (69, '#807476'), (1, '#b4b1ab')


def _hub_svg(defs, body):
    """Children are in photo pixels relative to the hub centre."""
    return svg(defs, [group(body, f'translate(100 100) scale({100 / HUB_R:.5f})')], '0 0 200 200')


def _slots():
    """Four ribbed openings in the flange, authored pointing east."""
    s = []
    for i in range(4):
        y0 = -30.5 + i * 16.4
        y1 = y0 + 11.6
        x0, x1 = (math.sqrt(92.5 ** 2 - y * y) for y in (y0, y1))
        d = f'M66 {y0:.1f} L{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f} L66 {y1:.1f} Z'
        s += [path(d, '#aea391'),
              path(f'M66 {y0:.1f} L{x0:.1f} {y0:.1f} L{x0 - 1:.1f} {y0 + 3.8:.1f} L66 {y0 + 3.8:.1f} Z',
                   '#85796a', op=0.75),
              stroke(f'M67 {y1 + 0.5:.1f} L{x1:.1f} {y1 + 0.5:.1f}', '#f1ede4', 1.5, 0.95),
              stroke(f'M{x0 - 0.5:.1f} {y0 + 0.5:.1f} L{x1 - 0.5:.1f} {y1 - 0.5:.1f}', '#f4f1ea', 1, 0.8)]
    return s


def _insert(angle, through):
    """The maroon clip, traced on the right hub at crop (545, 160) x6, where it points east."""
    def at(x, y):
        dx, dy = 545 + x / 6 - 656, 160 + y / 6 - 274
        a = math.radians(angle - 1)  # traced at 1 degree
        return f'{dx * math.cos(a) - dy * math.sin(a):.1f} {dx * math.sin(a) + dy * math.cos(a):.1f}'

    def shape(points):
        return 'M' + ' L'.join(at(*p) for p in points) + ' Z'

    outer = ((1082, 522), (1108, 490), (1135, 494), (1160, 522), (1214, 493), (1236, 530), (1252, 620),
             (1248, 700), (1232, 800), (1208, 890), (1182, 952), (1150, 925), (1112, 915), (1078, 942),
             (1052, 890), (1072, 850), (1112, 843), (1160, 852), (1180, 780), (1196, 690), (1192, 600),
             (1170, 590), (1100, 594), (1088, 560))
    window = ((1102, 622), (1192, 628), (1180, 780), (1164, 842), (1090, 840), (1098, 720))
    return [path(shape(outer), '#73475a', stroke='#5a3645', sw=0.8),
            path(shape(window), through, stroke='#c9b9bd', sw=0.8),
            stroke('M' + ' L'.join(at(*p) for p in ((1192, 628), (1180, 780), (1164, 842))), '#55303f', 2, 0.7),
            stroke('M' + ' L'.join(at(*p) for p in ((1218, 540), (1232, 640), (1226, 760), (1198, 880))),
                   '#8d6173', 2.4, 0.8)]


def hub(insert, through):
    defs = (rad('hb_flange', [(0, '#d8d3c9', 1), (0.8, '#d6d1c6', 1), (1, '#ccc6ba', 1)])
            + rad('hb_hole', [(0, '#a09d98', 1), (0.75, '#99958f', 1), (1, '#827e79', 1)]))
    c = (0, 0)
    s = [circle(0, 0, 98.4, '#3c3c3e', op=0.32),
         circle(0, 0, 96.8, 'url(#hb_flange)'),
         circle(0, 0, 95.4, stroke='#ebe8e0', sw=2.2, sop=0.9),
         circle(0, 0, 92.6, stroke='#b7b0a2', sw=0.9, sop=0.6)]
    for a in (90, 180, 270):
        s.append(group(_slots(), f'rotate({(insert + a) % 360})'))
    s += _insert(insert, through)
    # clear collar and its concentric mouldings
    s += [circle(0, 0, 71.5, '#d5d0c6'),
          circle(0, 0, 70.8, stroke='#8f897e', sw=1.6, sop=0.7),
          circle(0, 0, 68.4, stroke='#f7f6f2', sw=2.6),
          circle(0, 0, 65.4, stroke='#b9b3a8', sw=1.4, sop=0.8),
          circle(0, 0, 61.6, stroke='#e5e2da', sw=4.4),
          circle(0, 0, 57.6, stroke='#a29c92', sw=1.5, sop=0.85),
          circle(0, 0, 55.4, stroke='#f5f3ee', sw=2.6),
          circle(0, 0, 51, stroke='#d2cdc3', sw=5.4),
          circle(0, 0, 47, stroke='#eeebe4', sw=4),
          circle(0, 0, 44.4, 'url(#hb_hole)'),
          circle(0, 0, 44.4, stroke='#77726a', sw=1.1, sop=0.7)]
    # drive teeth
    for k in range(6):
        s.append(group([
            path('M46 -5.6 L34 -5.6 Q32 -5.6 32 -3.6 L32 4.4 Q32 6.4 34 6.4 L46 6.4 Z', '#5e5a55', op=0.3),
            path('M45 -6.2 L32.6 -5.8 Q31 -5.6 31 -4 L31 4 Q31 5.6 32.6 5.8 L45 6.2 Z', '#ded9cf'),
            path('M31.6 -4.6 L34.4 -4.6 L34.4 4.6 L31.6 4.6 Z', '#f6f4ee'),
            stroke('M34 5.2 L44 5.6', '#a49e92', 1.3, 0.8),
        ], f'rotate({(insert + 31 + 60 * k) % 360})'))
    s += [stroke(arc(*c, 45.4, a, a + 34), '#e9e6de', 2.4, 0.9) for a in (6, 126, 246)]
    return _hub_svg(defs, s)


def hub_light():
    """Static gloss and the shade inside the drive hole."""
    c = (0, 0)
    glint = lambda r, a0, a1, w, op, color='#ffffff': crescent(*c, r, a0, a1, w, color, op)
    s = [glint(68.6, 166, 264, 3.6, 1), glint(71, 180, 252, 1.4, 0.65, '#47443f'),
         glint(61.5, 124, 184, 4.6, 0.95), glint(59, 132, 176, 1.2, 0.5, '#57534c'),
         glint(56.5, 192, 272, 2, 0.5, '#5f5b54'), glint(54, 146, 208, 2.8, 1),
         glint(68.4, -68, -24, 3.4, 0.95), glint(72, -74, -16, 1.3, 0.55, '#47443f'),
         glint(65.5, 8, 52, 1.4, 0.8), glint(63, 70, 116, 2.4, 0.85), glint(60.5, 66, 122, 1, 0.4, '#5f5b54'),
         glint(57.5, 20, 70, 1.8, 0.45, '#6a665e'), glint(50.5, -50, 6, 2.6, 0.8), glint(48.5, 78, 128, 1.6, 0.75),
         glint(67, 100, 124, 1.8, 0.9), glint(52.5, -108, -82, 2, 0.9), glint(91, 196, 238, 1.6, 0.6),
         glint(90, 24, 62, 1.2, 0.35, '#6a665e'),
         # dark crescent inside the hole
         glint(43.2, 140, 296, 4, 0.55, '#33312e'), glint(40.6, 160, 274, 4.6, 0.22, '#33312e'),
         glint(38, 176, 258, 4, 0.1, '#33312e')]
    for x, y, r, op in ((-62, -22, 1.3, 0.9), (-6, -69, 1.4, 0.8), (-55, 38, 1, 0.75), (44, -52, 1, 0.7)):
        s.append(circle(x, y, r, '#ffffff', op=op))
    # the flange falls into shade away from the light
    s.insert(0, circle(0, 0, 96.8, 'url(#hl_shade)'))
    return _hub_svg(lin('hl_shade', [(0, '#ffffff', 0.1), (0.4, '#ffffff', 0), (0.62, '#5a4a36', 0.03),
                                     (1, '#3e3226', 0.2)], 0.85, 0.1, 0.15, 0.9), s)


# ---------------------------------------------------------------- front
def frame():
    body = path(OUTLINE + ' ' + poly(HOLE), 'url(#fr_body)', extra='fill-rule="evenodd"')
    # uneven light: greyer lower left, blacker lower right
    light = ['<ellipse cx="70" cy="470" rx="230" ry="190" fill="url(#fr_lit)"/>',
             '<ellipse cx="730" cy="520" rx="330" ry="120" fill="url(#fr_dim)"/>',
             '<ellipse cx="620" cy="36" rx="300" ry="60" fill="url(#fr_lit)" opacity="0.4"/>',
             '<ellipse cx="440" cy="515" rx="250" ry="120" fill="url(#fr_dim)" opacity="0.2"/>']
    return [body, group(light, clip='fr_frame')]


# outer edge of the groove around the window
GROOVE = ((45, 76), (49, 72), (878, 72), (883, 77), (883, 461), (878, 466), (766, 466), (758, 459),
          (743, 384), (738, 379), (186, 379), (181, 383), (165, 459), (158, 466), (50, 466), (45, 461))


def window_rim():
    """The groove around the window and the clear lip just inside it."""
    hole = poly(HOLE)
    inner = poly(((59, 88), (869, 88), (869, 452), (773, 452), (755, 372), (745, 366), (180, 366),
                  (170, 372), (151, 452), (59, 452)))
    outer = poly(GROOVE)
    return [path(outer, stroke='#0b0c0f', sw=2.4, sop=0.8),
            path(hole, stroke='#0c0e12', sw=4.2),
            # lit ridge above the top edge
            stroke('M56 73 H690 M706 72.5 H868', '#8f949c', 1, 0.45),
            stroke('M56 81 H872', '#d4d8dd', 1.4, 0.5), stroke('M880 90 V452', '#101216', 1.4, 0.6),
            stroke('M53 84 V455', '#9aa0a8', 1.4, 0.55), stroke('M48.5 90 V455', '#05060a', 2.2, 0.8),
            # clear lip: pale on the bright side, faint on the dark side
            path(inner, stroke='#dfe2e4', sw=1.1, sop=0.17),
            stroke('M875 90 V456 Q874 459 870 459 H772', '#f4f5f2', 2.4, 0.85),
            stroke('M869.5 96 V450 Q869 453 865 453 H775 L756 374 Q753 367 744 367 H540', '#f4f5f2', 1.5, 0.7),
            stroke('M872.5 100 V448', '#5c5f63', 1.1, 0.5),
            stroke('M770 460 L763 457 L747 383 Q745 374 737 373.5 H520', '#ffffff', 2.2, 0.8),
            stroke('M871 456.5 H773 L766 450 L751 380 L743 370.5 H530', '#55585c', 1, 0.55),
            stroke('M520 373.5 H185 L178 380 L160 455 L154 459 H58', '#b9bdc2', 2, 0.42),
            stroke('M530 367.5 H181 L172 373 L153 449 L149 453 H62', '#d0d3d7', 1.2, 0.32),
            stroke('M878.5 238 V300', '#ffffff', 1.6, 0.85),
            circle(54, 80, 1.5, '#e8eaee', op=0.55), circle(874, 81, 1.6, '#f1f3f5', op=0.65),
            circle(219.5, 374.5, 1.6, '#ffffff', op=0.9)]


def recess():
    """Black surround of the name plate and the raised centre of the bottom bay."""
    return [path('M184 379 H740 L746 384 L756 438 H171 L179 382 Z', '#222428'),
            stroke('M186 380.5 H739 L744 385 L758 458', '#04050a', 3.4, 0.85),
            stroke('M183 381 L168 458', '#04050a', 2.2, 0.7),
            path('M193 386 H736 L741 390 L750 434 H181 L189 389 Z', '#25272c', stroke='#454950', sw=1, sop=0.6),
            stroke('M172 438.5 H752', '#0a0b0e', 4.4, 0.85), stroke('M176 442.5 H752', '#565a62', 1, 0.35),
            stroke('M173 441 L147 576', '#787d86', 1.3, 0.5), stroke('M170 441 L144 576', '#0b0c10', 2, 0.6),
            path('M747 440 L757 440 L760 470 L773 478 L792 576 L780 576 L759 466 L750 462 Z', '#0d0e12', op=0.6),
            stroke('M746 448 L773 576', '#4a4e55', 1.1, 0.45),
            stroke('M760 470 L772 478 L790 572', '#3c4047', 1, 0.4)]


def plate():
    gold = 'M201 390.5 L731 392 Q734 392.5 735 395 L743 424 Q743.5 427.5 739 427.5 L193 425.5 Q189.5 425 190.5 421.5 L196 393.5 Q197 390.5 201 390.5 Z'
    rng = random.Random(64)
    s = [path(gold, stroke='#0c0b09', sw=3.2), path(gold, 'url(#fr_gold)', stroke='#d9bc7c', sw=1.8),
         stroke('M201 391 L731 392.5', '#f1dda4', 1, 0.75), stroke('M193 425 L739 427', '#efd796', 1.3, 0.8),
         stroke('M196.5 394 L191.5 421', '#fbeab6', 1.8, 0.9), stroke('M735.5 396 L742.5 423', '#fff0bd', 2, 0.95)]
    # pebbled foil, glittering towards the right
    for color, count, op, x0 in (('#f6dc96', 480, 0.5, 560), ('#fff1c4', 160, 0.6, 640),
                                 ('#7a5c2c', 360, 0.3, 560), ('#f0d595', 500, 0.22, 198),
                                 ('#6d5126', 500, 0.2, 198)):
        d = ''
        for _ in range(count):
            x = rng.uniform(x0, 732) if x0 < 600 or rng.random() < 0.6 else rng.uniform(690, 736)
            d += f'M{x:.1f} {rng.uniform(393.5, 424):.1f}l{rng.uniform(-1.4, 1.4):.1f} {rng.uniform(-1, 1.6):.1f}'
        s.append(stroke(d, color, 1.15, op))
    return s


def lettering():
    ink = '#130c09'
    halo = '#ecd396'
    # BASF, heavy grotesque, traced at crop (210, 394) x10
    basf = [
        'M427 64 H538 C598 66 612 86 610 112 C609 138 596 152 576 160 C608 168 624 186 622 213 '
        'C618 258 584 272 540 272 H425 Z M492 104 V140 H534 C556 140 556 104 534 104 Z '
        'M492 188 V230 H542 C566 230 566 188 542 188 Z',
        'M625 272 L712 62 H778 L862 272 H790 L777 234 H712 L698 272 Z M727 188 H762 L745 128 Z',
        'M1052 116 C1044 74 1004 59 960 59 C906 59 868 82 868 124 C868 166 906 176 956 186 '
        'C988 192 1002 198 1002 210 C1002 222 986 228 966 228 C942 228 928 218 924 198 L862 204 '
        'C868 252 910 276 964 276 C1030 276 1080 250 1080 204 C1080 166 1048 154 998 144 '
        'C956 136 942 130 942 118 C942 108 954 104 966 104 C982 104 992 112 994 126 Z',
        'M1086 64 H1245 V112 H1158 V142 H1232 V192 H1158 V272 H1086 Z',
    ]
    s = [zoom(210, 394, 10, [path(d, stroke=halo, sw=30, sop=0.65) for d in basf]
              + [path(d, ink, extra='fill-rule="evenodd"') for d in basf])]

    def strokes(ox, ds, width):
        return zoom(ox, 394, 10, [stroke(d, halo, width + 24, 0.6) for d in ds]
                    + [stroke(d, ink, width) for d in ds])

    chrome = [
        'M204 102 C188 78 158 70 128 73 C76 80 42 130 44 184 C45 240 74 271 118 270 C146 270 168 260 188 244',
        'M272 76 L240 270 M406 75 L377 271 M257 167 H392',
        'M462 270 L495 76 H548 C582 78 592 102 585 130 C575 164 545 172 480 172 M522 174 L574 270',
        'M760 71 C818 74 858 120 851 180 C843 240 790 274 732 272 C672 268 630 226 636 168 '
        'C643 106 700 68 760 71 Z',
        'M884 270 L946 72 L1002 264 L1108 70 L1112 272',
        'M1295 75 H1214 L1180 268 H1276 M1198 166 H1274',
    ]
    maxima = [
        'M112 274 L164 74 L219 270 L324 72 L330 274',
        'M378 272 L492 72 L551 272 M424 215 H532',
        'M610 74 L730 272 M744 74 L592 272',
        'M826 74 L796 272',
        'M880 272 L934 74 L991 270 L1096 72 L1101 272',
        'M1152 272 L1262 72 L1322 272 M1198 215 H1298',
    ]
    two = ['M154 74 L298 70 M126 272 H266 M196 75 L166 270 M254 75 L224 270']
    ninety = [
        'M668 76 C630 70 590 80 578 104 L570 146 M590 176 L636 170 M694 98 L668 242 C662 268 636 274 568 270',
        'M770 76 H826 C842 76 849 84 847 96 M842 122 L822 242 C818 262 806 270 788 271 H728 '
        'M732 246 L757 106 C760 94 764 86 772 82',
    ]
    s += [strokes(380, chrome, 35), strokes(510, maxima, 33), strokes(640, two, 30), strokes(640, ninety, 29)]

    # pictogram beside the logo
    s.append(zoom(210, 394, 10, [
        path('M74 62 H300 V286 H74 Z', '#ece5da', stroke='#e9d092', sw=12),
        path('M112 124 L142 110 L150 128 L188 112 L206 94 L232 112 L252 96 L278 102 L274 160 L282 208 '
             'L270 250 L236 240 L214 256 L170 244 L118 252 L104 222 L112 188 L100 162 Z', '#b05a70'),
        path('M98 82 Q124 78 138 88 L150 82 L176 86 L168 100 L140 102 L126 96 L102 100 Z', '#1a1214'),
        path('M180 152 C210 160 228 182 228 204 C224 230 204 246 180 246 C154 244 134 226 134 200 '
             'C138 172 156 160 180 152 Z', '#f3eee6'),
        circle(181, 200, 15, '#221418'),
        stroke('M122 150 L134 230 M250 130 L262 226', '#8d3e55', 10, 0.6),
    ]))
    return s


def side_tabs():
    s = []
    left = 'M10 378 L7 379 L0 388 V523 L8 535 L10 535 Z'
    right = 'M918 378 L921 379 L928 389 V524 L920 537 L918 537 Z'
    for d in (left, right):
        s.append(path(d, '#15171b', stroke='#0a0b0e', sw=1))
    s += [path('M3 425 L7 420 V528 L2 520 Z', '#9aa1a9'), stroke('M4.5 440 V505', '#dfe3e8', 1.4, 0.7),
          path('M921 440 L926 444 V518 L921 528 Z', '#868e97'), stroke('M923 462 V515', '#cfd5db', 1.4, 0.7),
          stroke('M2 390 V420', '#4a4f57', 1.2, 0.7), stroke('M925 392 V430', '#3c414a', 1.2, 0.7)]
    return s


def holes():
    s = []
    # the four openings along the bottom
    for d, lip in (
            ('M239 524 C253 524 262 534 261 547 C261 560 251 568 239 568 C226 568 217 558 217 546 '
             'C217 533 227 524 239 524 Z', 'M256 533 Q263 546 256 560'),
            ('M321 515 H342 Q355 518 354 531 L353 538 Q352 550 340 551 L325 551 Q311 549 311 536 '
             'L311 527 Q312 516 321 515 Z', 'M345 517 Q356 523 353 540 Q351 546 346 549'),
            ('M583 515 H598 Q610 518 610 532 L609 540 Q607 552 594 553 L586 552 Q572 549 572 536 '
             'L572 528 Q573 517 583 515 Z', 'M600 518 Q611 524 609 541 L606 547'),
            ('M683 527 C697 527 706 537 705 549 C704 562 695 569 683 569 C670 569 661 560 661 548 '
             'C661 535 671 527 683 527 Z', 'M699 535 Q708 550 697 563')):
        s += [path(d, stroke='#373b42', sw=4.4, sop=0.5), path(d, '#0c0d10', stroke='#050608', sw=2),
              stroke(lip, '#7e848d', 1.5, 0.7)]
    s += [path('M256 537 Q262 549 254 560 Q250 552 252 543 Z', '#3d4046'),
          path('M349 527 Q355 538 347 547 Q345 536 349 527 Z', '#34373d'),
          path('M595 522 Q607 526 607 537 Q604 550 592 551 Q586 548 586 540 Z', '#16151a'),
          path('M690 533 Q705 538 704 552 Q700 567 684 567 Q674 567 671 561 Q668 550 676 540 Q682 532 690 533 Z',
               '#2d2b31'),
          circle(676.5, 549, 0.9, '#c9ccd2', op=0.4)]

    # side A digit
    one = 'M70.5 495 L84 491 L99 490 L101 553 L84 555 L81.5 502 L73 503.5 Z'
    s += [path(one, '#101115', stroke='#08090c', sw=1), stroke('M100.5 492 L102.5 551', '#6d727b', 1.1, 0.55),
          stroke('M85 556 L100 554.5', '#565b63', 1, 0.5)]
    # play direction triangle
    tri = 'M812 491 L882 519 L812 551 Z'
    s += [path(tri, '#14151a', stroke='#0c0d11', sw=1.2),
          '<ellipse cx="829" cy="520" rx="13" ry="17" fill="url(#fr_dent)"/>',
          stroke('M811.5 492 V550', '#5b6069', 1.4, 0.6),
          stroke('M816 494 L878 518', '#05060a', 1.4, 0.5), stroke('M880 522 L816 550', '#3b3f47', 1, 0.55)]
    return s


def within(points, x, y):
    hit = False
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (x1 - x0) * (y - y0) / (y1 - y0):
            hit = not hit
    return hit


def texture():
    """Pebbled grain of the black plastic: light ridges with their shadows just below right."""
    rng = random.Random(90)
    waves = [(rng.uniform(0.025, 0.09), rng.uniform(0.025, 0.09), rng.uniform(0, math.tau)) for _ in range(7)]

    def open_plastic(x, y):
        if not (11 < x < 916 and 11 < y < 575):
            return False
        # rounded corners of the shell
        cx, cy = min(max(x, 32), 896), min(max(y, 32), 555)
        return ((x - cx) ** 2 + (y - cy) ** 2 <= 430 and not within(GROOVE, x, y)
                and not (170 < x < 754 and 374 < y < 443))

    lit, shade = [[], [], []], []
    pitch = 3.8
    for row in range(int(H / pitch)):
        for col in range(int(W / pitch)):
            x = (col + rng.uniform(0, 1)) * pitch
            y = (row + rng.uniform(0, 1)) * pitch
            if not open_plastic(x, y):
                continue
            patch = sum(math.sin(x * a + y * b + p) for a, b, p in waves) / 2.6
            if rng.random() > 0.84 + 0.2 * patch:
                continue
            steps = []
            for _ in range(2 if rng.random() < 0.25 else 1):
                a = rng.choice((0.7, -0.6)) + rng.uniform(-0.9, 0.9)
                n = rng.uniform(3, 15)
                steps.append((round(n * math.cos(a)), round(n * math.sin(a))))
            X, Y = round(x) * 10, round(y) * 10
            # the lower left and the top catch more light than the lower right
            glow = 0.34 if x < 300 and y > 460 else 0 if y < 70 else -0.16 if y > 440 else -0.05
            pick = rng.random() + glow + 0.18 * patch
            tone = None if pick < 0.24 else 0 if pick < 0.76 else 1 if pick < 1.08 else 2
            if tone is not None:
                lit[tone].append((X, Y, steps))
            shade.append((X + 10, Y + 10, steps))
    s = [path(strokes_d(shade), stroke='#050608', sw=1.4, sop=0.62, cap='round')]
    for marks, color, sw, op in zip(lit, ('#474d55', '#5d636d', '#878d97'), (1.2, 1.15, 1.05), (0.75, 0.75, 0.8)):
        s.append(path(strokes_d(marks), stroke=color, sw=sw, sop=op, cap='round'))
    for x, y, r, op in ((422.5, 555, 1.6, 0.6), (258, 569, 1.2, 0.5), (300, 38, 1.2, 0.4), (848, 58, 1.1, 0.35),
                        (112, 27, 1, 0.4), (634, 22, 1.1, 0.4)):
        s.append(circle(x, y, r, '#d7dae0', op=op))
    return s


def edges():
    return [path(OUTLINE, stroke='#0d0e11', sw=2.6),
            stroke('M32 11.5 L896 10.5', '#5a5f68', 1, 0.45),
            stroke('M11.5 34 V553', '#555a63', 1, 0.4),
            stroke('M916.5 34 V370 M916.5 544 V552', '#3f444c', 1, 0.4),
            stroke('M34 575.5 H892', '#494e56', 1.2, 0.4)]


def front():
    defs = (f'<clipPath id="fr_frame"><path d="{OUTLINE} {poly(HOLE)}" clip-rule="evenodd"/></clipPath>'
            + lin('fr_body', [(0, '#2d2f35', 1), (0.12, '#2b2e33', 1), (0.6, '#2f3236', 1), (0.82, '#282b2f', 1),
                            (1, '#242529', 1)])
            + rad('fr_lit', [(0, '#545a60', 0.3), (1, '#545a60', 0)])
            + rad('fr_dim', [(0, '#101014', 0.3), (0.6, '#121216', 0.18), (1, '#121216', 0)])
            + rad('fr_dent', [(0, '#3a3e47', 0.8), (1, '#3a3e47', 0)])
            + lin('fr_gold', [(0, '#a58753', 1), (0.25, '#ad8f59', 1), (0.6, '#b08e55', 1), (0.82, '#c19d62', 1),
                              (1, '#d0ad6e', 1)], 0, 0, 1, 0))
    s = frame() + texture() + recess() + window_rim() + edges() + side_tabs() + plate() + lettering() + holes()
    # a few sharp glints on the clear lip
    for x0, y0, x1, y1, op in ((230, 374, 330, 374, 0.5), (700, 373.5, 736, 373.5, 0.8),
                               (790, 459, 860, 459, 0.6), (875, 130, 875, 200, 0.7)):
        s.append(sliver(x0, y0, x1, y1, 1.6, '#ffffff', op))
    return svg(defs, s)


# ---------------------------------------------------------------- output
def main():
    layers = {'shell': shell(), 'pack': pack(), 'glass': glass(), 'hub': hub(*LEFT_HUB),
              'hub_right': hub(*RIGHT_HUB), 'hub_light': hub_light(), 'front': front()}
    build('basf_chrome', layers, hubs=HUBS, hub_r=HUB_R, pack_max=PACK_MAX_R,
          window=(44, 72, 840, 394, 0), drums=((75, 515), (853, 515)), drum_r=37,
          under_hubs=('glass',), hub_art=('hub', 'hub_right'), label=(184, 14, 560, 54), on_label=False)


if __name__ == '__main__':
    main()
