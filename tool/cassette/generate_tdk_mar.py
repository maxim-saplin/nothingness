# /// script
# dependencies = ["fonttools"]
# ///
"""Two photo-real TDK MA-R skins on one shell: labelled (`front`) and bare (`front_bare`).

All geometry lives in a 928x586 space. Both skins share the shell, pack and hub
light. Each has its own pair of hub sprites and its front layer; the bare one
also has `back_bare`, its backdrop tint under the reels.

    uv run tool/cassette/compare_skin.py --svg .tmp/tdk_mar/preview.svg --ref PHOTO --out .tmp/tdk_mar/compare
    uv run tool/cassette/compare_skin.py --svg .tmp/tdk_mar/preview_bare.svg --ref PHOTO --out .tmp/tdk_mar/compare_bare
"""
import math
import random
import re

from art import H, W, arc, build, circle, crescent, fitted_text, group, line, path, rect, sliver, svg
from svg_util import lin, rad

HUBS = ((272, 263), (660, 263))
HUB_R = 101
PACK_MAX_R = 232
DRUMS = ((92, 527), (836, 527))
DRUM_R = 37

OUTLINE = 'M24 1 H904 Q927 1 927 22 V556 Q927 585 897 585 H31 Q1 585 1 556 V22 Q1 1 24 1 Z'
# the two clear lobes, notched round the top screw and pinched above the bottom one
WINDOW = ('M464 100 C449 94 438 82 425 68 C386 34 332 16 266 16 C130 16 19 128 19 263 '
          'C19 400 130 511 281 511 C365 511 425 478 464 437 C505 480 566 512 661 512 '
          'C801 512 911 401 911 263 C911 122 828 15 667 15 C585 15 525 40 497 75 C488 88 478 95 464 100 Z')
# openings along the bottom edge, under the clear head bay
BAY_CUT = ('M149 587 L163 532 H212 Q221 534 221 547 C227 527 255 527 261 546 L284 548 L286 565 '
           'Q291 576 297 564 L306 550 Q312 572 334 573 Q354 572 361 552 L373 567 Q381 575 387 566 '
           'Q389 557 377 550 L371 541 L369 524 H559 L557 541 L551 550 Q539 557 541 566 Q547 575 555 567 '
           'L567 552 Q574 572 594 573 Q616 572 622 550 L631 564 Q637 576 642 565 L644 548 L667 546 '
           'C673 527 701 527 707 547 Q707 534 716 532 H765 L779 587 Z')
BAY = 'M173 440 H753 L783 586 H146 Z'
CAPSTANS = (334, 594)
HOLES = ' '.join(f'M{x - 7} 527 h14 q13 0 13 13 v8 q0 13 -13 13 h-14 q-13 0 -13 -13 v-8 q0 -13 13 -13 Z'
                 for x in CAPSTANS)


def speckle(rng, tones, x, y):
    """Round moulding grain, one path per (colour, count, size, opacity) tone."""
    return [path(''.join(f'M{rng.uniform(*x):.1f} {rng.uniform(*y):.1f}h.1' for _ in range(count)),
                 stroke=color, sw=size, sop=op, cap='round') for color, count, size, op in tones]


def flatten(d):
    """Polygons of an absolute M L H V Q C Z path."""
    polys, pts = [], []
    for cmd, args in re.findall(r'([MLHVQCZ])([^MLHVQCZ]*)', d):
        n = [float(v) for v in re.findall(r'-?[0-9.]+', args)]
        if cmd == 'M':
            pts = [tuple(n[:2])]
            polys.append(pts)
        elif cmd == 'L':
            pts += zip(n[::2], n[1::2])
        elif cmd == 'H':
            pts.append((n[0], pts[-1][1]))
        elif cmd == 'V':
            pts.append((pts[-1][0], n[0]))
        elif cmd in 'QC':
            ctrl = [pts[-1], *zip(n[::2], n[1::2])]
            for i in range(1, 13):
                q = ctrl
                while len(q) > 1:
                    q = [tuple(a + (b - a) * i / 12 for a, b in zip(u, v)) for u, v in zip(q, q[1:])]
                pts.append(q[0])
    return polys


def inside(polys, y):
    """Even-odd spans of the polygons along one scan line."""
    xs = sorted(x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                for pts in polys for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]) if (y0 > y) != (y1 > y))
    return zip(xs[::2], xs[1::2])


def grain_paths(rng, polys, tones, pitch, shadow):
    """Sand-cast relief: light specks, each with its shadow just below-right.

    tones: ((light colour, width, opacity), ...), ((dark ...), ...). pitch:
    (along a row, between rows); shadow: offset of the dark speck. Specks are
    short strokes of mixed length and direction, thinned unevenly; relative
    moves keep tens of thousands of them small.
    """
    strokes = ((1, 0), (2, 0), (1, 1), (0, 1), (2, -1), (1, -1), (1, 2), (2, 1))
    paths = [[[], None] for tone in tones for _ in tone]
    offset = (0, len(tones[0]))

    def put(i, x, y):
        parts, last = paths[i]
        a, b = rng.choice(strokes)
        head = f'M{x} {y}' if last is None else f'm{x - last[0]} {y - last[1]}'.replace(' -', '-')
        parts.append(head + f'l{a} {b}'.replace(' -', '-'))
        paths[i][1] = (x + a, y + b)

    ys = [pitch[1] / 2 + i * pitch[1] for i in range(int(H / pitch[1]))]
    for y in ys:
        for x0, x1 in inside(polys, y):
            x = x0 + rng.uniform(0, pitch[0])
            while x < x1:
                # slow waves in density, so the surface mottles
                wave = math.sin(x / 23 + math.sin(y / 31) * 2) * math.sin(y / 17 + x / 61)
                px, py = round(x + rng.uniform(-0.8, 0.8)), round(y + rng.uniform(-1.6, 1.6))
                if rng.random() < 0.9 + 0.1 * wave:
                    if rng.random() < 0.93:
                        put(offset[0] + rng.randrange(len(tones[0])), px, py)
                    if rng.random() < 0.9:
                        put(offset[1] + rng.randrange(len(tones[1])), px + shadow[0], py + shadow[1])
                x += pitch[0] * rng.uniform(0.55, 1.45)
    flat = [t for tone in tones for t in tone]
    return [path(''.join(parts), stroke=color, sw=sw, sop=op, cap='round')
            for (parts, _), (color, sw, op) in zip(paths, flat)]


def ellipse(cx, cy, rx, ry, fill, op=1):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" opacity="{op}"/>'


def poly(d, color, sw, op=1.0, cap='round'):
    return path(d, stroke=color, sw=sw, sop=op, cap=cap)


# ---------------------------------------------------------------- behind the tape
def shell():
    """What shows through the clear plastic: a neutral backdrop and the head parts."""
    defs = (lin('sh_back', [(0, '#90969a', 1), (0.45, '#9ca1a5', 1), (0.75, '#acb1b6', 1), (1, '#999b9b', 1)])
            + lin('sh_metal', [(0, '#6d6250', 1), (0.25, '#c9b48a', 1), (0.5, '#8d7a58', 1), (1, '#3d372e', 1)])
            + lin('sh_felt', [(0, '#5e3519', 1), (0.5, '#8c4c20', 1), (1, '#4c2c15', 1)])
            + f'<clipPath id="sh_body"><path d="{OUTLINE}"/></clipPath>')
    s = [rect(0, 0, W, H, 'url(#sh_back)'),
         # head-shield plate, its spring arms and the pressure pad
         path('M398 530 H532 L530 543 L505 550 H420 L398 545 Z', 'url(#sh_metal)'),
         line(400, 531.5, 530, 531.5, '#e9dfc4', 1.4, 0.75),
         line(412, 545, 520, 545, '#241f1a', 2.2, 0.7),
         path('M376 536 L398 538 M532 538 L556 536 M380 552 L440 548 M490 548 L548 552',
              stroke='#5b564c', sw=3, sop=0.7),
         rect(440, 550, 50, 7, '#55503f', 2),
         rect(444, 555, 42, 18, 'url(#sh_felt)', 2)]
    rng = random.Random(7)
    for _ in range(70):
        x, y = rng.uniform(445, 484), rng.uniform(556, 572)
        s.append(rect(round(x, 1), round(y, 1), 1.4, 1.4, '#b58a52' if rng.random() < 0.5 else '#2f2012', op=0.6))
    return svg(defs, [group(s, clip='sh_body')])


# ---------------------------------------------------------------- tape and reels
def pack():
    defs = (rad('pk_face', [(0, '#141621', 1), (0.6, '#181b27', 1), (0.975, '#191c28', 1), (0.992, '#3a3d48', 1),
                            (1, '#17181f', 1)])
            + lin('pk_light', [(0, '#9aa6cc', 0.12), (0.4, '#9aa6cc', 0.02), (0.62, '#000000', 0),
                               (1, '#000000', 0.16)], 0.15, 0, 0.65, 1))
    s = [circle(100, 100, 100, 'url(#pk_face)'), circle(100, 100, 100, 'url(#pk_light)')]
    # stacked wedges feather the edges of each glare
    for angle, strength in ((-55, 1.0), (128, 0.75), (197, 0.35), (22, 0.25)):
        for half, op in ((30, 0.018), (22, 0.02), (15, 0.022), (9, 0.022), (4, 0.022)):
            s.append(path(sector(0.1, 97.5, angle - half, angle + half), '#a4b0d4', fop=round(op * strength, 4)))
    # thin glints along the winding, never closing into rings
    rng = random.Random(12)
    for _ in range(190):
        r, a, span = rng.uniform(45, 97), rng.choice((-55, -55, 128)) + rng.gauss(0, 13), rng.uniform(8, 30)
        s.append(path(arc(100, 100, round(r, 1), a - span / 2, a + span / 2), stroke='#b7c1e0',
                      sw=round(rng.uniform(0.25, 0.55), 2), sop=round(rng.uniform(0.025, 0.09), 3), cap='round'))
    return svg(defs, s, '0 0 200 200')


def sector(r0, r1, a0, a1, cx=100, cy=100):
    """Annular segment, degrees clockwise from east."""
    def pt(r, a):
        return f'{cx + r * math.cos(math.radians(a)):.2f} {cy + r * math.sin(math.radians(a)):.2f}'

    big = int(a1 - a0 > 180)
    return (f'M{pt(r1, a0)} A{r1} {r1} 0 {big} 1 {pt(r1, a1)} L{pt(r0, a1)} '
            f'A{r0} {r0} 0 {big} 0 {pt(r0, a0)} Z')


# body gradient, drive hole, moulded collar, teeth and their shaded sides
WHITE = dict(body=('#d6d8d9', '#cfd2d3', '#d4d6d6', '#b9bcbc'), hole=('#77684a', '#716245', '#5b503b'),
             collar='#b9bdbf', inner='#dfe1e1', tooth='#dfe1e0', side='#5f6260', edge='#8b8f92')
CREAM = dict(body=('#a9af9c', '#a1a894', '#959c88', '#848b7b'), hole=('#b4bcbe', '#b2babc', '#969e9c'),
             collar='#a6ad99', inner='#b8bda9', tooth='#c4c7ac', side='#5d6150', edge='#6f766a')
# C-shaped cut with its tab, lower right of the take-up reel on the scan
NOTCH = ('M137.5 192.7 A100 100 0 1 1 197.8 120.8 L182.5 119 L182.5 115 L177 113.5 L172.5 117 L166 126 '
         'L159 138 L149 150 L139 160 L134 175 Z')


def clamp(a0, a1, plastic, shade, lip, window):
    """The leader clamp set into the rim between two angles, as the photo holds it."""
    return [path(sector(75, 99.6, a0, a1), plastic),
            path(sector(82, 91, a0 + 7, a1 - 8), shade, stroke=lip, sw=1.4),
            path(sector(85, 88, a0 + 11, a1 - 12), window, fop=0.7),
            path(sector(96.5, 99.6, a0, a1), lip),
            path(arc(100, 100, 66.5, a0 + 5, a1 - 5), stroke=plastic, sw=3.4, cap='round')]


def hub(p, tone, teeth, leader=(), notched=False):
    """A spool sprite, r=100 its rim. teeth: turn of the six drive teeth from upright."""
    c = (100, 100)
    body, hole = tone['body'], tone['hole']
    defs = (rad(f'{p}body', [(0, body[0], 1), (0.62, body[1], 1), (0.9, body[2], 1), (1, body[3], 1)])
            + rad(f'{p}hole', [(0, hole[0], 1), (0.75, hole[1], 1), (1, hole[2], 1)]))
    s = [circle(*c, 100, f'url(#{p}body)'),
         circle(*c, 99.3, stroke=tone['edge'], sw=1.4, sop=0.55),
         circle(*c, 95.5, stroke='#f2f3f3', sw=1.2, sop=0.4),
         circle(*c, 72, stroke='#eef0f0', sw=5, sop=0.25 if notched or tone is CREAM else 0.4),
         circle(*c, 75, stroke=tone['edge'], sw=1, sop=0.45)]
    # shallow moulded pockets in the flange
    for a0, a1 in ((222, 252), (112, 138)):
        s.append(path(sector(80, 90, a0, a1), tone['collar'], stroke='#eef0f0', sw=1.2, fop=0.55, sop=0.6))
    s += leader
    # raised collar round the drive hole
    s += [circle(*c, 61, tone['collar']),
          circle(*c, 59.4, stroke='#f7f8f8', sw=2.4, sop=0.95),
          circle(*c, 55.4, stroke=tone['edge'], sw=2, sop=0.75),
          circle(*c, 52, tone['inner']),
          circle(*c, 47.4, stroke='#f4f5f5', sw=1.4),
          circle(*c, 46, f'url(#{p}hole)')]
    for k in range(6):
        s.append(group([path('M92.4 53.4 Q100 51.8 107.6 53.4 L107 66.6 Q106.8 68 105.4 68 H94.6 Q93.2 68 93 66.6 Z',
                             tone['tooth']),
                        path('M93.4 66.8 H106.6', stroke='#ffffff', sw=1.6, sop=0.9),
                        path('M93 54 L93.5 66.5 M107 54 L106.5 66.5', stroke=tone['side'], sw=1.3, sop=0.8)],
                       f'rotate({teeth + 60 * k} 100 100)'))
    if notched:
        defs += f'<clipPath id="{p}cut"><path d="{NOTCH}"/></clipPath>'
        s = [group(s, clip=f'{p}cut'),
             path('M197.8 120.8 L182.5 119 L182.5 115 L177 113.5 L172.5 117 L166 126 L159 138 L149 150 '
                  'L139 160 L134 175 L137.5 192.7', stroke='#dfe3d2', sw=1.4, sop=0.7)]
    return svg(defs, s, '0 0 200 200')


def hubs():
    red = clamp(176, 223, '#b92a20', '#54584c', '#cf463a', '#7d857a')
    dark = clamp(137, 187, '#15161c', '#5c5236', '#3a3b40', '#8a7a52')
    red_bare = clamp(23, 70, '#b3222c', '#6f2a28', '#d5404a', '#a58a78')
    return {'hub': hub('h0_', CREAM, -38, red), 'hub_notch': hub('h1_', CREAM, -28, notched=True),
            'hub_bare_left': hub('h2_', WHITE, -12, dark), 'hub_bare_right': hub('h3_', WHITE, -20, red_bare)}


def hub_light():
    c = (100, 100)
    defs = (lin('hl_shade', [(0, '#ffffff', 0.12), (0.45, '#ffffff', 0), (1, '#202428', 0.14)], 0.1, 0, 0.8, 1)
            + rad('hl_deep', [(0.6, '#140f08', 0), (1, '#140f08', 0.34)]))
    s = [circle(*c, 100, 'url(#hl_shade)'), circle(*c, 45.6, 'url(#hl_deep)'),
         crescent(*c, 59.4, 190, 285, 3.4, '#ffffff', 0.95), crescent(*c, 59.4, 20, 85, 2.4, '#ffffff', 0.85),
         crescent(*c, 55.4, 100, 190, 2.2, '#ffffff', 0.6), crescent(*c, 47.4, 205, 300, 1.6, '#ffffff', 0.8),
         crescent(*c, 97, 200, 262, 2, '#ffffff', 0.7)]
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- window glass
def back_bare():
    """The warm backdrop seen through the bare shell; under the reels, so they stay blue-black."""
    defs = (lin('bb_tint', [(0, '#2f2c38', 0.38), (0.5, '#4a3f3a', 0.33), (0.8, '#63501f', 0.38),
                            (1, '#63501f', 0.42)])
            + rad('bb_warm', [(0, '#5c3d2c', 0.5), (1, '#5c3d2c', 0)])
            + rad('bb_olive', [(0, '#6e5410', 0.5), (1, '#6e5410', 0)])
            + rad('bb_dim', [(0, '#0c0d14', 1), (1, '#0c0d14', 0)])
            + rad('bb_milk', [(0, '#eef3f8', 1), (1, '#eef3f8', 0)])
            + f'<clipPath id="bb_win"><path d="{WINDOW}"/></clipPath>')
    s = [rect(0, 0, W, H, 'url(#bb_tint)'),
         ellipse(760, 130, 260, 190, 'url(#bb_warm)', 0.7), ellipse(700, 500, 330, 130, 'url(#bb_olive)', 0.85),
         ellipse(180, 520, 240, 90, 'url(#bb_olive)', 0.15), ellipse(140, 120, 190, 150, 'url(#bb_dim)', 0.45),
         ellipse(590, 200, 130, 160, 'url(#bb_milk)', 0.18)]
    return svg(defs, [group(s, clip='bb_win')])


def window_glass(p, bare):
    """Tint, moulded features and reflections of the clear plastic over reels and tape."""
    s = []
    if not bare:
        s = [rect(0, 0, W, H, f'url(#{p}tint)'),
             ellipse(470, 60, 420, 140, f'url(#{p}dim)', 0.3), ellipse(470, 470, 460, 120, f'url(#{p}milk)', 0.3),
             ellipse(120, 150, 190, 200, f'url(#{p}milk)', 0.14), ellipse(850, 260, 90, 220, f'url(#{p}milk)', 0.16)]
        # fixed light on the cream spools: shadow under the collar, glare on its lip
        for cx, cy in HUBS:
            s += [crescent(cx, cy, 43.5, 220, 335, 5.5, '#3f4430', 0.6),
                  path(arc(cx, cy, 60, 185, 305), stroke='#f4f6f0', sw=2.2, sop=0.8, cap='round'),
                  path(arc(cx, cy, 60, 5, 100), stroke='#f4f6f0', sw=1.6, sop=0.7, cap='round')]
    # arc slots moulded round each reel
    for (cx, cy), angles in zip(HUBS, ((-48, 48), (132, 228))):
        for a in angles:
            d = arc(cx, cy, 110, a - 13, a + 13)
            s += [path(d, stroke='#cfc6a8' if bare else '#d9e0e6', sw=11.5, sop=0.42, cap='round'),
                  path(d, stroke='#0a0b10', sw=8, sop=0.6, cap='round'),
                  path(arc(cx, cy, 114.6, a - 12, a + 12), stroke='#ffffff', sw=0.9, sop=0.4, cap='round')]
    # counter ticks between the reels
    for i in range(7):
        x = 378 + i * 28.7
        op = 0.9 if i < 5 else 0.5
        s += [rect(round(x - 2.3, 1), 260.5, 4.6, 9, '#11131a', 1.4, op=0.55, stroke='#dfe3e8', sw=1, sop=op * 0.8)]
    return s


def pane(p, bare):
    """Raised flat panel of the lower window, with the eject-style mark at each end."""
    s = [path('M106 334 H822 Q836 334 836 348 V420 Q836 433 822 433 H106 Q92 433 92 420 V348 Q92 334 106 334 Z',
              f'url(#{p}pane)', stroke='#e9edf2', sw=1.3, sop=0.34),
         line(100, 435.5, 828, 435.5, '#0a0b10', 2.2, 0.4),
         line(112, 332.5, 500, 332.5, '#ffffff', 1.6, 0.55)]
    if bare:
        tri = 'M131 356 Q133 352 136 356 L158 384 Q160 388 155 388 H112 Q107 388 109 384 Z'
        bar = 'M112 394 H156 Q162 400 156 407 H112 Q106 400 112 394 Z'
        for d, dx, op in ((tri, 0, 0.42), (bar, 0, 0.42), ('M768 366 H794 Q802 374 794 382 H768', 0, 0.22)):
            s += [path(d, stroke='#05060a', sw=3, sop=op, extra='transform="translate(1.5 2)"'),
                  path(d, stroke='#dfe4ec', sw=1.5, sop=op)]
        s += [rect(93, 347, 80, 68, 'none', 10, stroke='#e9edf2', sw=1, sop=0.25),
              rect(748, 354, 62, 52, 'none', 10, stroke='#e9edf2', sw=1, sop=0.14),
              line(720, 336, 832, 432, '#ffffff', 1.4, 0.18)]
    return s


def reflections(bare):
    s = []
    # the two moulded ribs that cross the whole window
    for y, strength in ((189, 1.0), (332, 0.75)):
        s += [line(28, y + 3, 904, y + 3, '#05070c', 2, 0.28),
              line(30, y, 902, y, '#dfe5ee', 2.2, 0.34 * strength)]
        for x0, x1, op in ((30, 400, 0.85), (590, 900, 0.9), (400, 590, 0.35)):
            s.append(sliver(x0, y, x1, y, 2.6 if bare else 3.4, '#f7f9fc', op * strength))
    s += [line(30, 508, 30, 520, '#ffffff', 1, 0.2),
          path('M60 150 Q96 70 190 38', stroke='#ffffff', sw=7, sop=0.07, cap='round'),
          path('M52 168 Q66 130 92 100', stroke='#ffffff', sw=2, sop=0.35, cap='round'),
          path('M740 36 Q850 66 886 170', stroke='#ffffff', sw=6, sop=0.08, cap='round'),
          path('M580 131 q40 -30 66 -22 M106 606 q10 -30 48 -44', stroke='#ffffff', sw=0.9, sop=0.3)]
    return s


def window_rim(p, bare):
    """Thickness of the clear shell seen at the edge of the window."""
    band = '#8d7a52' if bare else '#dbe4ec'
    inner = [path(WINDOW, stroke=band, sw=30, sop=0.22 if bare else 0.2),
             path(WINDOW, stroke=band, sw=17, sop=0.34 if bare else 0.3),
             path(WINDOW, stroke='#1c1e26' if bare else '#3f4a56', sw=22, sop=0.08),
             path(WINDOW, stroke='#1c1e26' if bare else '#3f4a56', sw=11, sop=0.2),
             path(WINDOW, stroke='#1c1e26' if bare else '#55606c', sw=6, sop=0.55)]
    # the far side of the wall: the outline again, drawn in by its thickness
    wall = 'translate(465 263) scale(0.972 0.952) translate(-465 -263)'
    inner.append(group([path(WINDOW, stroke='#0d0f16', sw=2.6, sop=0.22),
                        path(WINDOW, stroke='#f2f6fb', sw=1.1, sop=0.34 if bare else 0.5)], wall))
    return group(inner, clip=f'{p}win')


# ---------------------------------------------------------------- silver frame
def frame(p, bare, rng):
    shape = f'{OUTLINE} {WINDOW} {BAY_CUT} {HOLES}'
    s = [path(shape, f'url(#{p}silver)', extra='fill-rule="evenodd"')]
    tones = [ellipse(470, -10, 520, 130, f'url(#{p}glow)', 0.75 if bare else 0.2),
             ellipse(30, 570, 270, 220, f'url(#{p}dim)', 0.45 if bare else 0.05),
             ellipse(900, 40, 200, 150, f'url(#{p}glow)', 0.35 if bare else 0.15)]
    metal = flatten(f'{OUTLINE} {WINDOW} {BAY_CUT}')
    if bare:
        tones += grain_paths(rng, metal, ((('#eef0fa', 0.95, 0.38), ('#d3d7e6', 1.5, 0.28)),
                                          (('#474b5c', 0.9, 0.34), ('#63687a', 1.4, 0.24))), (3.1, 2.6), (1, 1))
    else:
        tones += grain_paths(rng, metal, ((('#fbfdff', 1.3, 0.86), ('#e2edf9', 1.9, 0.7)),
                                          (('#6f7d91', 1.1, 0.68), ('#8a99ad', 1.7, 0.7))), (3.5, 3.0), (1, 2))
    # lit lip round the window and the bottom openings
    tones += [path(WINDOW, stroke='#f4f7fc', sw=8, sop=0.5), path(WINDOW, stroke='#30343f', sw=3.4, sop=0.75),
              path(BAY_CUT, stroke='#eef2f8', sw=5.5, sop=0.6), path(BAY_CUT, stroke='#3a3f4a', sw=1.8, sop=0.6)]
    s.append(group(tones, clip=f'{p}frame'))
    # outer edge
    s += [path(OUTLINE, stroke='#4b505c' if bare else '#6d7887', sw=2.4),
          path('M8 540 V24 Q8 8 26 8 H902 Q920 8 920 24 V553 Q920 577 896 577 H790', stroke='#f2f5fa',
               sw=1.2, sop=0.5),
          path('M11 545 V26 Q11 11 28 11 H900 Q917 11 917 26', stroke='#545b69', sw=0.9, sop=0.4),
          line(2.5, 420, 2.5, 500, '#262a33', 3, 0.55)]
    # moulded dimples and the two lines beside the bottom screw
    for x, y, r, op in ((32, 62, 3.4, 0.7), (504, 37, 11, 0.4), (904, 86, 12, 0.35), (30, 602 - 0, 12, 0.35),
                        (904, 509, 13, 0.4), (24, 500, 5, 0.35), (397, 503, 12, 0.45), (530, 503, 12, 0.45)):
        s += [circle(x, y, r, '#8f96a6', op=round(op * 0.35, 2)),
              path(arc(x, y, r, 190, 320), stroke='#4d5362', sw=1.1, sop=op),
              path(arc(x, y, r, 10, 140), stroke='#ffffff', sw=1.1, sop=op)]
    for x in (417.5, 511):
        s += [line(x, 474, x, 523, '#596071', 1.6, 0.7), line(x + 1.8, 474, x + 1.8, 523, '#ffffff', 1.1, 0.6)]
    s += [path('M186 527 L192 520 H300 M628 520 H736 L742 527', stroke='#596071', sw=1, sop=0.45),
          path('M372 522 H556', stroke='#f6f8fc', sw=2, sop=0.8), path('M372 525 H556', stroke='#3a3f4a', sw=1.6, sop=0.8)]
    # two small blind pins
    for x in (108, 818):
        s += [circle(x, 529, 17, '#d9dee8', op=0.55), circle(x, 529, 15, '#4a4e58', stroke='#2a2d36', sw=1.2),
              circle(x, 529, 11, '#6b7079'), circle(x, 529, 4.6, '#b9bfc9'),
              rect(x - 2.4, 526.6, 4.8, 4.8, '#1d2028', 0.8),
              path(arc(x, 529, 13.2, 20, 150), stroke='#eef2f8', sw=1.4, sop=0.65, cap='round')]
    return s


def capstan_rings(p, bare, rng):
    s = []
    for cx in CAPSTANS:
        outer = (f'M{cx - 29} 543.5 a29 30 0 1 0 58 0 a29 30 0 1 0 -58 0 Z')
        hole = (f'M{cx - 7} 527 h14 q13 0 13 13 v8 q0 13 -13 13 h-14 q-13 0 -13 -13 v-8 q0 -13 13 -13 Z')
        ring = [[(cx + rx * math.cos(i / 24 * math.tau), 543.5 + ry * math.sin(i / 24 * math.tau))
                 for i in range(24)] for rx, ry in ((28, 29), (15, 18))]
        s += [path(f'{outer} {hole}', f'url(#{p}silver2)', extra='fill-rule="evenodd"'),
              *grain_paths(rng, ring, ((('#f4f7ff', 1.4, 0.65),), (('#545b6c', 1.3, 0.55),)), (3.6, 3), (1, 1)),
              path(outer, stroke='#59606e', sw=1.6, sop=0.85),
              path(arc(cx, 543.5, 26.5, 185, 320), stroke='#ffffff', sw=2.6, sop=0.75, cap='round'),
              path(arc(cx, 543.5, 26.5, 20, 130), stroke='#4d5362', sw=2.4, sop=0.55, cap='round'),
              path(hole, f'url(#{p}floor)' if bare else '#14161b', fop=1 if bare else 0.86, stroke='#2a2e38', sw=3,
                   sop=0.85),
              path(f'M{cx - 17} 552 q3 10 15 10 h10', stroke='#eef2f8', sw=1.4, sop=0.6),
              path(f'M{cx - 17} 545 q2 14 17 14 h6 q10 -1 11 -11 q-6 7 -17 6 q-12 -1 -17 -9 Z', '#3b3f47',
                   op=0.85 if bare else 0.6)]
    return s


# ---------------------------------------------------------------- bottom bay
def bay(p, bare):
    """The clear raised head bay and what its openings show."""
    s = []
    openings = group([rect(0, 515, W, 71, f'url(#{p}floor)')], clip=f'{p}cut')
    s.append(openings)
    # shadowed square openings at both ends and, on the scan, the head cavity
    for x in (167, 716):
        for grow, op in ((0, 0.45), (2, 0.2), (4.5, 0.12)):
            s.append(rect(x - grow, 533 - grow, 46 + 2 * grow, 38 + 2 * grow, '#15161a', 3 + grow,
                          op=round(op * (0.45 if bare else 0.85), 2)))
        s.append(path(f'M{x} 571 V533 H{x + 46}', stroke='#15161a', sw=5, sop=0.35 if bare else 0.5))
    if not bare:
        ends = [rect(150, 524, 70, 54, '#101216', op=0.5), rect(708, 524, 72, 54, '#101216', op=0.5),
                circle(241, 553, 21.5, '#101216', op=0.34), circle(687, 553, 21.5, '#101216', op=0.34)]
        s += [group(ends, clip=f'{p}cut'), path(BAY_CUT, stroke='#15171d', sw=1.6, sop=0.75),
              path('M385 527 H543 L538 556 H524 V550 H406 V556 H390 Z', '#1d1c19', fop=0.64),
              path('M390 531 H538 M398 536 V566 M530 536 V566', stroke='#0f1013', sw=3, sop=0.6)]
    for cx in (241, 687):
        s += [circle(cx, 553, 21.5, '#ffffff', op=0.08),
              path(arc(cx, 553, 21.5, 10, 170), stroke='#eef2f8', sw=1.5, sop=0.55, cap='round'),
              path(arc(cx, 553, 23.5, 20, 160), stroke='#20232b', sw=1.3, sop=0.45, cap='round'),
              path(arc(cx, 553, 17, 60, 130), stroke='#ffffff', sw=0.9, sop=0.35)]
    # clear spring posts beside the head opening
    for x, dx in ((386, 1), (541, -1)):
        s += [rect(x - 13, 530, 27, 40, '#ffffff', 3, op=0.14, stroke='#f4f7fc', sw=1.2, sop=0.65),
              path(f'M{x - 7} 534 V562 M{x + 6 * dx} 536 V556', stroke='#23262e', sw=2, sop=0.6),
              circle(x, 556, 5, '#c6ccd6', stroke='#2b2f38', sw=1.2),
              path(f'M{x - 9} 540 h16 M{x - 9} 567 h18', stroke='#ffffff', sw=1.4, sop=0.7)]
    s += [line(398, 527, 530, 527, '#15161a', 3, 0.7), line(370, 575, 558, 575, '#f1f4fa', 1.4, 0.55)]
    # the clear trapezoid
    s += [path(BAY, '#ffffff', fop=0.05),
          path('M173 440 L146 586 M753 440 L783 586', stroke='#30343d', sw=3.6, sop=0.45),
          path('M176 442 L150 586 M750 442 L779 586', stroke='#f4f7fc', sw=1.8, sop=0.72),
          path('M187 456 L166 532 M739 456 L761 532', stroke='#ffffff', sw=1, sop=0.5),
          path('M173 440 L190 456 L170 533 L150 586 L146 586 Z M753 440 L736 456 L757 533 L779 586 L783 586 Z',
               '#ffffff', fop=0.13),
          rect(176, 440, 574, 15, '#ffffff', 3, op=0.15),
          line(174, 440.5, 752, 440.5, '#f6f8fc', 2, 0.85), line(176, 437, 750, 437, '#14161d', 2.4, 0.4),
          line(188, 447.5, 740, 447.5, '#1b1e27', 1.8, 0.45), line(188, 455.5, 740, 455.5, '#eef2f8', 1.6, 0.62),
          line(190, 458.5, 738, 458.5, '#14161d', 1.4, 0.35),
          sliver(200, 441, 520, 441, 3, '#ffffff', 0.9), sliver(600, 455, 730, 455, 2.4, '#ffffff', 0.7)]
    if bare:
        # the dark post at the left end of the bay's top lip
        s.append(path('M178 444 Q171 445 170 452 L166 479 H179 L185 456 H196 V444 Z', '#08090d', fop=0.85))
    # bottom rail of the bay
    s += [rect(150, 576, 628, 9, '#ffffff', 2, op=0.16), line(150, 576, 778, 576, '#eef2f8', 1.2, 0.45),
          line(150, 584, 778, 584, '#2c3039', 1.6, 0.55)]
    for x in (312, 572):
        s.append(rect(x, 574, 44, 11, '#ffffff', 2, op=0.16, stroke='#f4f7fc', sw=1, sop=0.55))
    return s


# ---------------------------------------------------------------- tabs and screws
def tabs(p):
    s = []
    for x in (122, 769):
        s += [rect(x, 1, 37, 29, '#c9d2dc', 3, op=0.4, stroke='#eef2f8', sw=1.2, sop=0.7),
              rect(x + 7, 7, 23, 17, 'none', 2, stroke='#3c424e', sw=1.1, sop=0.4),
              line(x + 4, 28, x + 33, 28, '#2c3039', 1.4, 0.5)]
    for x0, leg in ((67, 59), (808, 858)):
        # chamfered on the corner that faces the middle of the shell
        body = (f'M{x0} 3 H{x0 + 54} V40 L{x0 + 44} 51 H{x0} Z' if x0 < W / 2
                else f'M{x0} 3 H{x0 + 54} V51 H{x0 + 10} L{x0} 40 Z')
        s += [rect(x0 - 3, 1, 58, 53, '#10141a', 4, op=0.22),
              rect(leg, 28, 11, 30, '#0d2a14', 2),
              path(body, f'url(#{p}green)'),
              line(x0 + 2, 4.5, x0 + 52, 4.5, '#6fcf73', 1.8, 0.8),
              line(x0 + (2 if x0 < W / 2 else 11), 49.5, x0 + (43 if x0 < W / 2 else 52), 49.5, '#0a3a14', 3, 0.9),
              path(f'M{x0 + 15} 17 V34 Q{x0 + 15} 38 {x0 + 19} 38 H{x0 + 33} Q{x0 + 37} 38 {x0 + 37} 34 V17',
                   stroke='#0b4a18', sw=2.8, sop=0.65, cap='round'),
              path(f'M{x0 + 18} 19 V34 H{x0 + 34} V19', stroke='#5fbe64', sw=1.2, sop=0.55),
              line(x0 + 20, 35, x0 + 31, 35, '#c9f2cb', 2.4, 0.85, 'round'),
              line(x0 + 7, 8, x0 + 7, 44, '#63c268', 1.4, 0.45),
              path(f'M{x0 + 42} 4 V50', stroke='#0a3a14', sw=5, sop=0.3)]
    return s


# centre and slot angle
SCREWS = ((33, 28, 12), (895, 28, -20), (465, 64, 40), (464, 483, 8), (33, 551, 30), (894, 551, -8))


def screws(p):
    s = []
    for cx, cy, a in SCREWS:
        s += [circle(cx, cy, 26, '#aeb5c2', op=0.55),
              circle(cx, cy, 25.5, stroke='#343945', sw=2, op=0.75),
              path(arc(cx, cy, 23, 20, 210), stroke='#f4f7fc', sw=2.4, sop=0.75, cap='round'),
              circle(cx, cy, 20, '#555a64', stroke='#7b828f', sw=1.6),
              circle(cx + 0.6, cy + 1.6, 17, '#121109', op=0.9),
              circle(cx, cy, 15.4, f'url(#{p}chrome)', stroke='#25221b', sw=1)]
        # cross recess: tapered arms, the lower walls catching some light
        for turn in (a, a + 90):
            dx, dy = (math.cos(math.radians(turn)), math.sin(math.radians(turn)))
            d = f'M{cx - 8.4 * dx:.1f} {cy - 8.4 * dy:.1f} L{cx + 8.4 * dx:.1f} {cy + 8.4 * dy:.1f}'
            s += [path(d, stroke='#d6cfbd', sw=4.2, sop=0.55, cap='round',
                       extra='transform="translate(0.7 1)"'),
                  path(d, stroke='#2c2820', sw=3.8, cap='round')]
        s += [circle(cx, cy, 3.4, '#211e18'),
              path(arc(cx, cy, 11.5, 50, 140), stroke='#b8b1a0', sw=2.2, sop=0.6, cap='round'),
              crescent(cx, cy, 12, 205, 325, 5, '#ffffff', 0.97),
              crescent(cx, cy, 13, 35, 115, 1.8, '#d9d4c6', 0.6),
              circle(cx - 8.6, cy - 3, 1.4, '#ffffff', op=0.9)]
    return s


# ---------------------------------------------------------------- print
def logo(bare):
    """Wireframe gem and outlined TDK, embossed into the window."""
    v = ((384, 134), (402, 134), (415, 158), (405, 172), (381, 171), (372, 158))
    mid, top = (394, 156), (393, 134)
    gem = 'M' + ' L'.join(f'{x} {y}' for x, y in v) + ' Z'
    inner = ' '.join(f'M{mid[0]} {mid[1]} L{x} {y}' for x, y in v)
    inner += (f' M{top[0]} {top[1]} L372 158 L405 172 M{top[0]} {top[1]} L415 158 L381 171 '
              'M372 158 L415 158 M384 134 L415 158 M402 134 L372 158')
    letters = ('M416 136 H463 V146 H446 V170 H433 V146 H416 Z '
               'M470 136 H492 C505 136 511 143 511 153 C511 163 505 170 492 170 H470 Z '
               'M481 145 H491 Q499 145 499 153 Q499 161 491 161 H481 Z '
               'M517 136 H528 V149 L542 136 H556 L537 153 L556 170 H542 L528 157 V170 H517 Z')
    shadow = 'transform="translate(1.4 1.8)"'
    s = []
    if bare:
        s += [path(gem, '#c9d0dc', fop=0.12), path(letters, '#c9d0dc', fop=0.16, extra='fill-rule="evenodd"')]
        for d, sw in ((gem, 1.6), (inner, 0.9), (letters, 1.35)):
            s += [path(d, stroke='#0a0b10', sw=sw + 0.4, sop=0.4, extra=shadow),
                  path(d, stroke='#dfe3ea', sw=sw * 0.9, sop=0.72)]
    else:
        s += [path(gem, '#4d555f', fop=0.55), path(letters, '#4d555f', fop=0.72, extra='fill-rule="evenodd"')]
        for d, sw, op in ((gem, 1.2, 0.65), (inner, 0.9, 0.75), (letters, 0.9, 0.42)):
            s += [path(d, stroke='#22262e', sw=sw, sop=0.55, extra=shadow),
                  path(d, stroke='#c3ccd6', sw=sw, sop=op)]
    return s


def strip(rng):
    """The gridded write-on label of the labelled photo."""
    ink = '#14161b'
    s = [rect(98, 338, 737, 94, '#0b0d12', 10, op=0.35),
         rect(97, 336, 737, 93, 'url(#fr_paper)', 9, stroke='#c3c9ce', sw=1)]
    grid = ''.join(f'M{x:.1f} 338 V427 ' for x in (165.5, 213, 258, 305, 351, 397, 443, 489, 536, 582, 629, 674))
    s.append(path(grid, stroke='#c9d0d2', sw=1.1, sop=0.85))
    s.append(path('M99 356 H676 M99 374.5 H676 M99 393 H676 M99 410 H676', stroke='#d5dbdc', sw=1.1, sop=0.8))
    s += [rect(125, 358, 36, 36, ink, 2),
          path('M131.6 388 L139.6 364.4 H147 L155 388 H148.6 L147.2 383 H139.4 L138 388 Z '
               'M140.8 378 H145.8 L143.3 369.6 Z', '#ffffff', extra='fill-rule="evenodd"'),
          fitted_text('90', 'Arial Bold.ttf', (129, 422), (157, 422), 19, '#23862f', halo=False),
          fitted_text('Noise Reduction', 'Arial.ttf', (684, 371.5), (809.5, 371.5), 12, ink, halo=False),
          path('M691 382 H686.5 V398 H691 M804 382 H808.5 V398 H804', stroke=ink, sw=1.7),
          rect(686, 405, 17, 16.5, 'none', stroke=ink, sw=1.8),
          fitted_text('IN', 'Arial.ttf', (708, 421.5), (728, 421.5), 16.5, ink, halo=False),
          rect(740, 405, 17, 16.5, 'none', stroke=ink, sw=1.8),
          fitted_text('OUT', 'Arial.ttf', (761.5, 421.5), (809, 421.5), 16.5, ink, halo=False)]
    s += speckle(rng, (('#7d8a80', 500, 1.2, 0.12),), (100, 831), (339, 426))
    return s


def wear(rng, bare):
    s = []
    for x, y, dx, dy, bow, op in (
            (86, 118, 40, -34, 3, 0.18), (596, 130, 58, -24, -4, 0.2), (700, 424, 44, 6, 2, 0.14),
            (330, 90, 20, 26, 2, 0.1), (830, 300, 14, 50, -2, 0.12), (150, 470, 60, 18, -3, 0.12),
            (520, 398, 70, -5, 3, 0.09), (64, 300, 8, 44, 2, 0.14), (606, 486, 30, 9, -1, 0.18)):
        s.append(path(f'M{x} {y} q{dx / 2} {dy / 2 + bow} {dx} {dy}', stroke='#eef2fb', sw=0.7, sop=op, cap='round'))
    for _ in range(70):
        x, y = rng.uniform(8, 920), rng.uniform(8, 578)
        s.append(circle(round(x, 1), round(y, 1), round(rng.uniform(0.4, 1.1), 1),
                        '#f4f6fc' if rng.random() < 0.65 else '#08090d', op=round(rng.uniform(0.15, 0.55), 2)))
    # sensor noise: coarse on the scan, fine on the photograph
    if bare:
        s += speckle(rng, (('#dfe4f4', 1500, 1.4, 0.07), ('#05060a', 1500, 1.4, 0.11)), (4, 922), (4, 582))
    else:
        s += speckle(rng, (('#e8eefa', 3000, 1.5, 0.11), ('#05060a', 3000, 1.4, 0.09)), (4, 922), (4, 582))
    for _ in range(70):
        x, y = rng.uniform(40, 890), rng.uniform(30, 490)
        dx, dy = rng.uniform(-14, 14), rng.uniform(-9, 9)
        s.append(path(f'M{x:.1f} {y:.1f}q{dx / 2 + dy / 5:.1f} {dy / 2 - dx / 5:.1f} {dx:.1f} {dy:.1f}',
                      stroke='#f2f5fc', sw=0.5, sop=round(rng.uniform(0.07, 0.24), 2), cap='round'))
    for x, y, rx, ry, op in ((180, 95, 130, 70, 0.07), (760, 120, 110, 90, 0.08), (480, 300, 70, 130, 0.05),
                             (150, 400, 110, 60, 0.05), (700, 470, 150, 40, 0.08), (870, 300, 40, 150, 0.07)):
        s.append(ellipse(x, y, rx, ry, f'url(#{'fb_' if bare else 'fr_'}milk)', op))
    return s


def front(bare):
    p = 'fb_' if bare else 'fr_'
    rng = random.Random(91 if bare else 90)
    if bare:
        silver = [(0, '#c8cbd8', 1), (0.14, '#b5b8c6', 1), (0.5, '#9ea1af', 1), (0.82, '#9093a1', 1), (1, '#999ca9', 1)]
        floor = [(0, '#7a6b48', 0.55), (1, '#5a5038', 0.62)]
    else:
        silver = [(0, '#b7c4d1', 1), (0.3, '#b9c6d3', 1), (0.65, '#bcc7d6', 1), (1, '#bac5d4', 1)]
        tint = [(0, '#6c8092', 0.14), (0.5, '#a8b6c2', 0.06), (0.8, '#c8d2dc', 0.12), (1, '#c8d2dc', 0.12)]
        floor = [(0, '#5c6066', 0.5), (1, '#7d828a', 0.35)]
    defs = (lin(f'{p}silver', silver)
            + lin(f'{p}silver2', silver[::-1] if not bare else [(0, '#b9bcc9', 1), (1, '#767a87', 1)], 0, 0, 0.5, 1)
            + ('' if bare else lin(f'{p}tint', tint)) + lin(f'{p}floor', floor)
            + lin(f'{p}pane', [(0, '#ffffff', 0.09), (0.15, '#ffffff', 0.025), (0.85, '#ffffff', 0.015),
                               (1, '#ffffff', 0.07)])
            + lin(f'{p}green', [(0, '#3f9a3c' if bare else '#1f9a3a', 1), (0.6, '#2c7a2a' if bare else '#12832a', 1),
                                (1, '#1e5a1e' if bare else '#0f6b22', 1)])
            + rad(f'{p}chrome', [(0, '#8d867a', 1), (0.55, '#6d685d', 1), (0.84, '#c4bfb4', 1), (1, '#48443b', 1)],
                  '0.42', '0.38', '0.62')
            + rad(f'{p}glow', [(0, '#ffffff', 0.55), (1, '#ffffff', 0)])
            + rad(f'{p}milk', [(0, '#eef3f8', 1), (1, '#eef3f8', 0)])
            + rad(f'{p}dim', [(0, '#0c0d14', 1), (1, '#0c0d14', 0)])
            + ('' if bare else lin('fr_paper', [(0, '#f3f7f8', 1), (0.5, '#fbfdfc', 1), (1, '#eef2f2', 1)]))
            + f'<clipPath id="{p}win"><path d="{WINDOW}"/></clipPath>'
            + f'<clipPath id="{p}cut"><path d="{BAY_CUT}"/></clipPath>'
            + f'<clipPath id="{p}body"><path d="{OUTLINE}"/></clipPath>'
            + f'<clipPath id="{p}frame"><path d="{OUTLINE} {WINDOW} {BAY_CUT} {HOLES}" clip-rule="evenodd"/></clipPath>')
    s = [group(window_glass(p, bare) + pane(p, bare), clip=f'{p}win'), window_rim(p, bare)]
    s += reflections(bare) + logo(bare)
    s += frame(p, bare, rng) + capstan_rings(p, bare, rng) + bay(p, bare) + tabs(p) + screws(p)
    if not bare:
        s += strip(rng)
    s.append(group(wear(rng, bare), clip=f'{p}body'))
    return svg(defs, s)


# ---------------------------------------------------------------- output
def main():
    layers = {'shell': shell(), 'back_bare': back_bare(), 'pack': pack(), **hubs(), 'hub_light': hub_light(),
              'front': front(False), 'front_bare': front(True)}
    geometry = dict(hubs=HUBS, hub_r=HUB_R, pack_max=PACK_MAX_R, window=(10, 10, 908, 510, 0),
                    drums=DRUMS, drum_r=DRUM_R)
    # blank middle of the write-on strip, between "90" and "Noise Reduction"
    build('tdk_mar', layers, **geometry, label=(182, 357, 484, 52), on_label=True, over_hubs=('front',),
          left_fill=0.55, hub_art=('hub', 'hub_notch'))
    build('tdk_mar', layers, **geometry, label=(222, 370, 484, 54), on_label=False, over_hubs=('front_bare',),
          left_fill=1.0, tag='_bare', below=('shell', 'back_bare'), hub_art=('hub_bare_left', 'hub_bare_right'))


if __name__ == '__main__':
    main()
