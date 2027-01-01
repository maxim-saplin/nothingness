# /// script
# dependencies = ["fonttools"]
# ///
"""Vector reproduction of a Sony CHF60: smoked grid-moulded shell, paper label.

All geometry is measured on the photo rectified to 928x586. Shapes inside
`zoom(x, y, k)` use the pixels of that k-times view with its origin at (x, y).

The shell is see-through, so the packs lie over `shell` and the front layer puts
a smoked tint, the moulded grid and the opaque label over them.
"""
import math
import random

from fontTools.pens.boundsPen import BoundsPen

from art import H, W, arc, build, circle, crescent, group, line, path, rect, sliver, svg, zoom
from svg_util import _font, lin, rad, text_path

HUBS = ((273.5, 257), (651.2, 260.3))  # where the teeth turn
HOLES = ((271, 265.5), (658.5, 265))  # label openings, offset from the hubs by parallax
HUB_R = 100
PACK_MAX_R = 232
DRUMS = ((98.4, 525.8), (829.4, 526.2))
DRUM_R = 37

OUTLINE = ('M28 1 H899 Q922 1 922.6 24 L922.8 370 L928 376 V538 L922.8 548 L922.5 562 Q921 585 898 585.6 '
           'L28 586 Q6 585 5.5 562 L5.3 546 L0 538 V385 L5.5 378 L5.8 24 Q6 1 28 1 Z')
LABEL = (59.5, 51.3, 811.5, 357.5)  # x, y, w, h
PANEL = 'M149 191 H783 Q792.5 191 792.5 201 V329 Q792.5 338.5 783 338.5 H149 Q139 338.5 139 329 V201 Q139 191 149 191 Z'
WINDOW = (346.5, 209, 234.5, 114)


def rounded(x, y, w, h, r):
    return (f'M{x + r} {y} H{x + w - r} Q{x + w} {y} {x + w} {y + r} V{y + h - r} Q{x + w} {y + h} {x + w - r} {y + h} '
            f'H{x + r} Q{x} {y + h} {x} {y + h - r} V{y + r} Q{x} {y} {x + r} {y} Z')


def disc(cx, cy, r):
    return f'M{cx - r} {cy} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0 Z'


def stroke(d, color, sw, op=1.0, cap='round'):
    return path(d, stroke=color, sw=sw, sop=op, cap=cap)


def marks(items, color, sw, op, cap=None):
    """Many short strokes as one compact path: items are (x, y, dx, dy), kept to half a unit."""
    px = py = 0
    d = []
    for x, y, dx, dy in sorted(items, key=lambda m: (int(m[1] // 6), m[0])):
        x, y, dx, dy = round(x * 2), round(y * 2), round(dx * 2), round(dy * 2)
        d.append(f'm{x - px} {y - py}' + (f'h{dx}' if not dy else f'l{dx} {dy}'))
        px, py = x + dx, y + dy
    return path(''.join(d).replace(' -', '-'), stroke=color, sw=sw * 2, sop=op, cap=cap,
                extra='transform="scale(.5)"')


def clumps(x, y):
    """0..1, the slowly varying density of wear and haze."""
    return 0.5 + 0.25 * math.sin(x / 37 + 2 * math.sin(y / 53)) + 0.25 * math.sin(y / 23 + x / 91 + 1.7)


def scatter(rng, n, zone):
    """n points accepted by zone(x, y), bunched where clumps() is high."""
    pts = []
    while len(pts) < n:
        x, y = rng.uniform(6, 922), rng.uniform(4, 582)
        if zone(x, y) and rng.random() < 0.2 + 0.8 * clumps(x, y):
            pts.append((x, y))
    return pts


def grit(rng, n, zone, light, dark, sw=1.0, relief=True):
    """Surface texture: strokes of mixed length; with relief each light one casts a shadow below-right."""
    strokes = []
    for x, y in scatter(rng, n, zone):
        length = rng.choice((0.5, 0.5, 1, 1, 1.5, 2.5))
        tilt = rng.choice((0, 0, 0, 0.5, -0.5, 1)) if length > 0.5 else 0
        strokes.append((x, y, length, tilt))
    half = n // 2
    return [marks(strokes[:half], light[0], sw, light[1]),
            marks(strokes[half:], light[0], sw * 0.7, round(light[1] * 0.6, 2)),
            marks([(x + 0.8, y + 0.9, dx, dy) for x, y, dx, dy in strokes[:half]] if relief
                  else [(x, y, dx, dy) for x, y, dx, dy in
                        ((a, b, 0.5 + rng.random(), 0) for a, b in scatter(rng, half, zone))], dark[0], sw, dark[1])]


def on_plastic(x, y):
    return not (57 < x < 874 and 49 < y < 411)


def on_cream(x, y):
    return 62 < x < 869 and (54 < y < 178 or 352 < y < 406)


def on_orange(x, y):
    return (61 < x < 137 or 795 < x < 869) and 182 < y < 348


def on_panel(x, y):
    inside = 141 < x < 790 and 193 < y < 336
    window = WINDOW[0] - 4 < x < WINDOW[0] + WINDOW[2] + 4 and WINDOW[1] - 5 < y < WINDOW[1] + WINDOW[3] + 5
    return inside and not window and all(math.dist((x, y), c) > 66 for c in HOLES)


def lettering(text, font, x0, x1, baseline, cap, fill, weight=0.0):
    """Outlined text whose ink spans exactly x0..x1, with capitals `cap` tall."""
    cmap, glyphs, hmtx, upem = _font(font)
    size = cap / 0.716
    left, right, pen_x = None, None, 0.0
    for ch in text:
        name = cmap[ord(ch)]
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        if pen.bounds:
            lo, hi = pen_x + pen.bounds[0], pen_x + pen.bounds[2]
            left = lo if left is None else min(left, lo)
            right = hi if right is None else max(right, hi)
        pen_x += hmtx[name][0]
    k = size / upem
    sx = (x1 - x0) / ((right - left) * k)
    extra = f'transform="translate({x0 - left * k * sx:.2f} {baseline}) scale({sx:.4f} 1)"'
    return path(text_path(text, font, size), fill, stroke=fill if weight else None, sw=weight, extra=extra)


# ---------------------------------------------------------------- shell (behind tape and packs)
def shell():
    defs = (
        f'<clipPath id="sh_body"><path d="{OUTLINE}"/></clipPath>'
        + lin('sh_base', [(0, '#5c4336', 1), (0.4, '#553f33', 1), (0.74, '#5a4235', 1), (1, '#66503f', 1)])
        + lin('sh_side', [(0, '#6d5444', 0.25), (0.25, '#6d5444', 0), (0.8, '#1c100a', 0.05), (1, '#1c100a', 0.25)],
              0, 0, 1, 0)
        + lin('sh_low', [(0, '#8b715e', 1), (0.55, '#a38d7c', 1), (0.9, '#c4b3a3', 1), (1, '#d3c5b6', 1)])
        + lin('sh_win', [(0, '#3d2d22', 1), (0.5, '#5a4636', 1), (1, '#3a2b20', 1)])
        + rad('sh_glow', [(0, '#a58a72', 0.55), (1, '#a58a72', 0)])
        + rad('sh_hole', [(0, '#d6cabf', 1), (0.65, '#c6b7a9', 1), (1, '#93806f', 1)], '0.55', '0.42', '0.6')
        + lin('sh_socket', [(0, '#6e5444', 1), (0.55, '#8f7664', 1), (1, '#b4a08e', 1)])
    )
    s = [rect(0, 0, W, H, 'url(#sh_base)'), rect(0, 0, W, H, 'url(#sh_side)'),
         '<ellipse cx="60" cy="505" rx="90" ry="110" fill="url(#sh_glow)"/>',
         '<ellipse cx="868" cy="505" rx="90" ry="110" fill="url(#sh_glow)"/>',
         '<ellipse cx="460" cy="24" rx="420" ry="40" fill="url(#sh_glow)" opacity="0.6"/>',
         rect(*WINDOW, 'url(#sh_win)')]
    s += bay()
    return svg(defs, [group(s, clip='sh_body')])


def bay():
    """Head openings, guide rollers and what shows through the lower half."""
    s = [path('M170 452 H756 L778 586 H146 Z', '#5c4233')]
    # clear strip along the bottom edge
    s.append(path('M158 524 H766 L776 586 H147 Z', 'url(#sh_low)'))
    s.append(rect(150, 520, 624, 9, '#2a1a10', op=0.55))
    s.append(path('M385 511 H520 L548 522 H385 Z', '#2b1b12', fop=0.75))
    s.append(path('M180 520 H300 L318 514 H385 V522 H318 Z', '#25170f', fop=0.6))
    # housings round the outer openings
    s += [path('M214 527 H272 V540 Q268 549 263 549 Q258 534 243 534 Q228 534 222 552 L215 545 Z', '#22150d', fop=0.94),
          path('M654 520 H712 V546 L706 550 H702 Q697 533 683 533 Q668 533 664 552 L655 546 Z', '#1f120b', fop=0.94)]
    # rounded square sockets
    for x in (310, 569):
        s += [path(rounded(x - 4, 513, 54, 55, 18), '#2a1a11', fop=0.65),
              path(rounded(x, 519, 47, 47, 17), 'url(#sh_socket)'),
              path(rounded(x, 519, 47, 47, 17), stroke='#d8c6b4', sw=1.3, sop=0.4),
              path(rounded(x + 5, 523, 37, 36, 13), '#5f4738', stroke='#5f4738', sw=2.4, op=0.85),
              circle(x + 26, 540, 15.5, 'url(#sh_hole)', op=0.6), circle(x + 29.5, 536, 11, '#a8927f', op=0.8),
              stroke(arc(x + 24, 541, 17, 130, 235), '#1f110a', 4.5, 0.3),
              stroke(f'M{x + 9} 555 Q{x + 24} 561 {x + 39} 554', '#e8dbce', 4.5, 0.18),
              stroke(f'M{x + 12} 556 Q{x + 24} 560 {x + 36} 555.5', '#f2e8dd', 1.4, 0.6)]
    # round openings, looking right through
    for cx in (243, 683.6):
        s += [circle(cx, 555.5, 22.5, stroke='#2a180d', sw=3.5, sop=0.22),
              circle(cx, 555.5, 21, 'url(#sh_hole)'), circle(cx, 555.5, 20.6, stroke='#f0e6da', sw=1.3, sop=0.45),
              path(f'M{cx - 17} 546 Q{cx - 4} 533 {cx + 14} 541 Q{cx + 22} 552 {cx + 17} 562 Q{cx - 8} 566 {cx - 17} 546 Z',
                   '#b3a293', fop=0.7),
              stroke(arc(cx + 5, 548, 18, 60, 210), '#ede1d5', 3.5, 0.18),
              stroke(arc(cx + 5, 548, 18, 70, 200), '#f4ece2', 1, 0.65),
              stroke(arc(cx, 555.5, 18.5, 195, 285), '#3a2416', 3, 0.35),
              path(f'M{cx - 14} 568.5 H{cx + 14} Q{cx} 579 {cx - 14} 568.5 Z', '#6f5849', fop=0.85),
              stroke(f'M{cx - 13} 567.5 H{cx + 13}', '#f2e8dd', 1, 0.6),
              stroke(arc(cx, 555.5, 19, 25, 155), '#efe4d8', 1.6, 0.6)]
    # posts and their feet
    for x, y0, y1, w, op in ((289, 522, 577, 11, 0.75), (380, 523, 579, 17, 0.72), (528, 522, 579, 24, 0.5),
                             (629, 524, 570, 11, 0.8)):
        s += [rect(x - 2.5, y0, w + 5, y1 - y0, '#2a1a10', 4, op=0.18), rect(x, y0, w, y1 - y0, '#2a1a10', 2, op=op),
              line(x + w + 0.5, y0 + 3, x + w + 0.5, y1 - 3, '#d6c2ae', 0.8, 0.22)]
    for x, w in ((277, 39), (354, 43), (528, 52), (610, 39)):
        s.append(rect(x, 576.5, w, 10, '#24150c', op=0.9))
    s.append(path('M398 586 L400 576 H528 L529 586 Z', '#e6dace', fop=0.7))
    # pressure-pad spring and its felt
    s += [rect(381, 522.5, 184, 8, '#8f7350', 1.5), rect(383, 524, 180, 3.4, '#b29366', 1),
          line(381, 531.5, 565, 531.5, '#2c1c10', 1.4, 0.5)]
    rng = random.Random(7)
    s.append(path(''.join(f'M{rng.uniform(383, 562):.1f} {rng.uniform(523, 530):.1f}h1.6' for _ in range(80)),
                  stroke='#5d452c', sw=1.2, sop=0.45))
    # centre boss
    s += [path('M453 470 H475 V477 H483 V503 H474 V510 H453 V503 H445 V478 H453 Z', '#21150e', fop=0.86),
          circle(464, 490, 13, '#160d08'), circle(464, 490, 7, '#3b2a1e'), circle(464, 490, 3, '#0d0704'),
          rect(461.5, 458, 5, 60, '#1c100a', op=0.35)]
    return s + rollers()


def rollers():
    s = []
    for cx, cy in DRUMS:
        s += [circle(cx, cy, 39.5, '#3f2b1d', op=0.5),
              circle(cx, cy, 37.2, '#ab8e6c'),
              circle(cx, cy, 36.4, stroke='#cdb393', sw=1.5, sop=0.6),
              circle(cx, cy, 30, stroke='#b59873', sw=8, sop=0.7),
              # squarish groove
              path(rounded(cx - 22.5, cy - 23, 45, 46, 21.5), '#876749'),
              path(rounded(cx - 16.5, cy - 16.5, 33, 33, 14.5), '#b1926e'),
              path(rounded(cx - 16.5, cy - 16.5, 33, 33, 14.5), stroke='#cfb391', sw=1, sop=0.55),
              path(f'M{cx} {cy - 7} q2 0 2.6 2 q3 -1 3.6 1.6 q.4 1.8 -.6 3 q2 1.6 .8 3.6 q-1 1.6 -2.8 1.4 q0 3 -2.4 3.2 '
                   f'l-1.2 1 l-1.4 -1 q-2.6 0 -2.4 -3 q-2.4 .2 -3 -1.8 q-.6 -1.8 1 -3.2 q-1.4 -2.4 .4 -3.8 q1.6 -1.2 2.8 -.4 '
                   f'q.4 -2.6 2.6 -2.6 Z', '#24150c'),
              stroke(arc(cx, cy, 38, 205, 335), '#2e1d11', 1.4, 0.65)]
    return s


# ---------------------------------------------------------------- tape pack
def pack():
    defs = (rad('pk_face', [(0, '#2a1c13', 1), (0.6, '#1e140e', 1), (0.955, '#21160f', 1), (0.985, '#37251a', 0.97),
                            (1, '#33231a', 0.6)])
            + lin('pk_light', [(0, '#c09a7c', 0.08), (0.45, '#c09a7c', 0), (1, '#000000', 0.2)], 0, 0, 0.4, 1))
    s = [circle(100, 100, 100, 'url(#pk_face)'), circle(100, 100, 99, 'url(#pk_light)')]

    def wedge(a, half, color, op):
        p, q = [(100 + 98.5 * math.cos(math.radians(t)), 100 + 98.5 * math.sin(math.radians(t)))
                for t in (a - half, a + half)]
        return path(f'M100 100 L{p[0]:.1f} {p[1]:.1f} A98.5 98.5 0 0 1 {q[0]:.1f} {q[1]:.1f} Z', color, fop=op)

    # nested wedges feather each sheen
    for a, strength in ((32, 1.0), (76, 0.5), (158, 0.7), (214, 0.9), (325, 0.45)):
        s += [wedge(a, half, '#b9906f', round(0.017 * strength, 3)) for half in (3, 7, 12, 19)]
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- hubs
def hub():
    """White spool, open in the middle, with six drive teeth. r=100 is the spool."""
    defs = rad('hb_spool', [(0, '#e3d9b7', 1), (0.48, '#e8dfbf', 1), (0.6, '#d9ccaa', 1), (0.76, '#a8916f', 1),
                            (0.9, '#8f7a5e', 1), (0.97, '#b7957a', 1), (1, '#8c6f57', 1)])
    ring = disc(100, 100, 100) + ' ' + disc(100, 100, 45.5)
    s = [path(ring, 'url(#hb_spool)', extra='fill-rule="evenodd"'),
         circle(100, 100, 46, stroke='#f1ead0', sw=1, sop=0.6),
         circle(100, 100, 69, stroke='#6f5c42', sw=1.2, sop=0.4),
         circle(100, 100, 99, stroke='#5e4836', sw=2, sop=0.5)]
    for k in range(6):
        tooth = 'M93.4 53 L94 62.6 Q94.2 65.6 97.2 65.6 H102.8 Q105.8 65.6 106 62.6 L106.6 53 Z'
        s.append(group([path(tooth, '#d9cda6'),
                        stroke('M96 63.8 H104', '#f3ecd2', 1.6, 0.8),
                        stroke('M93.8 56 L94.4 63', '#a8956f', 1.1, 0.7),
                        stroke('M106.2 56 L105.6 63', '#b6a37c', 1.1, 0.5)],
                       f'rotate({-3 + 60 * k} 100 100)'))
    return svg(defs, s, '0 0 200 200')


def hub_light():
    """Static light over the spool: brighter below, shaded above."""
    defs = lin('hl_shade', [(0, '#2c1c10', 0.26), (0.35, '#2c1c10', 0.06), (0.65, '#ffffff', 0),
                            (1, '#fff8de', 0.22)])
    s = [circle(100, 100, 56, 'url(#hl_shade)'),
         stroke(arc(100, 100, 49, 55, 130), '#fffbe8', 3.5, 0.2)]
    return svg(defs, s, '0 0 200 200')


# ---------------------------------------------------------------- bore (behind the hubs)
def bore():
    """The grey-brown seen straight through each spool."""
    defs = rad('bo_air', [(0, '#c4b29b', 1), (0.6, '#b5a28c', 1), (1, '#94806c', 1)], '0.55', '0.45', '0.55')
    s = []
    for cx, cy in HUBS:
        s.append(circle(cx, cy, 47, 'url(#bo_air)'))
    return svg(defs, s)


# ---------------------------------------------------------------- front: smoked shell
def tint():
    """Smoke over the packs, everywhere the label and window leave them visible."""
    d = OUTLINE + ' ' + rounded(*LABEL, 12)
    s = [path(d, 'url(#fr_smoke)', extra='fill-rule="evenodd"'),
         '<ellipse cx="230" cy="424" rx="150" ry="24" fill="url(#fr_dim)" opacity="0.35"/>',
         '<ellipse cx="300" cy="52" rx="62" ry="6" fill="url(#fr_dim)"/>',
         path('M142 409 H752 L740 437 H188 Q158 430 142 409 Z', 'url(#fr_under)')]
    return s


def bay_frame():
    outer = 'M145 586 L175 449 Q178 437 190 437 H737 Q750 437 753 449 L781 586'
    inner = 'L767 586 L742 464 Q741 456 733 456 H196 Q188 456 187 464 L160 586 Z'
    s = [path(f'{outer} {inner}', 'url(#fr_rail)'),
         stroke(outer, '#281810', 2, 0.75),
         stroke('M150 584 L179 450 Q182 440.5 190 440.5 H737 Q746 440.5 749 450 L776 584', '#c6ad98', 1.5, 0.55),
         stroke('M161 584 L188 464 Q189 457 196 457 H733 Q740 457 741.5 464 L766 584', '#1c1009', 3.4, 0.8),
         stroke('M164 582 L191 466 Q192 461 197 461 H731 Q737 461 738 466 L761 578', '#b59c88', 1, 0.35),
         stroke('M745 466 L768 580', '#180d07', 7, 0.5), stroke('M183 466 L157 580', '#180d07', 4, 0.35)]
    # notches under the top rail
    s.append(path(''.join(f'M{x:.1f} 459.5h4' for x in (200 + 8.62 * i for i in range(62))),
                  stroke='#170c06', sw=2.4, sop=0.55))
    rng = random.Random(11)
    s.append(path(''.join(f'M{742 + (y - 462) * 0.2 - rng.uniform(1, 6):.1f} {y:.1f}h{rng.uniform(1, 4):.1f}'
                          for y in (462 + 2.6 * i for i in range(20))), stroke='#170c06', sw=1.6, sop=0.7))
    return s


def mouldings():
    s = [path(OUTLINE, stroke='#3a2518', sw=3),
         stroke('M11.5 545 V34 Q12 7.5 36 7.5 H895 Q916 8 916.5 30 L917 558 Q916 579 896 579.5 H788', '#2b1a10', 3, 0.45),
         stroke('M9 370 V30 Q10 5 32 4 H896 Q919 4 919.6 28', '#a5866f', 1, 0.5),
         stroke('M14.5 56 V540', '#1f120a', 2.4, 0.4),
         stroke('M143 582 H40 Q14 582 10 562', '#a48a76', 1.2, 0.5),
         stroke('M786 582 H892 Q913 581 918 562', '#a48a76', 1.2, 0.5)]
    # lit ledges: broken glints, never one even line
    s += [stroke('M18 58 V545', '#e3d0bd', 4.6, 0.14), stroke('M17.8 172 V540', '#fff0de', 1.3, 0.26),
          stroke('M909.8 66 V545', '#e9d0b8', 4.5, 0.13)]
    s.append(path('M136 10.5 H762', stroke='#d9c1ab', sw=3.4, sop=0.24))
    s += [stroke('M132 6 H792', '#2a180d', 3.4, 0.55), stroke('M132 45.5 H794', '#c2a791', 1.4, 0.45),
          stroke('M30 12 Q16 14 15 30', '#d9c1ab', 1.4, 0.55)]
    # raised rim round the label
    s += [stroke('M49 410 V60 Q49 47 62 46 H70 M866 46 Q880 47 880.5 60 V398 Q880 414 866 416', '#bda28d', 1.5, 0.55),
          stroke('M52.5 411 V62 M877 62 V400', '#25150b', 2, 0.35),
          stroke('M50 412 Q52 417 62 418 H140 M790 418 H866', '#bda28d', 1.3, 0.4),
          rect(882, 58, 6, 352, '#24150c', op=0.22), rect(38, 58, 9, 352, '#24150c', op=0.14)]
    # side wall seams
    for y in (116, 119.5):
        s += [stroke(f'M19 {y} H46', '#1d1008', 1.6, 0.6), stroke(f'M882 {y - 1.5} H912', '#1d1008', 1.6, 0.6)]
    # tabs along the top
    s += [path('M66 2 H124 V44 Q120 48 108 48 H78 Q68 48 66 44 Z', '#7a5b49', fop=0.55),
          rect(59, 4, 7, 42, '#2a180d', op=0.55), rect(124, 3, 9, 43, '#2a180d', op=0.6),
          stroke('M67 45 Q80 49 96 48 H112 Q121 47 124 43', '#22130a', 2.6, 0.8),
          stroke('M67.5 5 V43 M122.5 5 V42', '#c5a992', 1, 0.45),
          path('M68.5 27.5 L93.2 10.8 L112 27.5 H106.4 V40 H79 V27.5 Z', stroke='#c9ad95', sw=1.2, sop=0.55),
          path('M798 2 H862 V45 Q858 49 846 48 H812 Q800 48 798 44 Z', '#8a6a55', fop=0.48),
          rect(797, 3, 9, 43, '#2a180d', op=0.7), rect(857, 3, 8, 43, '#2a180d', op=0.65),
          stroke('M800 44 Q808 50 822 49 H846 Q858 48 861 43', '#22130a', 2.4, 0.75),
          stroke('M807 5 V42 M856 5 V42', '#c5a992', 1, 0.4),
          rect(762, 14, 35, 27, '#3a2417', op=0.25)]
    # levers moulded into the lower sides
    s += [path('M19 398 L31 390 Q40 412 52 422 L72 428 L48 428 Q36 420 30 412 V470 Q36 500 56 545 L19 548 Z',
               '#cdb29c', fop=0.24),
          path('M39 424 Q54 446 72 458 Q84 466 78 473 Q72 478 62 470 Q46 456 34 434 Z', '#3a2416', fop=0.4),
          stroke('M38 424 Q54 446 72 458 Q81 463 80 468', '#c9af99', 1.3, 0.5),
          stroke('M78 473 Q72 478 64 472', '#1c0f07', 3, 0.7),
          stroke('M27 392 L34 393 Q42 410 56 420', '#e0cab6', 1.3, 0.5),
          path('M904 398 L890 390 Q884 408 872 420 L892 424 L896 414 V470 Q892 500 874 545 L906 548 Z',
               '#cdb29c', fop=0.24),
          path('M890 424 Q874 448 856 458 Q844 466 849 473 Q856 479 866 470 Q884 452 895 432 Z', '#3a2416', fop=0.4),
          stroke('M890 424 Q874 448 856 458 Q846 463 847 469', '#c9af99', 1.3, 0.5),
          stroke('M849 473 Q856 478 864 472', '#1c0f07', 3, 0.7)]
    for cx in (205, 722):
        s.append(stroke(f'M{cx - 10} 544 H{cx + 7} L{cx + 14} 553 L{cx + 7} 563 H{cx - 10} L{cx - 5} 553 Z',
                        '#eedcc8', 1.1, 0.15))
    # small square bosses
    for cx, cy in ((46.5, 484.5), (881.5, 487)):
        s += [path(f'M{cx - 5} {cy - 10} H{cx + 5} L{cx + 6} {cy - 6} L{cx + 11} {cy - 4} V{cy + 5} L{cx + 6} {cy + 7} '
                   f'L{cx + 4} {cy + 11} H{cx - 5} L{cx - 7} {cy + 6} L{cx - 11} {cy + 4} V{cy - 5} L{cx - 6} {cy - 7} Z',
                   '#2e1a0f', fop=0.5), circle(cx, cy, 6.5, '#25140a', op=0.45)]
    # the two side grips stick out past the walls
    for d in ('M0.8 386 L6 380 V544 L0.8 537 Z', 'M927.2 377 L922.6 371 V547 L927.2 538 Z'):
        s.append(path(d, '#b29c8a', fop=0.4))
    s += [stroke('M1 495 H5.5', '#e8d8c8', 2, 0.7), stroke('M922.5 374 L927 379', '#ddc9b6', 1.4, 0.7)]
    return s


def screws():
    s = []
    rng = random.Random(5)
    # centre, lit arc (from, to), second glint arc
    for (cx, cy), (a0, a1), (b0, b1) in (((34.5, 30.3), (150, 285), (100, 130)), ((894, 30), (200, 335), (340, 375)),
                                         ((33.2, 555.8), (110, 215), (60, 90)), ((894, 556), (-15, 100), (120, 150))):
        recess = rounded(cx - 15.5, cy - 15.5, 31, 31, 13 if cy < 100 else 9)
        s += [circle(cx, cy, 20, '#1a0c04', op=0.18), path(recess, '#25150b', stroke='#25150b', sw=2.4, op=0.9),
              circle(cx, cy, 15.4, stroke='#7b604c', sw=1, sop=0.45),
              circle(cx, cy, 10.5, '#473123'), circle(cx, cy, 7, '#2a190e'),
              stroke(f'M{cx - 4} {cy} H{cx + 4} M{cx} {cy - 4} V{cy + 4}', '#120904', 2.6, 0.9),
              crescent(cx, cy, 10, a0 - 14, a1 + 14, 7, '#a88f7c', 0.35),
              crescent(cx, cy, 10.4, a0, a1, 3.8, '#c4ae9a', 0.8),
              crescent(cx, cy, 10.8, a0 + 30, a1 - 40, 1.8, '#f7e8d6', 0.8),
              crescent(cx, cy, 9, b0, b1, 2, '#e8d8c6', 0.6),
              circle(cx + 0.6, cy + 0.6, 1.3, '#cdb8a4', op=0.8)]
        for color, n, reach, op in (('#f4e3d0', 8, 10, 0.4), ('#0d0602', 12, 10, 0.45)):
            s.append(marks([(cx + rng.gauss(0, reach / 2), cy + rng.gauss(0, reach / 2), rng.uniform(0.5, 2),
                             rng.choice((0, 0.5, -0.5))) for _ in range(n)], color, 1, op))
    return s


def moulded_grid():
    """The embossed squares all over the shell."""
    px, py = 8.62, 9.0
    rng = random.Random(31)

    def skip(x, y):
        cx, cy = x + 3, y + 3
        if 55 < cx < 876 and 47 < cy < 413:  # label and its rim
            return True
        if cy < 47 and (58 < cx < 134 or 762 < cx < 866):  # tabs and the embossed name
            return True
        if 437 < cy:  # bay rails
            left = 175 - (cy - 449) * 0.219
            right = 753 + (cy - 449) * 0.204
            if left - 3 < cx < right + 3 and (cy < 461 or cx < left + 16 or cx > right - 16):
                return True
        return False

    # half-unit integers under scale(.5); the round joins soften the corners
    lit, lips = ([], [], []), []
    rows = [12.5 + py * i for i in range(64)]
    cols = [19.0 + px * i + (0.5 if i % 2 == 0 else -0.5) for i in range(104)]
    for y in rows:
        for x in cols:
            if skip(x, y):
                continue
            tone = min(2, int(3 * min(0.999, max(0, clumps(x * 1.4, y * 1.7) + rng.uniform(-0.3, 0.3)))))
            gx, gy = round(x * 2 + rng.uniform(-0.6, 0.6)), round(y * 2 + rng.uniform(-0.6, 0.6))
            lit[tone].append(f'M{gx + 1} {gy + 1}h9v10h-9z')
            lips.append(f'M{gx + 1} {gy + 12}h{rng.choice((8, 9, 10))}')
    dark, deep = [], []
    for i, x in enumerate(cols):
        u = x - (2.1 if i % 2 == 0 else 1.1)
        bucket = deep if i % 2 == 0 else dark
        if 55 < u < 876:
            bucket.append(f'M{u:.1f} 12V45M{u:.1f} 416V436M{u:.1f} 462V580')
        else:
            bucket.append(f'M{u:.1f} 44V580')
    for y in rows:
        v = y - 1.6
        if v < 47 or v > 415:
            dark.append(f'M18 {v:.1f}H912')
        else:
            dark.append(f'M18 {v:.1f}H47M882 {v:.1f}H912')
    half = 'transform="scale(.5)"'
    s = [path(''.join(dark), stroke='#24130a', sw=1.8, sop=0.12),
         path(''.join(deep), stroke='#1c0d05', sw=2.4, sop=0.16)]
    for cells, op in zip(lit, (0.07, 0.11, 0.16)):
        d = ''.join(cells)
        s += [path(d, '#f2d9c3', stroke='#f2d9c3', sw=3.6, op=round(op * 0.4, 3), extra=half),
              path(d, stroke='#f2d9c3', sw=1.5, sop=op, extra=half)]
    s.append(path(''.join(lips), stroke='#f6e2cd', sw=2, sop=0.17, extra=half))
    return s


# ---------------------------------------------------------------- front: label
def sony_letters(fill, **kw):
    so = ('M270 35 C350 32 420 45 475 78 L490 52 H540 V182 H505 C480 130 420 92 300 90 C210 88 165 112 165 140 '
          'C165 172 210 182 300 193 C470 212 562 250 560 340 C558 420 450 466 315 465 C230 464 165 450 118 425 '
          'L105 445 H62 V300 H108 C125 362 200 410 315 412 C400 413 455 390 455 355 C455 318 400 305 280 290 '
          'C130 272 55 240 55 160 C58 80 150 38 270 35 Z')
    o = ('M640 250 C640 130 771 35 933 35 C1095 35 1226 130 1226 250 C1226 370 1095 465 933 465 '
         'C771 465 640 370 640 250 Z M770 250 C770 340 845 412 937 412 C1030 412 1104 340 1104 250 '
         'C1104 160 1030 90 937 90 C845 90 770 160 770 250 Z')
    n = ('M36 70 H232 L492 298 L495 125 Q492 108 420 106 V70 H640 V106 Q570 108 565 125 L562 445 H490 L185 180 V385 '
         'Q188 405 255 406 V443 H36 V406 Q105 404 108 385 V125 Q104 108 36 106 Z')
    y = ('M695 70 H960 V106 Q915 110 935 125 L1015 230 L1100 128 Q1115 108 1072 106 V70 H1288 V108 Q1245 110 1225 128 '
         'L1055 325 V385 Q1060 408 1118 410 V445 H862 V410 Q925 408 932 385 V322 L765 128 Q745 108 695 106 Z')
    rule = 'fill-rule="evenodd"'
    return [zoom(136, 354, 16, [path(so, fill, extra=rule, **kw), path(o, fill, extra=rule, **kw)]),
            zoom(214, 354, 16, [path(n, fill, **kw), path(y, fill, **kw)])]


def prints():
    ink, black, orange = '#241609', '#1f1308', '#fb5806'
    bold, regular = 'Arial Bold.ttf', 'Arial.ttf'
    s = [lettering('INDEX', regular, 77.2, 119.5, 83.3, 9.8, '#2a1a0e', 0.25),
         line(60, 92.4, 870.6, 94.9, '#4a3a2c', 1.35, 0.9), line(60, 135.6, 870.6, 137.8, '#4a3a2c', 1.35, 0.9),
         line(60, 93.9, 870.6, 96.4, '#fffdf4', 1.2, 0.8), line(60, 137.1, 870.6, 139.3, '#fffdf4', 1.2, 0.8),
         lettering('B', bold, 84.6, 115.2, 311.6, 41, black, 0.5),
         lettering('C-60', regular, 84.2, 112.8, 335.6, 10.2, '#4a0c00', 0.45)]
    s += sony_letters(black)
    # registered mark
    s += [circle(294, 379, 3.9, stroke=ink, sw=0.9), lettering('R', bold, 292.3, 295.9, 381.1, 4.4, ink)]
    s += [lettering('TYPE', bold, 141.5, 174.4, 400.8, 10.4, ink, 0.2),
          path('M179.6 390.5 H184.6 V392.2 H183.5 V399.1 H184.6 V400.8 H179.6 V399.1 H180.7 V392.2 H179.6 Z', ink),
          lettering('(NORMAL)', bold, 186.8, 258.6, 400.8, 10.4, ink, 0.2),
          lettering('POSITION', bold, 262.8, 327.2, 400.8, 10.4, ink, 0.2)]
    s.append(path('M429.4 365.6 H466.9 V354.6 L489.8 377.2 L466.9 400.2 V388.2 H429.4 Z', orange))
    s += [stroke('M550.6 386.6 H531 L538.8 373.2 H611.4 L606.2 380.2 H590.5', ink, 1.15, 1, 'butt'),
          lettering('Compact', 'Arial Bold Italic.ttf', 539.4, 590.8, 382.4, 6.9, ink),
          lettering('Cassette', 'Arial Bold Italic.ttf', 552, 605, 389.4, 6.9, ink)]
    chf = ('M288 172 C275 120 238 88 180 88 C105 88 57 145 57 223 C57 302 105 357 180 357 C238 357 279 322 290 270 '
           'L240 270 C231 298 209 311 181 311 C134 311 107 273 107 223 C107 170 134 134 181 134 C210 134 232 148 240 172 Z '
           'M317 103 H366 V199 H473 V103 H522 V350 H473 V242 H366 V350 H317 Z '
           'M558 103 H738 V144 H606 V204 H721 V245 H606 V350 H558 Z')
    six = ('M848 96 H896 L837 178 C890 175 928 218 928 269 C928 320 888 360 837 360 C786 360 746 322 746 270 '
           'C746 242 755 227 770 206 Z ' + disc(838, 270, 47))
    zero = ('M938 229 C938 155 996 96 1068 96 C1140 96 1198 155 1198 229 C1198 303 1140 362 1068 362 '
            'C996 362 938 303 938 229 Z M983 229 C983 280 1021 318 1069 318 C1117 318 1155 280 1155 229 '
            'C1155 178 1117 139 1069 139 C1021 139 983 178 983 229 Z')
    s.append(zoom(620, 345, 7, [path(chf, orange),
                                path(six, black, extra='fill-rule="evenodd"'),
                                path(zero, black, extra='fill-rule="evenodd"')]))
    return s


def label():
    x, y, w, h = LABEL
    holes = ' '.join(disc(cx, cy, 60) for cx, cy in HOLES) + ' ' + rounded(*WINDOW, 3)
    even = 'fill-rule="evenodd"'
    # orange band with the black panel cut out of it, then the panel with its openings
    s = [stroke(rounded(x, y + 1.2, w, h, 12), '#1c0e05', 2.6, 0.5),
         path(rounded(x, y, w, h, 12) + ' ' + PANEL, 'url(#fr_cream)', extra=even),
         path(f'M{x} 179.4 L{x + w} 180.6 V349.8 H{x} Z {PANEL}', 'url(#fr_orange)', extra=even),
         path(f'{PANEL} {holes}', 'url(#fr_panel)', extra=even),
         stroke(PANEL, '#7a2c04', 2.4, 0.6),
         stroke('M143.5 200 Q143.5 195.5 149 195.5 H783 Q788 195.5 788 200 V329', '#120a04', 5, 0.55),
         path(rounded(148.5, 199.8, 634.5, 130.5, 7), stroke='#8d7760', sw=1.1, sop=0.5),
         stroke(rounded(x + 0.8, y + 0.8, w - 1.6, h - 1.6, 11), '#fffaf0', 1.1, 0.7)]
    rng = random.Random(23)
    # paper lies unevenly lit
    for _ in range(46):
        cx, cy = rng.uniform(90, 840), rng.choice((rng.uniform(66, 168), rng.uniform(362, 396)))
        kind, op = rng.choice((('fr_paper_lo', 0.07), ('fr_paper_hi', 0.16)))
        s.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rng.uniform(18, 60):.0f}" ry="{rng.uniform(5, 12):.0f}" '
                 f'fill="url(#{kind})" opacity="{op}"/>')
    s += grit(rng, 3600, on_cream, ('#fffef9', 0.5), ('#a98a6a', 0.17))
    s += grit(rng, 800, on_orange, ('#ff9448', 0.28), ('#b23c00', 0.2), relief=False)
    s += grit(rng, 2600, on_panel, ('#93806a', 0.15), ('#140a04', 0.23), sw=0.9)
    s.append(marks([(x, y, 1, 0) for x, y in scatter(rng, 20, on_panel)], '#d9c7ae', 1.2, 0.45))
    # soft edge where the sticker meets the plastic
    for dy, sw, op in ((2.6, 5, 0.13), (1.6, 2.6, 0.22)):
        s.insert(0, stroke(rounded(x, y + dy, w, h, 12), '#160a03', sw, op))
    return s


def hole_rims():
    """The clear collar round each spool opening."""
    s = []
    for cx, cy in HOLES:
        s += [circle(cx, cy, 65, stroke='#140b05', sw=2.4, sop=0.28),
              circle(cx, cy, 63, stroke='#a8947a', sw=1.6, sop=0.5),
              circle(cx, cy, 59, stroke='#55422e', sw=7),
              circle(cx, cy, 56, stroke='#8a7253', sw=1.6),
              circle(cx, cy, 53, stroke='#685239', sw=4.6),
              circle(cx, cy, 51, stroke='#b49e78', sw=1.3),
              crescent(cx, cy, 59, 20, 150, 4, '#c3ab86', 0.5),
              crescent(cx, cy, 61.5, 180, 290, 2.4, '#d6c3a2', 0.5),
              crescent(cx, cy, 55.5, 130, 235, 2.6, '#e3d2ae', 0.6),
              crescent(cx, cy, 57.5, -50, 45, 4.5, '#170d05', 0.55),
              stroke(arc(cx, cy, 55, 196, 214), '#f6ead0', 1.3, 0.65)]
    return s


def window_glass():
    x, y, w, h = WINDOW
    r = rounded(x, y, w, h, 3)
    s = [path(r, 'url(#fr_glass)'),
         path(f'M{x} {y} H{x + 30} V{y + h} H{x} Z', 'url(#fr_edge_l)'),
         path(f'M{x + w - 30} {y} H{x + w} V{y + h} H{x + w - 30} Z', 'url(#fr_edge_r)'),
         # see-through gap between the packs catching the light
         path(f'M468 {y} H540 Q514 262 524 300 L536 {y + h} H462 L474 300 Z', 'url(#fr_gap)'),
         path(f'M492 {y} H503 L497 {y + h} H486 Z', 'url(#fr_gap)'),
         path(f'M372 {y} H404 L378 {y + h} H360 Z', '#e9cfae', fop=0.035),
         path(f'M380 {y} H392 L370 {y + h} H364 Z', '#e9cfae', fop=0.04),
         stroke(r, '#0d0703', 3.2, 0.9),
         path(f'M{x + 2} {y - 2} L{x + 8} {y - 9} L{x + 13} {y - 2} Z M{x + w - 13} {y - 2} L{x + w - 8} {y - 9} '
              f'L{x + w - 2} {y - 2} Z', '#120a04', fop=0.8), stroke(rounded(x + 3.4, y + 3.4, w - 6.8, h - 6.8, 2), '#a8927a', 1.1, 0.55),
         stroke(f'M{x + 9} {y - 5} H{x + w - 9}', '#0f0804', 5, 0.6),
         stroke(f'M{x + 2} {y + h + 3} H{x + w - 2}', '#8f7a63', 1.2, 0.7),
         stroke(f'M{x - 2} {y + 6} V{y + h - 6}', '#93806a', 1, 0.6)]
    for (cx, cy), a0, a1 in zip(HUBS, (-28, 142), (38, 208)):
        s += [path(arc(cx, cy, 98.5, a0, a1), stroke='#e2bd98', sw=2.4, sop=0.6),
              path(arc(cx, cy, 90, a0 + 3, a1 - 3), stroke='#3d2a1a', sw=1.6, sop=0.35),
              path(arc(cx, cy, 86, a0 + 5, a1 - 5), stroke='#d8c4a0', sw=3, sop=0.18)]
    rng = random.Random(41)

    def in_window(px, py):
        return x + 5 < px < x + w - 5 and y + 5 < py < y + h - 5

    s += grit(rng, 900, in_window, ('#a89078', 0.15), ('#050201', 0.28), sw=0.8)
    s.append(marks([(px, py, 0.5, 0) for px, py in scatter(rng, 40, in_window)], '#e8d4ba', 0.9, 0.4))
    # thickness of the pane
    s += [path(rounded(x + 6.5, y + 6.5, w - 13, h - 13, 2), stroke='#c9b093', sw=0.8, sop=0.16),
          stroke(f'M{x + 12} {y + h - 9} H{x + w - 40}', '#b89f84', 2, 0.07),
          stroke(f'M{x + 30} {y + 8} H{x + 140}', '#e0c8aa', 1.5, 0.08)]
    # printed scale
    s += [line(370, 266.4, 559, 266.4, '#c7b49a', 4.6, 0.14), line(370, 266.4, 559, 266.4, '#c7b49a', 2.2, 0.68)]
    for tx, top, bottom in ((368.8, 252.5, 280), (392.6, 260, 272.5), (416.4, 253.5, 280), (440, 260, 272.5),
                            (463.6, 240, 281), (487.4, 260, 272.5), (511, 253.5, 280), (535, 260, 272.5),
                            (558, 252.5, 279)):
        s += [rect(tx - 1.3, top, 2.6, bottom - top, '#c7b49a', 1, op=0.5),
              line(tx, top + 2, tx, bottom - 2, '#3a2c1e', 0.9, 0.7),
              circle(tx, 266.4, 1.2, '#1a0f07')]
    for gx, gy, gr, op in ((348.5, 219, 1.3, 0.8), (578, 300, 1.1, 0.7), (351, 300, 0.9, 0.6), (468, 297, 1.2, 0.5)):
        s.append(circle(gx, gy, gr, '#f3e6d2', op=op))
    return s


def surface():
    """Embossed name, sheen, scratches, dust and grain."""
    rng = random.Random(60)
    s = []
    # the name pressed into the top right corner
    box = 'translate(768.5 19) scale(0.5603 0.66) translate(-139.75 -357.75)'
    s += [group(sony_letters('none', stroke='#1f1007', sw=22), f'translate(1.1 1.2) {box}', op=0.5),
          group(sony_letters('#8a6d58', stroke='#c7ad96', sw=12), box, op=0.42)]
    for x, y, rx, ry, kind, op in ((200, 24, 130, 20, 'light', 0.12), (560, 24, 190, 20, 'dim', 0.14),
                                   (80, 520, 80, 80, 'light', 0.08), (300, 570, 150, 24, 'light', 0.14),
                                   (660, 570, 110, 24, 'light', 0.1), (470, 455, 260, 30, 'dim', 0.16),
                                   (870, 470, 45, 90, 'light', 0.08), (30, 230, 20, 160, 'light', 0.08),
                                   (170, 440, 80, 30, 'dim', 0.2), (590, 490, 150, 40, 'light', 0.05)):
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#fr_{kind})" opacity="{op}"/>')
    for y, x0, x1, strength in ((44, 140, 760, 0.4), (418, 60, 150, 0.4), (422, 380, 860, 0.22),
                                (439.5, 190, 736, 0.55), (522, 180, 745, 0.3), (582, 20, 140, 0.5),
                                (582, 790, 905, 0.5), (584, 160, 760, 0.4)):
        x = x0
        while x < x1:
            n = rng.uniform(10, 60)
            if rng.random() < 0.6:
                s.append(sliver(x, y + rng.uniform(-0.4, 0.4), min(x + n, x1), y + rng.uniform(-0.4, 0.6),
                                rng.uniform(0.6, 1.3), '#f0dcc6', strength * rng.uniform(0.4, 1)))
            x += n + rng.uniform(4, 26)
    for y, sw, op in ((567.5, 4.5, 0.1), (567.5, 1.2, 0.28), (579, 5, 0.12)):
        s.append(path(f'M160 {y} H222 M265 {y} H300 M412 {y} H515 M706 {y} H766', stroke='#fbeee0', sw=sw, sop=op))
    # cloudy plastic
    for _ in range(70):
        x, y = rng.choice(((rng.uniform(20, 910), rng.uniform(10, 44)), (rng.uniform(20, 910), rng.uniform(416, 578)),
                           (rng.uniform(20, 910), rng.uniform(416, 578)),
                           (rng.choice((rng.uniform(14, 50), rng.uniform(882, 914))), rng.uniform(50, 420))))
        kind, op = rng.choice((('light', 0.07), ('light', 0.1), ('dim', 0.13), ('dim', 0.18)))
        s.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rng.uniform(9, 44):.0f}" ry="{rng.uniform(6, 22):.0f}" '
                 f'fill="url(#fr_{kind})" opacity="{op}"/>')
    # parts of the far half, dimly through the smoke
    for d, sw, op in (('M214 13 V42 M246 13 V42 M690 13 V42 M718 13 V42', 5, 0.1),
                      ('M60 428 Q150 436 176 447', 4, 0.16), ('M754 447 Q790 436 868 428', 4, 0.16),
                      ('M30 250 V330 M898 140 V262', 7, 0.09), ('M196 508 H300 M640 508 H728', 6, 0.14)):
        s += [stroke(d, '#150a03', sw * 2, op * 0.5), stroke(d, '#150a03', sw, op),
              group([stroke(d, '#ecd4bd', 0.8, op * 0.5)], f'translate(0 {sw * 0.7})')]
    # the walls are thick: every edge shows twice
    for d, op in (('M20.5 60 V372 M23 425 V540', 0.24), ('M903.5 60 V370 M902 424 V540', 0.2),
                  ('M134 40.5 H750', 0.22), ('M44 8.5 H62 M872 8.5 H888', 0.3), ('M44 573 H138', 0.3),
                  ('M792 573.5 H884', 0.3), ('M44 56 V404 Q46 420 64 423 H130 M802 423 H866 Q884 420 885.5 404 V56', 0.2),
                  ('M170 443 L139 584 M759 443 L788 584', 0.3)):
        s += [stroke(d, '#e9d0b8', 2.8, op * 0.35), stroke(d, '#f2ddc8', 0.8, op)]
    # glints down both walls, none quite alike
    for gx, w, y0, y1 in ((909.8, 3.6, 66, 545), (18, 3, 62, 540)):
        tones = ([], [], [])
        y = y0
        while y < y1:
            tones[rng.randrange(3)].append((gx - w / 2 + rng.uniform(-0.6, 0.6), y, w * rng.uniform(0.6, 1.1), 0))
            y += rng.uniform(7.6, 10.4)
        for items, sw, op in zip(tones, (1.2, 1.7, 2.1), (0.28, 0.45, 0.7)):
            s.append(marks(items, '#fbe9d6', sw, op, 'round'))
            s.append(marks(items, '#fbe9d6', sw * 2.4, round(op * 0.16, 2), 'round'))
    # beads of light along the ledges, following the moulding
    for y, x0, x1, sw, op in ((10, 140, 760, 2.4, 0.5), (13.6, 140, 760, 1.4, 0.35), (45, 140, 758, 0.9, 0.3),
                              (440.5, 192, 734, 1, 0.3)):
        tones = ([], [])
        x = x0
        while x < x1:
            n = rng.uniform(3, 7)
            tones[rng.random() < clumps(x * 2, y)].append((x, y + rng.uniform(-0.6, 0.6), n, 0))
            x += 8.62
        for items, k in zip(tones, (0.6, 1)):
            s.append(marks(items, '#fff0de', sw, round(op * k, 2), 'round'))
    s.append(marks([(rng.uniform(136, 762), rng.uniform(5, 8), rng.uniform(1, 3), 0) for _ in range(120)],
                   '#150a03', 1.4, 0.4))
    s += grit(rng, 4200, on_plastic, ('#f3dcc6', 0.2), ('#110803', 0.24))
    # hairline scratches
    for color, n, op in (('#f6e6d4', 22, 0.12), ('#f6e6d4', 7, 0.24), ('#170b04', 12, 0.22)):
        d = ''
        for x, y in scatter(rng, n, on_plastic):
            a, length = rng.uniform(-0.9, 0.5), rng.uniform(3, 14) * rng.choice((1, 1, 1, 2))
            dx, dy = length * math.cos(a), length * math.sin(a)
            d += f'M{x:.1f} {y:.1f}q{dx / 2:.1f} {dy / 2 + rng.uniform(-2, 2):.1f} {dx:.1f} {dy:.1f}'
        s.append(path(d, stroke=color, sw=0.55, sop=op, cap='round'))
    s += [stroke('M160 492 l-4 4 l4 3', '#e8d8c6', 0.9, 0.6), circle(636, 484, 1.3, '#f1e4d4', op=0.8),
          circle(76.5, 484.5, 1.5, '#f1e4d4', op=0.7), circle(505, 446.5, 1.4, '#e8d8c4', op=0.6),
          circle(655, 415, 0.9, '#f6ead8', op=0.7)]
    for _ in range(110):
        x, y = rng.uniform(12, 916), rng.choice((rng.uniform(8, 44), rng.uniform(414, 580)))
        s.append(circle(round(x, 1), round(y, 1), round(rng.uniform(0.3, 1), 1),
                        '#f6e8d6' if rng.random() < 0.65 else '#0e0703', op=round(rng.uniform(0.12, 0.45), 2)))
    return s


def front():
    defs = (
        f'<clipPath id="fr_body"><path d="{OUTLINE}"/></clipPath>'
        + lin('fr_smoke', [(0, '#7a5a48', 0.14), (0.7, '#6e5040', 0.22), (0.76, '#6e5040', 0.08), (1, '#6e5040', 0.04)])
        + lin('fr_rail', [(0, '#6e584a', 0.9), (0.12, '#3d2d22', 0.9), (1, '#4a372a', 0.8)])
        + lin('fr_cream', [(0, '#fbecd8', 1), (0.5, '#faeedc', 1), (1, '#f8f1df', 1)])
        + lin('fr_orange', [(0, '#fb5f0a', 1), (0.5, '#fd5a02', 1), (1, '#f95f06', 1)], 0, 0, 1, 0)
        + lin('fr_panel', [(0, '#453526', 1), (0.5, '#42332a', 1), (1, '#4a3929', 1)], 0, 0, 1, 1)
        + lin('fr_glass', [(0, '#0c0602', 0.34), (0.35, '#0c0602', 0.12), (1, '#0c0602', 0.16)])
        + lin('fr_edge_l', [(0, '#1a0d04', 0.1), (0.45, '#f1d6b4', 0.08), (1, '#3a2210', 0.18)], 0, 0, 1, 0)
        + lin('fr_edge_r', [(0, '#3a2210', 0.18), (0.55, '#f1d6b4', 0.08), (1, '#1a0d04', 0.1)], 0, 0, 1, 0)
        + lin('fr_under', [(0, '#180b03', 0.4), (0.35, '#180b03', 0.36), (0.65, '#180b03', 0.16),
                           (1, '#180b03', 0)], 0, 0, 1, 0)
        + lin('fr_gap', [(0, '#b29678', 0), (0.35, '#b29678', 0.13), (0.7, '#b29678', 0.06), (1, '#b29678', 0)],
              0, 0, 1, 0)
        + rad('fr_paper_lo', [(0, '#a57f55', 1), (1, '#a57f55', 0)])
        + rad('fr_paper_hi', [(0, '#ffffff', 1), (1, '#ffffff', 0)])
        + rad('fr_light', [(0, '#e9d3bd', 1), (1, '#e9d3bd', 0)])
        + rad('fr_dim', [(0, '#120904', 1), (1, '#120904', 0)])
    )
    s = tint() + mouldings() + bay_frame() + screws() + moulded_grid() + surface()
    return svg(defs, [group(s, clip='fr_body')] + label() + window_glass() + hole_rims() + prints())


# ---------------------------------------------------------------- output
def main():
    layers = {'shell': shell(), 'pack': pack(), 'bore': bore(), 'hub': hub(), 'hub_light': hub_light(),
              'front': front()}
    build('sony_chf', layers, hubs=HUBS, hub_r=HUB_R, pack_max=PACK_MAX_R, window=(0, 52, W, 386, 0),
          drums=DRUMS, drum_r=DRUM_R, label=(84, 95, 762, 42), on_label=True, under_hubs=('bore',),
          left_fill=0.77)


if __name__ == '__main__':
    main()
