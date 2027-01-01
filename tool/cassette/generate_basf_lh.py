# /// script
# dependencies = ["fonttools"]
# ///
"""Hand-authored vector layers of the BASF LH-E I 90 cassette (black shell, side 2).

All geometry lives in a 928x586 space. Shapes inside `zoom(x, y, k)` use the
pixels of that k-times view with its origin at (x, y).
    uv run tool/cassette/generate_basf_lh.py
"""
import math
import random

from fontTools.misc.transform import Transform
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from art import H, W, arc, build, circle, grain, group, line, path, rect, svg, zoom
from svg_util import lin, rad

HUBS = ((268.5, 264.5), (660.5, 264.5))
HUB_R = 52
HOLE_R = 58.4
WINDOW = (350, 202, 228, 127, 3)
OUTLINE = ('M23 0 H905 A23 23 0 0 1 928 23 V564 A22 22 0 0 1 906 586 H22 A22 22 0 0 1 0 564 V23 '
           'A23 23 0 0 1 23 0 Z')


def hole(cx, cy, r):
    return f'M{cx - r} {cy}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0Z'


def box(x0, y0, x1, y1, r=0):
    return (f'M{x0 + r} {y0}H{x1 - r}Q{x1} {y0} {x1} {y0 + r}V{y1 - r}Q{x1} {y1} {x1 - r} {y1}'
            f'H{x0 + r}Q{x0} {y1} {x0} {y1 - r}V{y0 + r}Q{x0} {y0} {x0 + r} {y0}Z')


x, y, w, h, r = WINDOW
HOLES = box(x, y, x + w, y + h, r) + ''.join(hole(cx, cy, HOLE_R) for cx, cy in HUBS)


def holed(d, fill, op=None):
    return path(d + HOLES, fill, op=op, extra='fill-rule="evenodd"')


def ink_text(text, box_, fill, face=0, sw=0.0):
    """Helvetica (0 regular, 1 bold) outlines whose ink fills box_ = (x0, y0, x1, y1)."""
    font = TTFont('/System/Library/Fonts/Helvetica.ttc', fontNumber=face)
    cmap, glyphs, hmtx = font.getBestCmap(), font.getGlyphSet(), font['hmtx']

    def draw(pen):
        x = 0
        for ch in text:
            name = cmap[ord(ch)]
            glyphs[name].draw(TransformPen(pen, Transform().translate(x, 0)))
            x += hmtx[name][0]

    bounds = BoundsPen(glyphs)
    draw(bounds)
    bx0, by0, bx1, by1 = bounds.bounds
    x0, y0, x1, y1 = box_
    sx, sy = (x1 - x0) / (bx1 - bx0), (y1 - y0) / (by1 - by0)
    pen = SVGPathPen(glyphs, ntos=lambda v: f'{v:.1f}')
    draw(TransformPen(pen, Transform(sx, 0, 0, -sy, x0 - bx0 * sx, y1 + by0 * sy)))
    return path(pen.getCommands(), fill, stroke=fill if sw else None, sw=sw)


# ---------------------------------------------------------------- behind the packs
def shell():
    defs = (lin('sh_glass', [(0, '#454f5d', 1), (0.5, '#556274', 1), (1, '#434f66', 1)])
            + rad('sh_blue', [(0, '#5f84bc', 0.95), (0.4, '#5a7cad', 0.72), (0.7, '#54719a', 0.32), (1, '#54719a', 0)])
            + rad('sh_pale', [(0, '#737d89', 0.45), (1, '#737d89', 0)])
            + f'<clipPath id="sh_win"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')
    glass = [rect(x, y, w, h, 'url(#sh_glass)'),
             '<ellipse cx="428" cy="330" rx="62" ry="80" fill="url(#sh_blue)"/>',
             '<ellipse cx="442" cy="215" rx="55" ry="60" fill="url(#sh_pale)"/>']
    return svg(defs, [path(OUTLINE, '#070b0e'), group(glass, clip='sh_win')])


def pack():
    defs = rad('pk_face', [(0, '#424450', 1), (0.95, '#3f414d', 1), (1, '#4b505b', 1)])
    s = [circle(100, 100, 100, 'url(#pk_face)')]

    # feathered wedges where the window shows the wound tape
    for at, spread, color, op in ((-26, 17, '#79819a', 0.045), (206, 19, '#79819a', 0.04),
                                  (24, 14, '#12121a', 0.07), (160, 15, '#12121a', 0.06),
                                  (-6, 5, '#8c93a8', 0.025)):
        for k in (1.0, 0.78, 0.56, 0.36, 0.18):
            a0, a1 = math.radians(at - spread * k), math.radians(at + spread * k)
            s.append(path(f'M100 100 L{100 + 99.6 * math.cos(a0):.1f} {100 + 99.6 * math.sin(a0):.1f} '
                          f'A99.6 99.6 0 0 1 {100 + 99.6 * math.cos(a1):.1f} {100 + 99.6 * math.sin(a1):.1f}Z',
                          color, fop=op))
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- hubs
def hub():
    """Milky spool: bore and ring melting into one another, six inward drive teeth."""
    defs = rad('hb_body', [(0, '#899097', 1), (0.6, '#888f96', 1), (0.74, '#848b91', 1), (0.81, '#959da1', 1),
                           (0.93, '#929b9f', 1), (1, '#666e73', 1)])
    s = [circle(100, 100, 100, 'url(#hb_body)')]
    for k in range(6):
        a = 26 + 60 * k
        tooth = 'M164 90 H184 V110 H164 Q158 109 158 104 V96 Q158 91 164 90 Z'
        s.append(group([
            path(tooth, stroke='#667076', sw=7, sop=0.1, extra='transform="translate(0 3)"'),
            path(tooth, stroke='#a8b2b6', sw=5, sop=0.22),
            path(tooth, '#a9b3b7', op=0.75),
            line(162, 95, 182, 95, '#c3cbce', 8, 0.28, 'round'),
            line(162, 95, 182, 95, '#cdd4d6', 3.6, 0.45, 'round'),
            line(162, 107, 182, 107, '#7b858b', 4, 0.28, 'round'),
        ], f'rotate({a} 100 100)'))
    return svg(defs, s, '0 0 200 200')


def hub_light():
    defs = (lin('hl_shade', [(0, '#f4f8fa', 0.06), (0.45, '#f4f8fa', 0), (0.65, '#1c242d', 0),
                             (1, '#1c242d', 0.2)], 0.15, 0, 0.8, 1)
            + rad('hl_cloud', [(0, '#c6ccd2', 0.34), (0.5, '#c0c7ce', 0.17), (1, '#c0c7ce', 0)])
            + rad('hl_blue', [(0, '#b3c6d4', 0.42), (1, '#b3c6d4', 0)])
            + rad('hl_warm', [(0, '#5d5a62', 0.13), (1, '#5d5a62', 0)]))
    s = [circle(100, 100, 99, 'url(#hl_shade)'),
         '<ellipse cx="112" cy="76" rx="76" ry="46" fill="url(#hl_cloud)"/>',
         '<ellipse cx="126" cy="116" rx="58" ry="36" fill="url(#hl_cloud)"/>',
         '<ellipse cx="74" cy="118" rx="50" ry="46" fill="url(#hl_warm)"/>',
         '<ellipse cx="58" cy="148" rx="46" ry="34" fill="url(#hl_blue)"/>']
    for sw, op in ((17, 0.08), (11, 0.1), (5, 0.12)):
        s.append(path(arc(100, 100, 87, 100, 196), stroke='#c1d2da', sw=sw, sop=op, cap='round'))
    for sw, op in ((7, 0.08), (4, 0.1), (1.8, 0.15)):
        s.append(path(arc(100, 100, 77, 92, 204), stroke='#ccdae0', sw=sw, sop=op, cap='round'))
    s.append(path(arc(100, 100, 74, 100, 195), stroke='#4d545c', sw=3.4, sop=0.2, cap='round'))
    for sw, op in ((7, 0.16), (3, 0.4)):
        s.append(path(arc(100, 100, 94, -18, 58), stroke='#30383d', sw=sw, sop=op, cap='round'))
    for sw, op in ((6, 0.12), (2.2, 0.28)):
        s.append(path(arc(100, 100, 96, 188, 258), stroke='#dde4e6', sw=sw, sop=op, cap='round'))
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- shell front
def value_noise(rng, cell_x, cell_y):
    """Smooth random field in 0..1, for texture whose density is uneven."""
    grid = {}

    def at(px, py):
        gx, gy = px / cell_x, py / cell_y
        ix, iy = int(gx), int(gy)
        fx, fy = gx - ix, gy - iy

        def v(a, b):
            if (a, b) not in grid:
                grid[a, b] = rng.random()
            return grid[a, b]

        top = v(ix, iy) * (1 - fx) + v(ix + 1, iy) * fx
        low = v(ix, iy + 1) * (1 - fx) + v(ix + 1, iy + 1) * fx
        return top * (1 - fy) + low * fy

    return at


def specks(rng, count, region, keep, length=(1, 1)):
    """`count` horizontal dashes (x, y, length) where `keep` accepts both ends, bunched unevenly."""
    x0, y0, x1, y1 = region
    field = value_noise(rng, 34, 7)
    out = []
    while len(out) < count:
        px, py, n = rng.randint(x0, x1), rng.randint(y0, y1), rng.randint(*length)
        if keep(px, py) and keep(px + n, py) and rng.random() < 0.15 + field(px, py) ** 2 * 1.7:
            out.append((px, py, n))
    return out


def dashes(points, color, sw, op, shift=(0, 0)):
    """One path for many dashes, in relative moves to keep the file small."""
    d, ex, ey = '', 0, 0
    for px, py, n in sorted(points, key=lambda q: (q[1], q[0])):
        dx, dy = px - ex, py - ey
        d += f'm{dx}{"" if dy < 0 else " "}{dy}h{n}' if d else f'M{px} {py}h{n}'
        ex, ey = px + n, py
    return path(d, stroke=color, sw=sw, sop=op,
                extra=f'transform="translate({shift[0]} {shift[1]})"' if shift != (0, 0) else '')


def plain_shell(px, py):
    """The brushed parts: everything but the label, window, strip and head bay."""
    if not (2 <= px <= 926 and 2 <= py <= 584):
        return False
    if 50 < px < 875 and (40 < py < 168 or 177 < py < 418):
        return False
    flare = (py - 441) * 0.193
    return not (py > 433 and 164 - flare < px < 765 + flare)


def brushed(rng):
    s = []
    for count, length, color, sw, op in ((5200, (2, 9), '#849598', 1.0, 0.3), (5600, (2, 11), '#0a1114', 1.1, 0.44),
                                         (2200, (3, 15), '#223a47', 1.3, 0.5), (2000, (1, 3), '#b3c0bd', 0.9, 0.24),
                                         (260, (10, 34), '#0c1418', 0.9, 0.38), (180, (10, 30), '#95a3a4', 0.7, 0.24)):
        s.append(dashes(specks(rng, count, (2, 2, 920, 584), plain_shell, length), color, sw, op))
    return s


def label():
    s = [path(box(50, 39.5, 875, 168, 8), '#121c22'),
         line(56, 40, 870, 40, '#05080a', 1.6, 0.8), line(56, 168.6, 870, 168.6, '#6d7d84', 1.2, 0.55),
         path(box(58, 46.3, 862.8, 159.3, 6), 'url(#bd_paper)')]
    red = '#d32f44'
    for yy in (74.2, 95.7, 117.7, 139.7):
        s.append(line(78, yy, 849.5, yy, red, 1.65, 0.95))
    for xa, xb in ((270, 270.3), (464.2, 463.6), (658, 657.8)):
        s.append(line(xa, 74, xb, 159.3, red, 1.65, 0.95))
    dark = '#1d1d20'
    s += [path(box(75.5, 57.5, 88.3, 70.3, 1.8), dark),
          ink_text('2', (79, 60, 85, 68), '#f6f3ec', 1),
          ink_text('STEREO', (186, 58.3, 248.5, 69.4), dark, sw=0.25),
          rect(256, 58.8, 10, 10, 'none', 0.5, stroke=dark, sw=1.3),
          ink_text('NOISE RED.:', (365.5, 58.3, 460.5, 69.4), dark, sw=0.25),
          ink_text('NO.', (656, 58.3, 681.5, 69.4), dark, sw=0.25),
          ink_text('10400', (817, 148.6, 845.5, 155.6), dark, 1)]
    return s


def window_assembly(rng):
    """The smooth recess, its ribbed centre plate, hub collars and window frame."""
    s = [holed(box(49.5, 177, 874, 344, 8), '#0a1218'),
         line(54, 177.4, 870, 177.4, '#03060a', 2, 0.9), line(54, 186.5, 870, 186.5, '#52656e', 1.3, 0.65),
         line(54, 183, 870, 183, '#1d2a32', 2.4, 0.9),
         line(52, 342.5, 872, 342.5, '#47575f', 1.4, 0.7),
         path('M53 184 V336 M871 184 V336', stroke='#26343c', sw=1.4),
         holed(box(123.5, 189.5, 805, 340, 6), '#222c32')]
    # soft reflection down each smooth end
    s += [path('M112 191 L122 191 L122 338 L108 338 Q120 300 116 250 Z', '#1c2a33', op=0.8),
          path('M806 191 L818 191 Q806 270 822 338 L806 338 Z', '#1c2a33', op=0.8)]

    # moulded ribs, broken where the window and the hub collars are
    def spans(yy, x0, x1):
        cuts = [(342, 586)] if 194 < yy < 338 else []
        for cx, cy in HUBS:
            if abs(yy - cy) < 63:
                half = math.sqrt(63 ** 2 - (yy - cy) ** 2)
                cuts.append((cx - half, cx + half))
        for a, b in sorted(cuts):
            yield x0, a
            x0 = b
        yield x0, x1

    light, dark = '', ''
    yy = 192.5
    while yy < 337:
        for a, b in spans(yy, 126, 802.5):
            light += f'M{a:.1f} {yy:.1f}H{b:.1f}'
            dark += f'M{a:.1f} {yy + 2.2:.1f}H{b:.1f}'
        yy += 4.45
    s += [path(light, stroke='#414f57', sw=1.5, sop=0.6), path(dark, stroke='#121b21', sw=1.6, sop=0.75),
          path('M124 194 V334 M804.5 194 V334', stroke='#3d4c55', sw=1.6, sop=0.7)]
    def plate(px, py):
        return (125 <= px <= 803 and 190 <= py <= 339 and not 342 < px < 586
                and all(math.dist((px, py), hub_) > 63 for hub_ in HUBS))

    tooth = specks(rng, 3200, (125, 190, 802, 339), plate, (1, 2))
    s += [dashes(tooth, '#8b9da6', 1.0, 0.2), dashes(tooth, '#02060a', 1.1, 0.34, (1, 1)),
          dashes(specks(rng, 1300, (125, 190, 802, 339), plate, (1, 3)), '#1d3340', 1.1, 0.55)]
    for cx, cy in HUBS:
        s += [path(hole(cx, cy, 63) + hole(cx, cy, HOLE_R), '#1f292f', extra='fill-rule="evenodd"'),
              circle(cx, cy, 63, stroke='#111a20', sw=1.6),
              path(arc(cx, cy, 61.8, 20, 165), stroke='#5d707a', sw=1, sop=0.35),
              # the black gap round the spool, over the tape pack
              circle(cx, cy, 55, stroke='#05090b', sw=7.4),
              path(arc(cx, cy, 58.6, 15, 170), stroke='#46565e', sw=1, sop=0.5),
              path(arc(cx, cy, 55, 140, 220), stroke='#2a2c28', sw=2.4, sop=0.7)]
    # window frame
    s += [path(box(343.5, 196, 585, 336.5, 5) + box(x, y, x + w, y + h, r), '#111a1f', extra='fill-rule="evenodd"'),
          line(348, 196.5, 581, 196.5, '#5a6c75', 1.6, 0.8),
          path('M344.5 200 V332 M584 200 V332', stroke='#3f5058', sw=1.6),
          path(f'M{x - 1} {y + h + 1} V{y - 1} H{x + w + 1}', stroke='#020507', sw=2.4),
          path(f'M{x - 3} {y + h + 5} L{x + 1} {y + h + 1} H{x + w - 1} L{x + w + 3} {y + h + 5}',
               stroke='#020507', sw=2.6),
          line(348, 336.4, 581, 336.4, '#4a5c65', 1.3, 0.8)]
    return s


def emblem():
    """The old BASF tape-reel square."""
    red = '#d11a2a'
    white = '#f1e9e6'
    rings = [circle(105.1, 386.6, rr, stroke=red, sw=2.7) for rr in (8.6, 13, 17.4, 21.8, 26.2, 30.6, 35)]
    return [path(box(88, 358.3, 134.6, 403.2, 1), white),
            rect(90.8, 361, 41, 39.6, 'none'),
            group(rings, clip='bd_logo'),
            # the spiral's loose end
            path('M112.5 383 Q114.5 386 113.5 390', stroke=white, sw=2.6),
            circle(105.1, 386.6, 2.3, red),
            rect(89.5, 359.8, 22, 11.2, white),
            path(box(89.6, 360, 109.4, 369, 1.4), '#221a1c'),
            ink_text('BASF', (91.4, 361.8, 107.4, 367.4), white, 1)]


def lhei90():
    white = '#f3ebe8'

    def solid(d):
        return path(d, white, stroke=white, sw=7)

    letters = [
        solid('M125 76 L165 76 L117 385 L229 385 L221 426 L60 426 Z'),
        solid('M335 76 L373 76 L348 233 L478 233 L503 76 L563 76 L563 78 L541 76 L495 426 L455 426 L474 274 '
              'L343 274 L308 426 L269 426 Z').replace('L563 76 L563 78 L541 76', 'L541 76'),
        solid('M591 247 L695 247 L689 289 L585 289 Z'),
        solid('M810 76 L975 76 L969 113 L844 113 L827 229 L945 229 L938 269 L821 269 L803 387 L917 387 '
              'L912 426 L734 426 Z'),
        solid('M1117 76 L1319 76 L1313 114 L1235 114 L1193 387 L1258 387 L1252 426 L1051 426 L1057 387 '
              'L1132 387 L1174 114 L1111 114 Z'),
    ]
    # "90" in one-width strokes, traced at crop (530, 350) x8
    nine = [f'<ellipse cx="218" cy="186" rx="100" ry="97" fill="none" stroke="{white}" stroke-width="53" '
            'transform="rotate(12 218 186)"/>',
            path('M344 172 C345 272 287 325 208 430 L108 430 L278 252 Z', white)]
    zero = (f'<ellipse cx="533" cy="251" rx="151" ry="168" fill="none" stroke="{white}" stroke-width="50" '
            'transform="rotate(24 533 251)"/>')
    return [zoom(345, 350, 8, letters), zoom(530, 350, 8, nine + [zero])]


def iec():
    ink = '#27070f'
    return [zoom(672, 352, 8, [
        path(box(52, 47, 1332, 387, 32), stroke=ink, sw=14),
        path('M106 100 H196 C168 150 166 290 196 345 H106 Z', ink),
        path('M505 100 L486 146 H325 Q290 152 287 200 H478 L472 247 H288 Q292 297 326 299 H488 V345 H300 '
             'C232 345 207 290 207 222 C207 148 238 100 304 100 Z', ink),
        path('M800 100 V146 H632 C600 150 592 178 592 222 C592 270 602 296 634 299 H798 V345 H612 '
             'C540 343 511 292 511 222 C511 148 544 100 612 100 Z', ink),
        path('M1022 98 H1118 V344 H1022 Z', ink),
    ])]


def strip():
    s = [path(box(50, 342.8, 871, 419, 6), '#0b1218'),
         line(54, 420, 868, 420, '#55666e', 1.3, 0.6),
         *(rect(52, 419, 817, deep, '#070c10', 3, op=0.11) for deep in (3, 6, 9, 13)),
         path(box(58, 348, 862.8, 412.8, 4), 'url(#bd_red)'),
         line(62, 348.7, 858, 348.7, '#ef6a70', 1.1, 0.7), line(62, 412.2, 858, 412.2, '#7d0d18', 1.2, 0.8)]
    s += emblem()
    s.append(ink_text('BASF', (141, 357.8, 293.5, 401.8), '#2b0710', 1, sw=0.5))
    s += lhei90()
    s += iec()
    return s


TWO = ('M107 218 C105 140 150 98 237 98 C322 98 367 140 366 222 C366 285 335 318 275 350 '
       'C238 370 214 378 211 392 L365 392 L365 440 L104 440 L104 410 C106 348 140 325 198 296 '
       'C245 272 263 252 263 200 C263 164 255 148 237 148 C217 148 210 166 211 218 Z')


def bay(rng):
    s = [path('M163.5 441 Q165 432.5 175 432.5 H755 Q764 432.5 765.5 441 L793.5 586 H135.5 Z', '#121a1f'),
         line(172, 433.2, 758, 433.2, '#61737b', 1.4, 0.55),
         path('M173 449 H749 L778 586 H148 Z', '#1c262c'),
         line(178, 449.4, 746, 449.4, '#52646d', 1.2, 0.7),
         path('M164 441 L136 585 M765.5 441 L793.5 585', stroke='#4c5d65', sw=1.4, sop=0.7),
         path('M173 449 L149 585 M749 449 L777 585', stroke='#0a1014', sw=4),
         path('M181 459.5 Q182.5 454.5 189 454.5 H739 Q744.5 454.5 745.8 460 L771 570 Q772.5 577 765 577 '
              'H161 Q154.5 577 155.8 570 Z', 'url(#bd_bay)'),
         line(189, 455, 738, 455, '#6c7e86', 1.2, 0.6),
         path('M181 461 L156 571', stroke='#6c7e86', sw=1.2, sop=0.5)]
    def plate(px, py):
        flare = (py - 460) * 0.228
        if not (457 <= py <= 575 and 181 - flare < px < 744 + flare):
            return False
        return not (py > 517 and (222 < px < 362 or 567 < px < 705))

    tooth = specks(rng, 8200, (156, 457, 770, 575), plate, (1, 1))
    s += [dashes(tooth, '#93a2a6', 1.0, 0.21), dashes(tooth, '#03070a', 1.1, 0.29, (1, 1)),
          dashes(specks(rng, 2600, (156, 457, 770, 575), plate, (1, 3)), '#1b3240', 1.0, 0.45),
          dashes(specks(rng, 500, (156, 457, 770, 575), plate, (1, 2)), '#c4d0d2', 0.9, 0.2)]
    # thin lip following the groove, and the soft edges either side of it
    lip = 'M152 584 L175.5 454 Q177 448.5 183 448 H744 Q750 448.5 751.5 454 L777 584'
    edge = ('M139 586 L165.5 441 Q167 434.5 175 434.5 H754 Q762 434.5 763.5 441 L790 586')
    s += [path(edge, stroke='#05090c', sw=7, sop=0.25), path(edge, stroke='#05090c', sw=3.4, sop=0.4),
          path(lip, stroke='#03070a', sw=4.5, sop=0.45, extra='transform="translate(0 2.4)"'),
          path(lip, stroke='#6f7c76', sw=3, sop=0.16), path(lip, stroke='#7f8b83', sw=1, sop=0.55),
          path('M158 573 L182.5 461 Q184 456.5 190 456.5 H737 Q742.5 456.5 744 461 L769 573', stroke='#7d9097',
               sw=3.2, sop=0.13)]
    # the two sunken hole plates
    for x0, x1, top in ((222, 362.5, 518), (567.5, 705, 517)):
        s += [path(box(x0, top, x1, 586, 5), '#0d161c'),
              path(f'M{x0 + 4} {top + 1} H{x1 - 4}', stroke='#03070a', sw=2),
              path(f'M{x0 + 4} {top + 4} H{x1 - 4}', stroke='#03070a', sw=5, sop=0.35),
              path(f'M{x0 + 3} {top - 0.8} H{x1 - 3}', stroke='#73858c', sw=1, sop=0.35),
              path(f'M{x0 + 0.8} {top + 5} V576 M{x1 - 0.8} {top + 5} V576', stroke='#33434c', sw=1.4)]
    s += [line(362, 577.5, 568, 577.5, '#5b6d75', 1.2, 0.6), line(138, 582.5, 790, 582.5, '#47585f', 1.4, 0.65)]
    # round holes, a little metal catching the light inside
    for cx, cy in ((239, 553.3), (687, 553)):
        s += [circle(cx, cy, 20.8, '#080d10', stroke='#222e35', sw=1.6),
              f'<ellipse cx="{cx + 4}" cy="{cy}" rx="15.5" ry="19.5" fill="url(#bd_pin)"/>',
              f'<ellipse cx="{cx - 5}" cy="{cy - 1}" rx="11" ry="17" fill="url(#bd_mdark)"/>',
              path(arc(cx, cy, 20.5, 40, 140), stroke='#5f6c70', sw=1, sop=0.45)]
    for x0, x1 in ((312.5, 351), (576.5, 611)):
        s += [path(box(x0, 522.5, x1, 558.5, 14), 'url(#bd_cap)', stroke='#04080a', sw=1.8),
              path(f'M{x0 + 5} 556 Q{(x0 + x1) / 2} 561 {x1 - 5} 556', stroke='#4f3d28', sw=1.4, sop=0.8)]
    # direction arrow, moulded in
    s += [path('M416 527 L511.5 542 L416 556.5 Z', '#08121a'),
          path('M416.5 557 L510 542.8', stroke='#6a7d86', sw=1.3, sop=0.75),
          path('M416.5 527 L510 541.5', stroke='#03080b', sw=1.4)]
    # the big side number, both corners
    for ox in (30, 665):
        s.append(zoom(ox - 0.5 if ox < 100 else 620, 440, 4,
                      [path(TWO, '#131e25', stroke='#0d161b', sw=3,
                            extra='' if ox < 100 else 'transform="translate(636 0)"')]))
    for x0 in (56, 805):
        inside = specks(rng, 420, (x0, 465, x0 + 64, 549), lambda px, py: x0 <= px <= x0 + 66, (1, 4))
        clip = 'bd_two_l' if x0 < 100 else 'bd_two_r'
        s.append(group([dashes(inside[::2], '#6f8288', 0.9, 0.18), dashes(inside[1::2], '#03070a', 1.0, 0.3)],
                       clip=clip))
    return s


def screw(cx, cy, r, turn):
    star = []
    for i in range(8):
        # four long lobes with four short ones between them
        rr = r * (0.48 if i % 2 == 0 else 0.4)
        for da, k in ((-19, 0.72), (-9, 1.0), (9, 1.0), (19, 0.72)):
            a = math.radians(turn + i * 45 + da)
            star.append(f'{cx + rr * k * math.cos(a):.1f} {cy + rr * k * math.sin(a):.1f}')
    return [circle(cx, cy, r, '#090f13'),
            path(arc(cx, cy, r + 0.8, 10, 170), stroke='#5b6c73', sw=1, sop=0.5),
            circle(cx, cy, r * 0.83, 'url(#bd_head)'),
            path(arc(cx, cy, r * 0.8, 15, 165), stroke='#6f7f84', sw=1, sop=0.55),
            path('M' + ' L'.join(star) + ' Z', '#0c1215'),
            circle(cx + 0.5, cy + 0.7, r * 0.15, '#1c241f'),
            # pitting on the head
            *(circle(round(cx + dx * r, 1), round(cy + dy * r, 1), 0.7, '#8d9a9e', op=0.35)
              for dx, dy in ((-0.6, -0.2), (-0.3, 0.6), (0.5, 0.38), (0.26, -0.62), (0.64, -0.12), (-0.05, 0.7)))]


def body():
    rng = random.Random(90)
    defs = (lin('bd_base', [(0, '#39444a', 1), (0.3, '#353f44', 1), (0.75, '#374246', 1), (1, '#4b575a', 1)])
            + lin('bd_paper', [(0, '#f9f7f1', 1), (0.7, '#f7f5ee', 1), (1, '#f3f0e9', 1)], 0, 0, 0.3, 1)
            + lin('bd_red', [(0, '#d71a29', 1), (1, '#d01827', 1)])
            + lin('bd_bay', [(0, '#323d42', 1), (1, '#303a3f', 1)])
            + lin('bd_pin', [(0, '#0f1b23', 1), (0.45, '#28333a', 1), (0.78, '#665646', 1), (1, '#1d1710', 1)])
            + lin('bd_cap', [(0, '#17293a', 1), (0.5, '#0a1218', 1), (1, '#2c1d0f', 1)])
            + rad('bd_mlight', [(0, '#76858b', 0.2), (1, '#76858b', 0)])
            + rad('bd_mdark', [(0, '#11181c', 0.3), (1, '#11181c', 0)])
            + rad('bd_head', [(0, '#343d41', 1), (0.8, '#363f43', 1), (1, '#222a2e', 1)], '0.45', '0.4', '0.6')
            + '<clipPath id="bd_logo"><rect x="90.8" y="361" width="41" height="39.6"/></clipPath>'
            + ''.join(f'<clipPath id="bd_two_{side}"><path d="{TWO}" transform="translate({ox} 440) scale(0.25)"/>'
                      '</clipPath>' for side, ox in (('l', 29.5), ('r', 779)))
            + f'<clipPath id="bd_out"><path d="{OUTLINE}"/></clipPath>')
    s = [holed(OUTLINE, 'url(#bd_base)')]
    # cloudy density under the brush marks, on the plain parts of the shell
    for _ in range(60):
        if rng.random() < 0.45:
            px, py = rng.choice((rng.uniform(6, 46), rng.uniform(878, 920))), rng.uniform(40, 560)
        else:
            px = rng.uniform(20, 908)
            py = rng.choice((rng.uniform(6, 38), rng.uniform(170, 176), rng.uniform(424, 580)))
        s.append(f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{rng.uniform(16, 60):.0f}" '
                 f'ry="{rng.uniform(3, 9):.0f}" fill="url(#bd_{rng.choice(("mlight", "mdark"))})"/>')
    s += brushed(rng)
    # rounded rim and top ledge
    s += [path(OUTLINE, stroke='#172025', sw=11),
          path('M23 5.5 H905 A17.5 17.5 0 0 1 922.5 23 V564 A16.5 16.5 0 0 1 906 580.5 H22 '
               'A16.5 16.5 0 0 1 5.5 564 V23 A17.5 17.5 0 0 1 23 5.5 Z',
               stroke='#5a6a70', sw=1.1, sop=0.6),
          path(OUTLINE, stroke='#06090b', sw=2.4),
          line(45, 3, 884, 3, '#04070a', 2.6), line(150, 6.5, 780, 6.5, '#5b6b72', 1, 0.5),
          path('M1.5 400 V545 M926.5 400 V545', stroke='#0a1013', sw=3)]
    s += label()
    s += window_assembly(rng)
    s += strip()
    s += bay(rng)
    for cx, cy, turn in ((25.5, 25.5, 18), (901.5, 27.5, 30), (26, 557, 12), (899.5, 559, 25)):
        s += screw(cx, cy, 20.3, turn)
    s += screw(463.5, 488.8, 19.8, 20)
    return svg(defs, [group(s, clip='bd_out')])


# ---------------------------------------------------------------- over the hubs
def front():
    rng = random.Random(1990)
    defs = (lin('fr_gloss', [(0, '#dfe8f4', 0.04), (0.35, '#dfe8f4', 0), (0.72, '#000000', 0),
                             (1, '#000000', 0.34)])
            + lin('fr_mark', [(0, '#3d4b35', 1), (0.5, '#4c5a3b', 1), (1, '#36432f', 1)])
            + lin('fr_glare', [(0, '#a8bde0', 0.08), (1, '#a8bde0', 0)])
            + rad('fr_haze', [(0, '#d5e0ec', 0.09), (1, '#d5e0ec', 0)])
            + f'<clipPath id="fr_win"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>'
            + f'<clipPath id="fr_out"><path d="{OUTLINE}"/></clipPath>')
    # translucent reel flanges seen at both ends of the window
    flanges = []
    for (cx, cy), a0, a1, rr in ((HUBS[0], -40, 40, 100), (HUBS[1], 140, 220, 95)):
        for sw, op in ((26, 0.08), (19, 0.14), (11, 0.13)):
            flanges.append(path(arc(cx, cy, rr, a0, a1), stroke='#c3ccd4', sw=sw, sop=op))
        for sw, op in ((4.5, 0.08), (2.4, 0.13), (1, 0.18)):
            flanges += [path(arc(cx, cy, rr + 8, a0, a1), stroke='#e2e8ee', sw=sw, sop=op),
                        path(arc(cx, cy, rr + 8, a0 + 20, a1 - 24), stroke='#e2e8ee', sw=sw, sop=op)]
        for sw, op in ((12, 0.05), (6, 0.07)):
            flanges.append(path(arc(cx, cy, rr - 14, a0, a1), stroke='#c3ccd4', sw=sw, sop=op))
    for cx, sign in ((HUBS[0][0], 1), (HUBS[1][0], -1)):
        for y0, y1, op in ((258, 257, 0.14), (296, 302, 0.06)):
            for sw in (5, 2):
                flanges.append(line(cx + sign * 84, y0, cx + sign * 104, y1, '#dfe4e8', sw, op, 'round'))
    # haze and glare, feathered and never the same strength along their length
    sheen = [rect(x, y, w, h, 'url(#fr_gloss)'), rect(x, y, w, 15, 'url(#fr_glare)'),
             '<ellipse cx="384" cy="212" rx="52" ry="20" fill="url(#fr_haze)"/>',
             '<ellipse cx="545" cy="318" rx="46" ry="15" fill="url(#fr_haze)"/>',
             '<ellipse cx="472" cy="204" rx="70" ry="6" fill="url(#fr_haze)"/>',
             path('M366 329 L398 202 H420 L388 329 Z', '#cfdcea', fop=0.022),
             path('M372 329 L404 202 H412 L380 329 Z', '#cfdcea', fop=0.025),
             line(x + 2, y + 2.4, x + w - 2, y + 2.4, '#7f9bc0', 1.2, 0.2),
             '<ellipse cx="430" cy="326" rx="64" ry="1.8" fill="url(#fr_haze)"/>',
             '<ellipse cx="352" cy="250" rx="2" ry="46" fill="url(#fr_haze)"/>']
    for sw, op in ((5, 0.1), (2, 0.16)):
        sheen.append(line(x + 6, y + h - 2.5, x + w - 8, y + h - 2.5, '#8fa1ab', sw, op))
    for _ in range(60):
        sheen.append(circle(round(rng.uniform(x, x + w), 1), round(rng.uniform(y, y + h), 1),
                            round(rng.uniform(0.25, 0.7), 2), '#dfe8ee', op=round(rng.uniform(0.08, 0.35), 2)))
    for px, py, dx, dy, op in ((389, 214, 17, -6, 0.2), (512, 306, 23, 4, 0.14), (447, 221, 3, 14, 0.12),
                               (536, 211, -12, 9, 0.16)):
        sheen.append(path(f'M{px} {py} q{dx / 2} {dy / 2 + 1.5} {dx} {dy}', stroke='#d3dee6', sw=0.5, sop=op))
    s = [group(flanges + sheen, clip='fr_win')]
    # tape-remaining scale printed on the window
    for i, mx in enumerate((374.5, 392.5, 410.3, 428.5, 446.7, 464.8, 483, 501, 519, 537.3, 555.5)):
        y0, y1 = (237, 282.5) if i in (0, 5, 10) else (245.5, 274)
        # a pressed slot: shadow round it, gold catching its rim
        slot = box(mx - 2.7, y0, mx + 2.7, y1, 2.6)
        s += [path(slot, stroke='#0b1114', sw=3.4, sop=0.35),
              path(slot, 'url(#fr_mark)', stroke='#8d9473', sw=1),
              line(mx - 2.4, y0 + 3, mx - 2.4, y1 - 4, '#1c2418', 0.9, 0.6),
              line(mx + 2.1, y0 + rng.uniform(2, 9), mx + 2.1, y1 - 3, '#d2d6ac', 1, 0.6, 'round'),
              path(f'M{mx - 2} {y1 - 1.8} Q{mx} {y1 + 0.8} {mx + 2} {y1 - 1.8}', stroke='#e3e7cb', sw=1.3, sop=0.8)]

    # dust, small scuffs and paper tooth
    wear = grain(rng, (('#8d8576', 900, 47, 0.9, 0.17), ('#ffffff', 350, 47, 0.9, 0.35)), x=(60, 860), bottom=158)
    wear += grain(rng, (('#ff8a8a', 450, 349, 1.0, 0.18), ('#5a0008', 450, 349, 1.0, 0.18)),
                  x=(60, 860), bottom=411)
    for _ in range(130):
        px, py = rng.uniform(10, 918), rng.uniform(8, 578)
        if abs(py - 264) < 66 and 200 < px < 730:
            continue
        wear.append(circle(round(px, 1), round(py, 1), round(rng.uniform(0.3, 0.8), 1), '#e6eef0',
                           op=round(rng.uniform(0.12, 0.45), 2)))
    for px, py, dx, dy, op in ((96, 300, 22, -3, 0.18), (300, 182, 52, 1, 0.22), (742, 190, 34, 3, 0.2),
                               (214, 470, 30, -8, 0.08), (606, 500, 44, 5, 0.12), (700, 24, 38, -2, 0.18),
                               (366, 344, 60, 0, 0.16)):
        wear.append(path(f'M{px} {py} l{dx} {dy}', stroke='#c3d2d8', sw=0.7, sop=op, cap='round'))
    s.append(group(wear, clip='fr_out'))
    return svg(defs, s)


# ---------------------------------------------------------------- output
def main():
    layers = {'shell': shell(), 'pack': pack(), 'hub': hub(), 'hub_light': hub_light(), 'body': body(),
              'front': front()}
    # The name is written on the second ruled line: the app bottom-aligns it in
    # this box, which leaves the baseline about 6.5 units above the lower edge,
    # and a 40 high box keeps the capitals inside the row.
    build('basf_lh', layers, hubs=HUBS, hub_r=HUB_R, pack_min=70, pack_max=270, window=WINDOW,
          drums=((96, 522), (832, 522)), drum_r=30, label=(82, 80.5, 764, 40), on_label=True,
          below=('shell',), under_hubs=('body',), over_hubs=('front',), left_fill=0.375)


if __name__ == '__main__':
    main()
