# /// script
# dependencies = ["fonttools"]
# ///
"""Hand-authored vector layers of the "Tape · TDK Photo" cassette.

All geometry lives in a 928x586 space. Shapes inside `zoom(x, y, k)` use the
pixels of that k-times view with its origin at (x, y). To check against a photo:
    uv run tool/cassette/compare_skin.py --svg .tmp/tdk_photo/preview.svg --ref PHOTO

Stacking order: shell, tape packs (clipped to y < WINDOW_BOTTOM), hubs, hub
light, front. flutter_svg has no filters or blend modes: softness comes from
gradients and stacked translucent strokes.
"""
import math
import os
import random

from svg_util import lin, rad, text_path, text_width

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'cassette', 'tdk_photo')
PREVIEW = os.path.join(ROOT, '.tmp', 'tdk_photo', 'preview.svg')

W, H = 928, 586
HUBS = ((270, 263), (660, 268))
HUB_R = 101
PACK_MIN_R, PACK_MAX_R = 101, 235
WINDOW_BOTTOM = 424

OUTLINE = ('M32 7 L898 4 Q922 5 923 28 L926.5 300 L927 560 Q926 580 905 581.5 L30 581.5 '
           'Q10 580 9 562 L8 541 L1 537 L1 392 L7 387 L8 30 Q10 8 32 7 Z')


# ---------------------------------------------------------------- primitives
def path(d, fill='none', stroke=None, sw=1, op=None, fop=None, sop=None, cap=None, extra=''):
    a = f'<path d="{d}" fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"'
    if op is not None:
        a += f' opacity="{op}"'
    if fop is not None:
        a += f' fill-opacity="{fop}"'
    if sop is not None:
        a += f' stroke-opacity="{sop}"'
    if cap:
        a += f' stroke-linecap="{cap}"'
    return a + f' {extra}/>'


def line(x1, y1, x2, y2, color, sw, op=1.0, cap='butt'):
    return path(f'M{x1} {y1} L{x2} {y2}', stroke=color, sw=sw, sop=op, cap=cap)


def circle(cx, cy, r, fill='none', stroke=None, sw=1, op=None, fop=None, sop=None):
    a = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw}"'
    for name, v in (('opacity', op), ('fill-opacity', fop), ('stroke-opacity', sop)):
        if v is not None:
            a += f' {name}="{v}"'
    return a + '/>'


def rect(x, y, w, h, fill, rx=0, op=None, stroke=None, sw=1, sop=None):
    a = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'
    if op is not None:
        a += f' fill-opacity="{op}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw}"'
        if sop is not None:
            a += f' stroke-opacity="{sop}"'
    return a + '/>'


def sliver(x1, y1, x2, y2, w, color, op):
    """A highlight that swells in the middle and dies out at both ends."""
    n = math.hypot(x2 - x1, y2 - y1) or 1
    nx, ny = (y1 - y2) / n * w, (x2 - x1) / n * w
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    d = (f'M{x1:.1f} {y1:.1f} Q{mx + nx:.1f} {my + ny:.1f} {x2:.1f} {y2:.1f} '
         f'Q{mx - nx:.1f} {my - ny:.1f} {x1:.1f} {y1:.1f} Z')
    return path(d, color, op=round(op, 2))


def crescent(cx, cy, r, a0, a1, w, color, op):
    """An arc highlight, widest in the middle and pointed at both ends."""
    outer, inner = [], []
    for i in range(17):
        a = math.radians(a0 + (a1 - a0) * i / 16)
        half = w / 2 * math.sin(math.pi * i / 16) ** 0.7
        for side, pts in ((half, outer), (-half, inner)):
            pts.append(f'{cx + (r + side) * math.cos(a):.2f} {cy + (r + side) * math.sin(a):.2f}')
    return path('M' + ' L'.join(outer + inner[::-1]) + ' Z', color, op=round(op, 2))


def arc(cx, cy, r, a0, a1):
    """Clockwise arc, degrees, 0 = east."""
    p = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (a0, a1)]
    return (f'M{p[0][0]:.2f} {p[0][1]:.2f} A{r} {r} 0 {int(a1 - a0 > 180)} 1 '
            f'{p[1][0]:.2f} {p[1][1]:.2f}')


def group(body, transform=None, clip=None, op=None):
    a = '<g'
    if transform:
        a += f' transform="{transform}"'
    if clip:
        a += f' clip-path="url(#{clip})"'
    if op is not None:
        a += f' opacity="{op}"'
    return a + '>' + ''.join(body) + '</g>'


def zoom(ox, oy, k, body):
    """Children are authored in the pixels of a crop at (ox, oy) scaled k times."""
    return group(body, f'translate({ox} {oy}) scale({1 / k:.6f})')


def fitted_text(text, font, start, end, cap_height, fill, halo=True, op=None):
    """Outlined text whose baseline runs exactly from start to end."""
    size = cap_height / 0.716
    (x0, y0), (x1, y1) = start, end
    sx = math.hypot(x1 - x0, y1 - y0) / text_width(text, font, size)
    d = text_path(text, font, size)
    t = f'translate({x0} {y0}) rotate({math.degrees(math.atan2(y1 - y0, x1 - x0)):.2f}) scale({sx:.4f} 1)'
    body = []
    if halo:
        body.append(path(d, stroke='#101117', sw=2.6, sop=0.85))
    body.append(path(d, fill=fill, stroke=fill, sw=0.25))
    return group(body, t, op=op)


def svg(defs, body, view=f'0 0 {W} {H}'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}"><defs>{defs}</defs>{"".join(body)}</svg>'


# ---------------------------------------------------------------- shell (back)
def shell():
    defs = (
        f'<clipPath id="sh_body"><path d="{OUTLINE}"/></clipPath>'
        + lin('sh_base', [(0, '#3b3f50', 1), (0.35, '#3c4254', 1), (0.72, '#353546', 1), (1, '#2b2c39', 1)])
        + lin('sh_side', [(0, '#1c1f2c', 0.5), (0.45, '#222533', 0), (0.7, '#6a738e', 0.12), (1, '#8a93ad', 0.3)],
              0, 0, 1, 0)
        + rad('sh_tl', [(0, '#535d7a', 0.75), (1, '#535d7a', 0)])
        + rad('sh_tr', [(0, '#7b84a0', 0.42), (0.6, '#6a728c', 0.2), (1, '#6a728c', 0)])
        + rad('sh_warm', [(0, '#5a4c5c', 0.55), (1, '#5a4c5c', 0)])
        + rad('sh_dark', [(0, '#14111e', 0.75), (0.6, '#171624', 0.4), (1, '#171624', 0)])
        + lin('sh_mid', [(0, '#4a4654', 0), (0.3, '#4a4654', 0.55), (0.75, '#474250', 0.45), (1, '#1a1b24', 0.1)])
        + lin('sh_bay', [(0, '#262a38', 1), (0.25, '#343848', 1), (1, '#2d2e3a', 1)])
        + lin('sh_recess', [(0, '#191b27', 1), (0.5, '#242534', 1), (1, '#1f1f2a', 1)])
        + lin('sh_pin', [(0, '#44454f', 1), (0.55, '#5c5c68', 1), (1, '#85838c', 1)], 0, 0, 1, 0.7)
    )
    s = [
        rect(0, 0, W, H, 'url(#sh_base)'),
        rect(0, 0, W, 424, 'url(#sh_side)'),
        '<ellipse cx="50" cy="120" rx="150" ry="170" fill="url(#sh_tl)"/>',
        '<ellipse cx="545" cy="132" rx="150" ry="85" fill="url(#sh_tr)"/>',
        '<ellipse cx="850" cy="110" rx="260" ry="170" fill="url(#sh_tr)"/>',
        '<ellipse cx="640" cy="20" rx="360" ry="80" fill="url(#sh_tr)"/>',
        '<ellipse cx="600" cy="300" rx="200" ry="120" fill="url(#sh_warm)"/>',
        '<ellipse cx="905" cy="400" rx="110" ry="70" fill="url(#sh_dark)" opacity="0.8"/>',
        '<ellipse cx="790" cy="345" rx="160" ry="90" fill="url(#sh_dark)"/>',
        '<ellipse cx="470" cy="230" rx="90" ry="190" fill="url(#sh_dark)" opacity="0.5"/>',
        rect(0, 353, W, 72, 'url(#sh_mid)'),
    ]
    s += bay()
    return svg(defs, [group(s, clip='sh_body')])


def bay():
    s = [rect(0, 424, W, 162, 'url(#sh_bay)')]
    # translucent side wings, lighter than the middle
    s.append(path('M0 436 H180 L150 586 H0 Z', '#6b7185', fop=0.2))
    s.append(path('M744 440 H928 V586 H782 Z', '#101524', fop=0.28))

    # moulded ribs: faint above, bright along the lower edge
    y = 440.0
    while y < 523:
        s.append(line(12, y, 920, y, '#aab2c8', 1.1, 0.09))
        s.append(line(12, y + 2.2, 920, y + 2.2, '#07080f', 1.6, 0.28))
        y += 6.3
    y = 527.0
    while y < 579:
        s.append(line(12, y, 920, y, '#c3c6d4', 2.1, 0.2))
        s.append(line(12, y + 3.1, 920, y + 3.1, '#0b0c13', 2.0, 0.45))
        y += 6.3

    # hazy clear plastic along the lower edge
    s.append(path('M150 522 H386 V580 H143 Z M543 522 H766 L778 580 H543 Z', '#a9adc0', fop=0.17))
    s.append(path('M12 524 H143 V578 H12 Z', '#a9adc0', fop=0.05))

    # raised trapezoid with a deep upper channel
    trap = 'M173 444.5 L751 448 L778 580 L143 580 Z'
    s.append(path(trap, '#171926', fop=0.34))
    s.append(path('M172 450 L750 453 L764 521 L158 521 Z', 'url(#sh_recess)', fop=0.93))
    for i in range(10):
        yy = 458 + i * 6.3
        s.append(line(178, yy, 746, yy + 1, '#8c94aa', 0.8, 0.07))
    s.append(line(178, 520.5, 762, 521, '#05060b', 3, 0.8))

    # edge strips across the whole body
    s += [line(0, 425, W, 425, '#080a11', 2.4, 0.9), line(0, 427.5, W, 427.5, '#8b93a9', 0.9, 0.25),
          rect(0, 434, W, 10, '#0d0f18', op=0.62), line(0, 434, W, 434, '#03040a', 1.6, 0.8),
          line(176, 445, 750, 448.5, '#a4acc2', 1.3, 0.35), line(176, 450.5, 750, 453.5, '#05060b', 2.6, 0.9)]

    # toothed strips catching the light
    def teeth(x0, y0, x1, y1, w, op):
        n = int(math.hypot(x1 - x0, y1 - y0) / 5.6)
        out = [line(x0, y0, x1, y1, '#07080e', w + 2.5, 0.75)]
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.2) / n
            yy = y0 + (y1 - y0) * (i + 0.2) / n
            out.append(line(round(x, 1), round(yy, 1), round(x + (x1 - x0) * 0.35 / n, 1),
                            round(yy + (y1 - y0) * 0.35 / n, 1), '#d5dae8', w * 0.62, op))
        return out

    s += teeth(171.5, 446, 145, 579, 4.2, 0.7)
    s += teeth(179.5, 460, 166, 520, 3.6, 0.65)
    s += teeth(11, 433, 11, 522, 4.0, 0.6)
    s += teeth(787.5, 462, 788.5, 510, 3.4, 0.4)
    s += teeth(885, 465, 884.5, 515, 3.8, 0.5)
    s += [line(751, 448, 778, 580, '#a7aec4', 1.2, 0.4), line(755, 450, 782, 580, '#05060b', 2.4, 0.75)]

    # translucent guide wheels in the corners
    s += zoom_wheels()

    # right wall vents
    for yy in (445.5, 458.5):
        s.append(rect(892, yy, 20, 7.5, '#090a11', 3.5, stroke='#6a728a', sw=0.8, sop=0.5))
    # moulded stamp
    for i, w in enumerate((5, 3, 6, 4, 5)):
        s.append(rect(174 + i * 5.4, 551, w * 0.7, 4, '#a9aec0', op=0.45))
        s.append(rect(175 + i * 5.2, 559, w * 0.6, 3.4, '#a9aec0', op=0.35))
    s.append(head_section())
    return s


def head_section():
    """Where the tape meets the player head. Traced at crop (140, 420) x3."""
    def stroke(d, color, sw, op):
        return path(d, stroke=color, sw=sw, sop=op, cap='round')

    def streak(d, w):
        return (stroke(d, '#c9cfe2', w * 2.1, 0.18), stroke(d, '#f1f3fb', w, 0.9))

    # raised housings either side of the head window, and the window itself
    s = []
    for x, w in ((420, 340), (1190, 310)):
        s += [rect(x, 272, w, 206, '#12131c', 10, op=0.34),
              stroke(f'M{x + 8} 274 H{x + w - 8}', '#b9bfd2', 4, 0.3),
              stroke(f'M{x + 3} 282 V470', '#05060b', 7, 0.6),
              stroke(f'M{x + w - 3} 282 V470', '#05060b', 7, 0.6),
              stroke(f'M{x + 12} 290 V462', '#aab0c4', 2.5, 0.22)]
    s += [rect(762, 315, 410, 165, '#8f92a4', 4, op=0.1),
          rect(735, 297, 448, 15, '#c3c6d4', 6, op=0.62),
          stroke('M740 318 H1176', '#090a11', 6, 0.8),
          stroke('M760 300 H900 M1080 299 H1150', '#eef0f8', 4, 0.5)]

    # moulded ribs catching light inside the window and out to the corners
    for i in range(8):
        y = 340 + i * 18.6
        for x0, x1, op in ((767, 1168, 0.5), (96, 206, 0.24), (1718, 1862, 0.18), (420, 505, 0.14),
                           (1196, 1300, 0.14)):
            s += [line(x0, y, x1, y, '#d3d6e4', 6.4, op),
                  line(x0, y, x1, y, '#d3d6e4', 10, round(op * 0.25, 2))]

    # pressure-pad holder on its spring, with the felt behind it
    s += [path('M880 262 H1052 L1036 298 L1012 306 L996 404 H928 L910 306 L886 298 Z', '#20212d', fop=0.88,
               stroke='#6c7086', sw=2.5, sop=0.45),
          rect(928, 322, 66, 46, '#34323c', 8, op=0.9),
          stroke('M918 310 L933 398', '#b5bacd', 3, 0.35), stroke('M1004 310 L990 398', '#05060b', 5, 0.7),
          path('M933 414 L940 394 L947 414 Z', '#f0f2fa', op=0.9)]

    # upper channel: hub of the pad spring, its coils and stray glints
    s += [circle(966, 202, 70, '#0a0b13', op=0.72), circle(966, 202, 52, '#272735'),
          circle(966, 202, 50, stroke='#5b5d72', sw=5, op=0.65),
          stroke(arc(966, 202, 47, 195, 300), '#a9aec2', 4, 0.5),
          stroke(arc(966, 202, 47, 20, 110), '#06070c', 6, 0.65),
          stroke('M962 188 V216 M950 190 H976', '#6a6c80', 5, 0.4)]
    for x0, w, rows in ((1028, 62, (170, 194, 218, 242)), (853, 40, (172, 204, 238))):
        for i, y in enumerate(rows):
            s += [rect(x0 - 5, y - 12, w + 10, 24, '#08090f', 7),
                  rect(x0 - 3, y - 9, w * 0.66, 18, '#c9cfe2', 7, op=0.22),
                  path(f'M{x0 + 2} {y - 5} L{x0 + w * 0.56:.0f} {y - 7} L{x0 + w * 0.58:.0f} {y + 5} '
                       f'L{x0} {y + 6} Z', '#f1f3fb', stroke='#c9cfe2', sw=3, op=round(0.96 - 0.08 * i, 2)),
                  path(f'M{x0 + w * 0.7:.0f} {y - 6} h{w * 0.24:.0f} l2 11 h-{w * 0.26:.0f} Z', '#dfe3ef',
                       stroke='#c9cfe2', sw=2, op=0.82)]
        s.append(stroke(f'M{x0 - 3} {rows[0] - 14} V{rows[-1] + 14}', '#6a6e82', 3, 0.35))
    for x, y, w, op in ((800, 224, 16, 0.75), (820, 228, 24, 0.5), (838, 218, 12, 0.7), (884, 246, 20, 0.4)):
        s.append(rect(x, y, w, 8, '#c6ccde', 4, op=op))
    s += [circle(961, 148, 5, '#e4e8f4', op=0.85), circle(1016, 288, 6, '#eef0f8', op=0.9),
          circle(1322, 213, 7, '#eef1fa', op=0.95), circle(1383, 220, 3, '#c9cfe0', op=0.6),
          stroke('M960 6 L957 128', '#aeb6d0', 7, 0.1), stroke('M960 6 L959 70', '#dfe5f8', 2, 0.18)]

    # opening 1: shallow round boss
    s += [circle(285, 390, 66, '#11121b', op=0.3), circle(285, 390, 64, stroke='#b4bacd', sw=3.5, op=0.42),
          stroke(arc(285, 390, 55, 130, 225), '#f4f6fc', 9, 0.85),
          stroke(arc(285, 390, 58, 300, 400), '#05060b', 7, 0.7),
          stroke(arc(285, 390, 66, 60, 120), '#dfe4f2', 3, 0.5),
          rect(252, 352, 8, 22, '#eef1fa', 4, op=0.75)]
    # opening 2: square socket with a glossy U lip
    s += [path('M505 292 Q505 282 520 282 H610 Q628 282 628 300 V365 Q625 412 565 415 Q505 412 505 360 Z',
               '#0c0d15', fop=0.82),
          stroke('M514 300 V358 Q520 402 572 407', '#d6dbea', 8, 0.68),
          stroke('M522 306 V352 Q528 390 560 396', '#05060b', 6, 0.8),
          stroke('M618 300 V372', '#7f859b', 5, 0.55),
          *streak('M654 330 L652 344 L655 352 L654 368 M657 381 L653 396 L655 404', 8),
          *streak('M645 420 L657 417', 7),
          stroke('M390 300 V452', '#c3c8da', 4, 0.35), rect(385, 352, 10, 14, '#eef0f8', 4, op=0.65),
          rect(385, 398, 10, 20, '#eef0f8', 4, op=0.6)]
    # opening 3: oval pin
    s += [path('M1322 300 H1428 V380 Q1420 412 1375 412 Q1325 408 1322 370 Z', '#0d0e16', fop=0.6),
          '<ellipse cx="1383" cy="348" rx="35" ry="50" fill="url(#sh_pin)"/>',
          stroke(arc(1383, 348, 36, 200, 300), '#c3c8d8', 3, 0.5),
          stroke('M1330 303 V362 Q1338 402 1392 404', '#b9bfd0', 6, 0.62),
          stroke('M1342 300 V338', '#e9ecf6', 7, 0.7),
          *streak('M1447 344 L1445 356 L1447 370 M1444 388 L1439 400 L1441 408', 7)]
    # opening 4: large round pin, lit from the right
    s += [circle(1643, 385, 72, '#101119', op=0.35), circle(1643, 385, 72, stroke='#b7bccb', sw=3, op=0.35),
          circle(1642, 383, 59, '#23232e'), circle(1657, 383, 53, 'url(#sh_pin)'),
          stroke(arc(1657, 383, 51, -70, 80), '#b9bac6', 3.5, 0.6),
          stroke(arc(1643, 385, 72, 40, 130), '#e4e8f4', 3.5, 0.45),
          stroke(arc(1643, 385, 72, 220, 290), '#05060b', 6, 0.55)]

    # dark feet with their lighter inserts
    for x, w, ix, iw in ((400, 360, 502, 138), (1170, 332, 1306, 118)):
        s += [path(f'M{x + 12} 454 H{x + w - 6} L{x + w} 481 H{x} Z', '#0a0a11', fop=0.92),
              rect(ix, 461, iw, 21, '#696b7c', 3, op=0.6),
              stroke(f'M{ix + 5} 464 H{ix + iw - 8}', '#c9ccd9', 3, 0.45)]
    s += [stroke('M262 300 V462', '#d3d7e4', 4, 0.2), stroke('M1722 306 V460', '#d3d7e4', 4, 0.2)]
    return zoom(140, 420, 3, s)


def zoom_wheels():
    s = []
    for cx, cy, face, op, edge in ((98.5, 524, '#8b92a8', 0.32, 0.4), (834, 523.5, '#9ca1b4', 0.55, 1.0)):
        s += [circle(cx, cy, 37.5, face, fop=op),
              circle(cx, cy, 37, stroke='#c9cedd', sw=1.2, sop=0.25 * edge),
              path(arc(cx, cy, 38.5, 10, 150), stroke='#06070d', sw=2.4, sop=0.45 * edge),
              rect(cx - 13, cy - 13, 26, 27, '#2a2c3a', 10, op=0.4),
              rect(cx - 6, cy - 7, 12, 14, '#0e0f18', 4, op=0.9 * max(edge, 0.6)),
              rect(cx - 5, cy - 1.5, 10, 3.4, '#8f96ab', 1, op=0.65),
              path(arc(cx, cy, 34, 205, 262), stroke='#f0f3fa', sw=1.5, sop=0.3, cap='round')]
    s.append(circle(834, 487, 3.6, '#dde2ef', op=0.75))
    return s


# ---------------------------------------------------------------- tape pack
def pack():
    defs = (rad('pk_face', [(0, '#242531', 1), (0.985, '#262734', 1), (1, '#3a3d4c', 1)])
            + lin('pk_light', [(0, '#5b6078', 0.14), (0.35, '#5b6078', 0), (0.65, '#000000', 0),
                               (1, '#000000', 0.14)], 0, 0, 0.35, 1))
    return svg(defs, [circle(100, 100, 100, 'url(#pk_face)'), circle(100, 100, 100, 'url(#pk_light)')],
               '0 0 200 200')


# ---------------------------------------------------------------- hubs
def hub():
    """Rotating sprite: flange, slits, spool and drive teeth. r=100 is the flange."""
    c = (100, 100)
    defs = (rad('hb_core', [(0, '#a6a5a4', 1), (0.55, '#9d9d9c', 1), (1, '#7c7c80', 1)])
            + rad('hb_cloud', [(0, '#c6c7c2', 0.5), (1, '#c6c7c2', 0)])
            + rad('hb_flange', [(0, '#757e93', 0.62), (0.8, '#798297', 0.6), (1, '#8a93a9', 0.64)]))
    s = [circle(*c, 100, 'url(#hb_flange)'),
         circle(*c, 99.2, stroke='#b9c1d6', sw=1.2, sop=0.22),
         circle(*c, 76, '#2f3444', fop=0.16)]
    for a in (0, 55, 125, 180, 240, 302):
        s += [path(arc(*c, 86, a - 23, a + 23), stroke='#1d212e', sw=4.4, sop=0.62, cap='round'),
              path(arc(*c, 89, a - 22, a + 22), stroke='#cdd4e6', sw=0.9, sop=0.34, cap='round')]
    # outer glossy ring
    s += [circle(*c, 74, '#656d82', fop=0.72),
          circle(*c, 74.6, stroke='#c6cde0', sw=1.1, sop=0.45),
          circle(*c, 72.4, stroke='#1d212e', sw=1.6, sop=0.4),
          circle(*c, 64, stroke='#222634', sw=3.4, sop=0.38),
          circle(*c, 61.5, stroke='#c3cadc', sw=1, sop=0.32),
          circle(*c, 60, '#737a8d'),
          # black gap, then the white spool
          circle(*c, 54.5, '#171821'),
          circle(*c, 52, '#b1b3b8'),
          circle(*c, 51, stroke='#e3e5ea', sw=0.9, sop=0.6),
          circle(*c, 46.5, '#55565c'),
          circle(*c, 45.4, 'url(#hb_core)'),
          '<ellipse cx="93" cy="108" rx="26" ry="22" fill="url(#hb_cloud)"/>',
          '<ellipse cx="116" cy="95" rx="20" ry="24" fill="url(#hb_cloud)"/>']
    for k in range(6):
        a = -81 + 60 * k
        s.append(group([
            path('M91 53 L109 53 L107.5 68 Q107 71 103 71 L97 71 Q93 71 92.5 68 Z', '#55565e', fop=0.18),
            path('M93 53 L107 53 L106.2 65.5 Q106 67.5 104 67.5 L96 67.5 Q94 67.5 93.8 65.5 Z', '#b6b7b6', fop=0.92),
            line(97, 56, 97.3, 65, '#e4e6e5', 2.2, 0.55, 'round'),
        ], f'rotate({a + 90} 100 100)'))
    return svg(defs, s, '0 0 200 200')


def hub_light():
    """Static gloss over the rotating hub."""
    c = (100, 100)
    defs = (rad('hl_core', [(0, '#ffffff', 0.16), (1, '#ffffff', 0)])
            + lin('hl_shade', [(0, '#0b0d16', 0.24), (0.4, '#0b0d16', 0.02), (0.75, '#ffffff', 0),
                               (1, '#ffffff', 0.1)], 0.15, 0.1, 0.75, 0.95))
    glint = lambda r, a0, a1, sw, op: path(arc(*c, r, a0, a1), stroke='#eef1fa', sw=sw, sop=op, cap='round')
    s = [circle(*c, 46, 'url(#hl_shade)'),
         '<ellipse cx="108" cy="112" rx="30" ry="24" fill="url(#hl_core)"/>',
         path(arc(*c, 42, 170, 320), stroke='#33343c', sw=7, sop=0.14, cap='round'),
         path(arc(*c, 44, 185, 300), stroke='#2c2d35', sw=3.4, sop=0.24, cap='round'),
         glint(63, 158, 207, 2.4, 0.92), glint(58, 150, 196, 1.3, 0.62), glint(67.5, 168, 200, 0.8, 0.45),
         glint(73, -24, 12, 2.2, 0.82), glint(77.5, -12, 20, 1.4, 0.55), glint(69, -36, -6, 1.1, 0.5),
         glint(83, 178, 190, 1.8, 0.7), glint(53, 165, 250, 1.1, 0.75), glint(52, 35, 105, 1.2, 0.65),
         glint(72, 200, 250, 0.9, 0.3)]
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- front
# centre, lit rim arcs (radius, from, to, width, colour, opacity), slot angle, highlights
SCREWS = (
    ((33, 30.5),
     ((19.6, 135, 300, 1.9, '#d9dde9', 0.9), (16.2, 130, 325, 2.1, '#b9bfce', 0.75),
      (21.6, 200, 345, 0.9, '#b9c0d4', 0.6)), 28,
     ('M22.6 32.5 Q23 40.5 29.6 43.4 Q31.4 42 29 39.6 Q26 36.6 25.2 31.6 Z',
      'M44.2 29.4 Q47.4 32.6 44.4 38 Q42.4 40 42.6 37.6 Q44.6 34.4 43.2 30.6 Z'), ()),
    ((899, 31.6),
     ((17.6, 140, 400, 1.7, '#e9ecf6', 0.9), (20.4, 185, 305, 0.9, '#b9c0d4', 0.55),
      (16.4, 20, 85, 1, '#aab1c6', 0.5)), 62,
     ('M899.4 36.6 Q906.6 40.8 908.9 34.6 Q909.8 30.4 906 28 L905 29.8 Q907.6 31.6 906.8 34.4 '
      'Q905 38 900.4 34.6 Z',
      'M884.8 31 Q884 36.4 888.2 39.4 Q889 38 887.2 35.6 Q886 33 886.4 31 Z'),
     ((901.2, 31.2, 1.8, 1), (892.6, 33.6, 1.1, 0.45), (890, 24, 1, 0.55), (896.5, 22.6, 0.9, 0.4))),
    ((30.5, 553.5),
     ((18.4, 60, 205, 2, '#aeb4c6', 0.75), (17, 100, 150, 1.2, '#e4e8f4', 0.5),
      (19.6, 215, 265, 0.9, '#8f96ac', 0.5)), 20,
     ('M19.8 546.8 Q23.2 545.4 23 551.4 Q25 555.4 22.2 560.6 Q18 556 18.6 551 Z',
      'M42.6 555.6 Q45.6 556 45.2 560.4 Q44.4 564.6 42 563.4 Q43.4 559.6 42.6 555.6 Z'),
     ((34.4, 555.4, 1.2, 0.55), (39.4, 556.6, 1.4, 0.45), (24.8, 538.8, 1.1, 0.6))),
    ((899, 552.5),
     ((17.8, -50, 120, 1.8, '#c3c9da', 0.85), (20.2, 55, 130, 0.9, '#e4e8f4', 0.5),
      (16.6, 195, 250, 1, '#8f96ac', 0.4)), 45,
     ('M883.4 547.2 Q886.4 545.6 886.8 551.6 Q886.8 556.4 885 557.4 Q882 553 883.4 547.2 Z',),
     ((901.6, 553.6, 2.3, 1), (905.4, 558.2, 1.5, 0.75), (912.2, 554.4, 1.3, 0.55), (899.2, 557, 1.1, 0.3))),
)


def screw(centre, rims, slot, crescents, dots):
    cx, cy = centre
    s = [circle(cx, cy, 21, '#14151e', stroke='#05060b', sw=2.2),
         circle(cx, cy, 17.6, stroke='url(#fr_bevel)', sw=3),
         circle(cx, cy, 13.8, '#07070c', stroke='#2c2e3c', sw=1.1),
         circle(cx, cy, 10.6, 'url(#fr_head)')]
    # cross recess, its lower walls catching a little light
    for a in (slot, slot + 90):
        dx, dy = 6.4 * math.cos(math.radians(a)), 6.4 * math.sin(math.radians(a))
        d = f'M{cx - dx:.1f} {cy - dy:.1f} L{cx + dx:.1f} {cy + dy:.1f}'
        s += [path(d, stroke='#4a4d5e', sw=3.4, sop=0.45, cap='round', extra='transform="translate(0.6 0.8)"'),
              path(d, stroke='#020204', sw=2.9, cap='round')]
    for r, a0, a1, w, color, op in rims:
        s += [crescent(cx, cy, r, a0 - 8, a1 + 8, w * 2.1, color, op * 0.18),
              crescent(cx, cy, r, a0, a1, w * 1.15, color, op)]
    for d in crescents:
        s += [path(d, stroke='#c9d0e4', sw=2.6, sop=0.1), path(d, stroke='#c9d0e4', sw=1.2, sop=0.3),
              path(d, '#eceef8', op=0.94)]
    for x, y, r, op in dots:
        s += [circle(x, y, round(r * 2.1, 1), '#c9d0e4', op=round(op * 0.13, 2)),
              f'<ellipse cx="{x}" cy="{y}" rx="{r * 1.2:.1f}" ry="{r * 0.75:.1f}" fill="#eceef8" '
              f'opacity="{op * 0.9:.2f}" transform="rotate(-35 {x} {y})"/>']
    return s


def walls():
    s = [path(OUTLINE, stroke='#0c0e16', sw=3.4),
         path('M11 120 L11.5 30 Q13 10 34 10 L200 9 M700 7 L896 6.5 Q919 8 920 28 L921.5 120',
              stroke='#aeb6cc', sw=1.2, sop=0.45),
         path('M924 420 L925 560 Q924 577 904 578 M30 578.5 Q13 577 12 562 L11.5 545',
              stroke='#c3cadc', sw=1.3, sop=0.55),
         path('M13 34 Q14 13 34 12 L896 9.5 Q917 10 918 30 L921 560 Q920 575 902 576 L32 576 Q15 575 14 560 Z',
              stroke='#c7cee2', sw=0.9, sop=0.16)]
    # translucent side walls
    s += [path('M15 58 L46 66 L44 423 L15 423 Z', '#8b93a8', fop=0.3),
          rect(17, 62, 12, 361, '#b0b6c8', 2, op=0.34), line(30, 64, 30, 422, '#0d0f19', 1.4, 0.6),
          line(45, 70, 45, 422, '#c9cfdf', 1, 0.2), line(15.5, 60, 15.5, 423, '#e5e9f4', 1.4, 0.4),
          rect(18, 352, 5, 71, '#c9cedc', 1, op=0.28),
          rect(1.5, 392, 7, 144, '#c3c9da', 2, op=0.75), line(8.5, 392, 8.5, 540, '#04050a', 1.6, 0.8),
          line(918, 36, 922.5, 560, '#05060b', 5, 0.75), line(912, 60, 916, 420, '#aab2c9', 1.1, 0.25),
          rect(916, 196, 7, 13, '#c9cfdf', 1, op=0.55), rect(917, 300, 4, 80, '#b9c0d2', 1, op=0.22)]
    # top edge, ledges and moulded recesses
    s += [path('M30 6 H900 V15 H30 Z', '#11131c', fop=0.9),
          line(60, 18.5, 880, 16.5, '#b3bace', 1.5, 0.45), line(60, 22, 880, 20, '#05060c', 2.2, 0.75),
          line(20, 60.5, 905, 62, '#bac1d6', 1.5, 0.35), line(20, 63.5, 905, 65, '#0a0c15', 2.6, 0.7),
          path('M67 9 L122 10 L140 23 L162 23 L162 38 L133 39 L123 55 L70 55 Z', '#11131e', fop=0.78,
               stroke='#596078', sw=1.2, sop=0.7),
          path('M76 27 H112 L126 39 H100 L92 47 H76 Z', '#090a12', fop=0.8),
          line(78, 27.5, 112, 27.5, '#9aa2ba', 1.2, 0.45),
          path('M74 6 L114 6 L123 12.5 L76 12.5 Z', '#c6c9d2', fop=0.92),
          path('M128 6 L160 5.5 L160 16.5 L141 17 L128 11 Z', '#d9dbe2', fop=0.95),
          path('M762 12 H858 V28 L836 42 H770 L762 30 Z', '#11131e', fop=0.75, stroke='#596078', sw=1, sop=0.6),
          path('M771 5.5 L812 5.5 L812 18 L772 18 Z', '#c9ccd6', fop=0.95),
          path('M814 7 L858 7 L857 23 L815 23 Z', '#dcdee5', fop=0.96),
          rect(817, 8.5, 38, 5.5, '#14151d', 1), rect(860, 10, 15, 7, '#8d92a4', 1.5, op=0.8),
          path('M776 38 Q790 46 812 44 L850 44', stroke='#c3cade', sw=1.2, sop=0.35)]
    # seams across the window
    for y0, y1 in ((179, 181.8), (350.8, 352.3)):
        s += [line(17, y0, 920, y1, '#07080e', 2.6, 0.93),
              line(17, y0 + 2.4, 920, y1 + 2.4, '#aab2c8', 0.9, 0.22),
              line(17, y0 - 2.2, 920, y1 - 2.2, '#0a0c14', 1.2, 0.3)]
    s += [path('M196 346 H250 M316 346 H372 M580 346 H634 M706 346 H872 Q879 347 879 355 V419',
               stroke='#b9c0d5', sw=1.8, sop=0.4, cap='round'),
          line(882.5, 353, 882.5, 422, '#080a12', 2, 0.7),
          line(12, 423, 918, 423.5, '#959db3', 1, 0.22)]
    for x, y, w in ((253, 179.5, 5), (272, 179.8, 7), (639, 180.8, 10), (246, 343.5, 7)):
        s.append(rect(x, y - 1.4, w, 3, '#e6e9f3', 1.4, op=0.75))
    # locating holes and pin
    for cx, cy, r in ((898.5, 161, 7), (33, 158, 7.5)):
        s += [circle(cx, cy, r, '#10111a', stroke='#6b728a', sw=1.2, sop=0.7),
              path(arc(cx, cy, r - 1.5, 30, 130), stroke='#d5daea', sw=1.1, sop=0.5)]
    s += [rect(38, 160, 15, 7, '#151722', 3.5, stroke='#8a91a8', sw=1, sop=0.55),
          line(466, 81, 497, 111, '#0a0b13', 3.4, 0.85, 'round'), circle(465, 79, 6.6, '#0d0e16'),
          path(arc(465, 79, 4.4, 160, 280), stroke='#c9d0e2', sw=1.4, sop=0.75, cap='round'),
          line(470, 83, 478, 91, '#e4e8f4', 1.5, 0.75), line(481, 95, 497, 111, '#c3cadc', 1.2, 0.75),
          line(798, 363, 856, 422, '#12121c', 4.5, 0.62, 'round'), circle(855.5, 423, 2.6, '#e8ebf5', op=0.9)]
    s += [path('M46 68 L128 68 Q74 112 47 196 Z', 'url(#fr_gloss)'),
          path('M68 40 Q120 33 160 38', stroke='#d9dff0', sw=2.4, sop=0.3, cap='round'),
          path('M25 66 L27 190', stroke='#eef1fa', sw=2.2, sop=0.45, cap='round'),
          path('M168 24 L330 22 M520 21 L700 20', stroke='#dfe4f2', sw=1, sop=0.35, cap='round'),
          path('M12 40 Q14 14 38 11', stroke='#eef1fa', sw=1.8, sop=0.6, cap='round')]
    for x, y, r, op in ((81.5, 143.5, 1.6, 0.8), (231.5, 416.5, 2.4, 0.95), (581.5, 24, 1.2, 0.6),
                        (912, 402, 1.6, 0.5)):
        s.append(circle(x, y, r, '#f2f4fb', op=op))
    return s


def reflections():
    """Mirror image of the opposite print seen inside the window, plus soft sheen."""
    s = ['<ellipse cx="662" cy="270" rx="44" ry="44" fill="url(#fr_lit)"/>',
         '<ellipse cx="258" cy="250" rx="40" ry="40" fill="url(#fr_shade)"/>']
    # mirrored rope
    for i in range(17):
        x, y = 580 + i * 6.4, 70 + i * 5.9
        s.append(path(f'M{x:.1f} {y:.1f} l5 2 l3 14 l-4 3 l-3 -5 Z', '#171923', fop=0.34))
    # mirrored tagline: too blurred to read, so only letter-sized smears
    for x, y, letters in ((496, 78, (9, 7, 10, 6, 0, 8, 9, 7, 5, 8, 10, 7)), (500, 101, (6, 9, 8, 0, 10, 7, 8, 9))):
        d, ticks, along = '', '', 0.0
        for w in letters:
            if w:
                d += f'M{along:.1f} 0 l{w * 0.55:.1f} 0 '
                ticks += f'M{along + 1:.1f} -6 l2.5 11 M{along + w * 0.7:.1f} -5 l-1.5 9 '
            along += w + 2.6
        s.append(group([path(ticks, stroke='#10121c', sw=2.6, sop=0.13, cap='round')],
                       f'translate({x} {y}) rotate(36)'))
        for sw, op in ((15, 0.035), (10, 0.05), (5.5, 0.065)):
            s.append(group([path(d, stroke='#10121c', sw=sw, sop=op, cap='round')], f'translate({x} {y}) rotate(36)'))
    for x0, y0, x1, y1, w, op in ((40, 210, 40, 330, 9, 0.04), (905, 190, 909, 340, 7, 0.06),
                                  (480, 72, 900, 74, 12, 0.035), (60, 414, 880, 416, 9, 0.16)):
        s.append(line(x0, y0, x1, y1, '#05060c' if op > 0.1 else '#d3daf0', w, op, 'round'))
    return s


def rope():
    s = []
    for i in range(34):
        x, y = 107.5 + i * 7.45, 293.8 - i * 7.5
        slug = (f'M{x - 2.2:.1f} {y - 8.4:.1f} L{x + 2.6:.1f} {y - 11:.1f} L{x + 3.9:.1f} {y - 5.2:.1f} '
                f'L{x + 2.6:.1f} {y + 7.6:.1f} L{x - 0.8:.1f} {y + 11:.1f} L{x - 3.2:.1f} {y + 6:.1f} Z')
        s += [path(slug, stroke='#121117', sw=2.6),
              path(slug, 'url(#fr_gold)', stroke='#dccd93', sw=0.9),
              line(f'{x - 1.2:.1f}', f'{y - 6.5:.1f}', f'{x - 2:.1f}', f'{y + 6:.1f}', '#f6efcb', 1.3, 0.75, 'round')]
    return s


def logo_cding():
    """Traced at crop (70, 95) x8."""
    fill = 'url(#fr_ink)'
    glyphs = [
        # C
        'M236 950 C170 940 115 985 105 1060 C95 1130 130 1260 210 1290 C270 1305 330 1250 365 1160 '
        'L405 1230 C350 1370 260 1420 170 1390 C70 1340 8 1230 12 1110 C20 1000 120 900 212 862 Z',
        # D
        'M200 828 L300 762 C360 665 450 640 515 690 C590 750 628 870 608 995 C585 1105 520 1165 430 1222 Z '
        'M315 800 C355 755 420 750 470 800 C540 880 558 985 532 1040 C517 1070 500 1085 478 1090 Z',
        # i
        'M468 578 L527 536 L628 700 L573 752 Z',
        'M427 500 a38 40 0 1 0 76 0 a38 40 0 1 0 -76 0 Z',
        # n
        'M528 504 L590 455 C622 412 664 418 690 462 L757 590 L706 630 L645 512 C632 494 615 495 601 509 '
        'L681 660 L627 706 Z',
        # middle dot
        'M868 368 L920 325 L965 385 L912 430 Z',
        # II
        'M840 196 L1008 30 L1037 42 L1027 72 L1205 385 L1242 394 L1224 430 L1078 582 L1050 575 L1060 542 '
        'L882 222 L843 214 Z M943 142 L968 152 L1132 458 L1128 466 L1116 455 L942 160 Z',
    ]
    # two-storey g, traced at crop (150, 118) x20
    g = ('M395 175 L446 255 L405 300 L455 362 C482 455 462 560 400 650 L362 705 C420 650 470 590 550 590 '
         'C660 592 712 682 712 792 C708 962 560 1112 452 1116 C362 1116 298 1050 298 950 L245 862 L248 795 '
         'L300 722 L180 645 C100 622 68 572 76 518 C102 420 200 318 300 230 Z '
         'M238 440 C272 428 332 500 326 592 C300 622 270 602 260 570 C230 522 214 460 238 440 Z '
         'M418 920 C430 868 510 798 578 802 C592 852 532 970 470 982 C430 984 410 955 418 920 Z')

    def halo(shapes, k):
        return zoom(*shapes[0], [path(d, stroke='#0d0e14', sw=2.3 * k, sop=0.9) for d in shapes[1]])

    def face(shapes, k):
        return zoom(*shapes[0], [path(d, fill, stroke='#e2e4e8', sw=0.35 * k, extra='fill-rule="evenodd"')
                                 for d in shapes[1]])

    main_part = ((70, 95, 8), glyphs)
    g_part = ((150, 118, 20), [g])
    return group([halo(main_part, 8), halo(g_part, 20), face(main_part, 8), face(g_part, 20)])


def logo_tdk():
    """Traced at crop (770, 38) x9."""
    fill = 'url(#fr_ink)'
    emblem = ('M50 800 L100 736 L150 724 L310 776 L332 802 L353 880 L340 912 L228 1025 L200 1031 '
              'L100 1000 L76 962 Z')
    letters = [
        'M186 664 L418 462 L456 520 L386 580 L520 730 L466 784 L316 650 L235 720 L192 692 Z',
        'M424 448 L560 312 C625 265 692 280 740 340 C782 395 780 455 745 495 L622 642 C606 652 592 642 580 628 '
        'L424 470 C414 462 416 452 424 448 Z M522 442 L602 368 C645 345 690 385 690 432 C688 462 660 492 606 527 Z',
        'M634 222 L694 173 L886 374 L884 386 L828 424 Z',
        'M774 78 L866 18 L874 28 L851 196 L1040 202 L1044 216 L976 286 L808 282 L750 232 Z',
    ]
    s = [path(d, stroke='#0d0e14', sw=26, sop=0.9) for d in [emblem] + letters]
    s.append(path(emblem, fill))
    s += [path(d, fill, extra='fill-rule="evenodd"') for d in letters]
    for tri in ('M138 758 L172 796 L140 792 Z', 'M84 815 L128 842 L94 840 Z', 'M238 815 L292 800 L268 830 Z',
                'M168 883 L198 840 L218 893 L196 880 Z', 'M258 897 L288 864 L320 887 L290 884 Z',
                'M120 962 L140 918 L150 956 Z', 'M182 962 L220 932 L208 988 Z'):
        s.append(path(tri, '#15161d'))
    return zoom(770, 38, 9, s)


def logo_90():
    """Stroke centre lines traced at crop (750, 212) x9."""
    nine = ('M472 548 C462 448 385 378 305 380 C222 385 165 465 168 568 C172 682 252 772 340 764 '
            'C432 752 482 655 472 548 M455 470 C540 560 590 690 578 820 C562 935 490 992 420 990 '
            'C390 986 376 955 358 953')
    zero = ('M640 62 C725 72 800 148 852 255 C905 368 915 472 893 548 C866 642 808 676 752 664 '
            'C676 648 598 558 552 448 C505 318 496 196 535 128 C562 82 598 60 640 62 Z')
    s = []
    for d, w in ((nine, 66), (zero, 62)):
        s += [path(d, stroke='#17130f', sw=w + 30, cap='round'),
              path(d, stroke='#d9cd97', sw=w, cap='round'),
              path(d, stroke='#ede6b9', sw=w * 0.52, cap='round')]
    return zoom(750, 212, 9, s)


def iec_line():
    """'IEC II/TYPE II' with roman numerals drawn as barred double strokes."""
    (x0, y0), (x1, y1) = (343.5, 136), (438.5, 47)
    length = math.hypot(x1 - x0, y1 - y0)
    angle = math.degrees(math.atan2(y1 - y0, x1 - x0))
    font = 'Arial Narrow Bold.ttf'
    cap = 15.4
    size = cap / 0.716
    numeral_w = 11.0
    parts = ['IEC', None, '/TYPE', None]
    widths = [numeral_w if p is None else text_width(p, font, size) for p in parts]
    sx = length / sum(widths)
    halo, face, x = [], [], 0.0
    for p, w in zip(parts, widths):
        if p is None:
            d = (f'M0.6 {-cap} H{numeral_w - 0.6} V{-cap + 2} H{numeral_w - 2} V-2 H{numeral_w - 0.6} V0 H0.6 V-2 '
                 f'H2 V{-cap + 2} H0.6 Z M5 {-cap + 2} V-2 H6 V{-cap + 2} Z')
        else:
            d = text_path(p, font, size)
        t = f'transform="translate({x:.2f} 0)" fill-rule="evenodd"'
        halo.append(path(d, stroke='#101117', sw=2.6, sop=0.85, extra=t))
        face.append(path(d, '#eceef0', stroke='#eceef0', sw=0.25, extra=t))
        x += w
    return group(halo + face, f'translate({x0} {y0}) rotate({angle:.2f}) scale({sx:.4f} 1)')


def prints():
    white = '#eceef0'
    s = rope()
    s.append(logo_cding())
    s.append(fitted_text('HIGH POSITION', 'Arial Narrow Bold.ttf', (302.5, 144), (409, 44), 15.4, white))
    s.append(iec_line())
    s.append(fitted_text('HIGH PRECISION', 'Arial Bold.ttf', (702, 129.5), (788.5, 39), 10.4, white))
    s.append(fitted_text('CASSETTE MECHANISM', 'Arial Bold.ttf', (695.5, 169), (818, 43.5), 10.4, white))
    s.append(logo_tdk())
    s.append(logo_90())
    # gold bars, side A mark
    for d in ('M577 95 L629 40 L637 37.5 L635 48.5 L586 102.5 L577.5 103.5 Z',
              'M618 95 L671 38 L677.5 39 L676 49.5 L626 102.5 L618.5 102.5 Z',
              'M659 97 L711.5 40 L718 39 L718 49 L667.5 102 L660 103.5 Z',
              'M73 412 L122.5 357.5 L129 357 L128 363.5 L78 418.5 L73.5 419 Z'):
        s += [path(d, stroke='#17141a', sw=2.4), path(d, 'url(#fr_gold)', stroke='#eee4ba', sw=0.7)]
    a = ('M120.5 408 L130.5 377 L140.5 377 L148.5 407 L141 407.5 L138.5 400 L131 400 L129 408 Z '
         'M132.5 394 L137.3 394 L135 385 Z')
    s += [path(a, stroke='#101117', sw=2.6), path(a, white, extra='fill-rule="evenodd"')]
    for cy in (385, 399.3):
        s.append(circle(156, cy, 4.4, white, stroke='#101117', sw=1.2))
    return s


def surface():
    """Wear and sensor grain, over everything. Seeded, so output is reproducible."""
    rng = random.Random(90)
    s = []
    # cloudy density of the smoked plastic
    for x, y, rx, ry, kind, op in (
            (120, 130, 90, 60, 'light', 0.07), (330, 45, 190, 26, 'light', 0.08), (505, 245, 40, 120, 'dim', 0.16),
            (610, 120, 120, 55, 'light', 0.08), (720, 330, 90, 45, 'light', 0.07), (860, 250, 45, 130, 'light', 0.09),
            (420, 392, 190, 30, 'dim', 0.2), (820, 190, 70, 40, 'light', 0.08), (66, 300, 26, 110, 'light', 0.12),
            (250, 470, 110, 34, 'light', 0.05), (690, 478, 100, 34, 'dim', 0.18), (60, 470, 60, 70, 'light', 0.1),
            (880, 470, 40, 60, 'dim', 0.25), (560, 405, 120, 18, 'light', 0.06)):
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#fr_{kind})" opacity="{op}"/>')

    # broken gloss along the moulded ledges: never a single even line
    for y, x0, x1, strength in ((12, 190, 740, 0.4), (22, 70, 860, 0.35), (59.5, 40, 900, 0.4),
                                (177.5, 40, 900, 0.22), (349, 40, 900, 0.26), (421.5, 30, 905, 0.25),
                                (428, 20, 910, 0.3), (451.5, 180, 745, 0.35), (510, 185, 750, 0.16)):
        x = x0
        while x < x1:
            length = rng.uniform(8, 70)
            if rng.random() < 0.55:
                s.append(sliver(x, y + rng.uniform(-0.4, 0.4), min(x + length, x1), y + rng.uniform(-0.4, 0.9),
                                rng.uniform(0.7, 1.5), '#dfe5f8', strength * rng.uniform(0.35, 1)))
            x += length + rng.uniform(3, 30)
    # glints down both side walls
    for xa, xb in ((15, 19), (41, 47), (905, 922)):
        for _ in range(22):
            x, y = rng.uniform(xa, xb), rng.uniform(70, 530)
            s.append(sliver(x, y, x + rng.uniform(-0.6, 0.6), y + rng.uniform(4, 24),
                            rng.uniform(0.8, 1.8), '#e7ecfb', rng.uniform(0.08, 0.38)))

    # hairline scratches (x, y, dx, dy, bow, opacity)
    for x, y, dx, dy, bow, op in (
            (118, 96, 44, -13, 3, 0.2), (196, 372, 70, 6, -4, 0.12), (342, 128, 18, 31, 2, 0.1),
            (452, 286, 9, 58, -3, 0.13), (531, 388, 96, -9, 5, 0.11), (566, 214, 26, 19, 1, 0.16),
            (742, 356, 31, 42, -2, 0.14), (803, 96, 12, -27, 2, 0.1), (846, 388, 48, -7, 3, 0.18),
            (612, 468, 37, 5, -2, 0.16), (214, 496, 52, -4, 3, 0.14), (96, 556, 60, 7, -2, 0.18),
            (700, 566, 44, -10, 3, 0.15), (402, 40, 66, 4, -3, 0.1), (873, 292, 7, 37, 2, 0.14),
            (52, 216, 11, 45, -2, 0.16), (660, 27, 40, -3, 1, 0.22), (300, 568, 23, 6, 0, 0.2)):
        s.append(path(f'M{x} {y} q{dx / 2} {dy / 2 + bow} {dx} {dy}', stroke='#dbe2f6', sw=0.55, sop=op,
                      cap='round'))
    # scuffed patches: bundles of very short parallel strokes
    for cx, cy, spread, angle in ((78, 520, 22, -20), (866, 118, 14, 55), (742, 400, 26, 8), (184, 66, 20, -35)):
        d = ''
        for _ in range(26):
            x, y, n = rng.gauss(cx, spread), rng.gauss(cy, spread * 0.45), rng.uniform(2, 9)
            d += (f'M{x:.1f} {y:.1f}l{n * math.cos(math.radians(angle)):.1f} '
                  f'{n * math.sin(math.radians(angle)):.1f}')
        s.append(path(d, stroke='#d5ddf2', sw=0.45, sop=0.11, cap='round'))

    # dust, and a few chips on the outer edge
    for _ in range(150):
        x, y = rng.uniform(14, 914), rng.uniform(12, 576)
        s.append(circle(round(x, 1), round(y, 1), round(rng.uniform(0.3, 0.8), 1),
                        '#eef1fb' if rng.random() < 0.7 else '#04050a', op=round(rng.uniform(0.1, 0.5), 2)))
    for x, y, r in ((150, 318, 1.5), (389, 247, 1.1), (742, 92, 1.4), (655, 415, 1.7), (862, 330, 1.2),
                    (118, 462, 1.3)):
        s += [circle(x, y, r * 2, '#c9d0e4', op=0.1), circle(x, y, r, '#eef1fb', op=0.6)]
    for _ in range(70):
        x = rng.uniform(14, 912)
        y = rng.choice((rng.uniform(7, 10), rng.uniform(576, 580)))
        s.append(rect(round(x, 1), round(y, 1), round(rng.uniform(0.8, 3.6), 1), 0.9, '#e6eaf8',
                      op=round(rng.uniform(0.12, 0.55), 2)))

    # grain: one path per tone keeps thousands of specks to a handful of draws
    for color, count, y0, size, op in (('#dfe4f4', 4600, 8, 0.9, 0.08), ('#03040a', 4600, 8, 1.0, 0.13),
                                       ('#eef1fc', 500, 8, 0.8, 0.16), ('#dfe4f4', 1100, 430, 1.1, 0.1),
                                       ('#03040a', 1100, 430, 1.2, 0.18)):
        d = ''.join(f'M{rng.uniform(10, 921):.1f} {rng.uniform(y0, 579):.1f}h{size}' for _ in range(count))
        s.append(path(d, stroke=color, sw=size, sop=op))
    return s


def front():
    return svg(lin('fr_bevel', [(0, '#565b6e', 1), (0.45, '#23252f', 1), (1, '#3c4050', 1)], 0, 0, 1, 1)
               + rad('fr_head', [(0, '#22232d', 1), (1, '#0b0b11', 1)], '0.4', '0.35', '0.7')
               + lin('fr_ink', [(0, '#f6f7f8', 1), (0.55, '#e6e8ea', 1), (1, '#cfd2da', 1)], 0, 0, 0.4, 1)
               + lin('fr_gold', [(0, '#f1e6b4', 1), (0.5, '#ddce95', 1), (1, '#c2ae70', 1)], 0, 0, 0.5, 1)
               + rad('fr_light', [(0, '#c9d2ee', 1), (1, '#c9d2ee', 0)])
               + rad('fr_dim', [(0, '#05060c', 1), (1, '#05060c', 0)])
               + f'<clipPath id="fr_body"><path d="{OUTLINE}"/></clipPath>'
               + lin('fr_gloss', [(0, '#aab4d0', 0.3), (1, '#aab4d0', 0)], 0, 0, 0.6, 1)
               + rad('fr_lit', [(0, '#ffffff', 0.2), (1, '#ffffff', 0)])
               + rad('fr_shade', [(0, '#1a1a26', 0.18), (1, '#1a1a26', 0)]), walls() + reflections()
               + sum((screw(*spec) for spec in SCREWS), [])
               + prints() + [group(surface(), clip='fr_body')])


# ---------------------------------------------------------------- output
def inner(doc):
    return doc[doc.index('>') + 1:doc.rindex('</svg>')]


def preview(layers, left_fill=1.0):
    """The stack the app will compose, at one tape position, as a single SVG."""
    body = [inner(layers['shell'])]
    packs = []
    for (cx, cy), fill in zip(HUBS, (left_fill, 1 - left_fill)):
        r = PACK_MIN_R + (PACK_MAX_R - PACK_MIN_R) * fill
        # ids repeat across the two copies on purpose: same gradient definitions
        packs.append(group([inner(layers['pack'])], f'translate({cx - r} {cy - r}) scale({r / 100:.5f})'))
    body.append(group(packs, clip='pv_window'))
    for name in ('hub', 'hub_light'):
        for cx, cy in HUBS:
            body.append(group([inner(layers[name])],
                              f'translate({cx - HUB_R} {cy - HUB_R}) scale({HUB_R / 100})'))
    body.append(inner(layers['front']))
    return svg(f'<clipPath id="pv_window"><rect x="12" y="10" width="908" height="{WINDOW_BOTTOM - 10}"/></clipPath>',
               body)


def main():
    layers = {'shell': shell(), 'pack': pack(), 'hub': hub(), 'hub_light': hub_light(), 'front': front()}
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    for name, doc in layers.items():
        with open(os.path.join(OUT, f'{name}.svg'), 'w') as f:
            f.write(doc + '\n')
    with open(PREVIEW, 'w') as f:
        f.write(preview(layers))
    print({name: len(doc) for name, doc in layers.items()})


if __name__ == '__main__':
    main()
