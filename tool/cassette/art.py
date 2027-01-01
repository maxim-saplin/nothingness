"""Drawing primitives and output shared by the photo-real cassette generators.

All geometry lives in a 928x586 space. flutter_svg has no filters or blend
modes: softness comes from gradients and stacked translucent strokes.

The preview merges every layer into one document, so gradient and clip ids need
a prefix of their own in each layer.
"""
import json
import math
import os

from svg_util import lin, rad, text_path, text_width

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
W, H = 928, 586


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


def fitted_text(text, font, start, end, cap_height, fill, halo=True, op=None, halo_color='#101117'):
    """Outlined text whose baseline runs exactly from start to end."""
    size = cap_height / 0.716
    (x0, y0), (x1, y1) = start, end
    sx = math.hypot(x1 - x0, y1 - y0) / text_width(text, font, size)
    d = text_path(text, font, size)
    t = f'translate({x0} {y0}) rotate({math.degrees(math.atan2(y1 - y0, x1 - x0)):.2f}) scale({sx:.4f} 1)'
    body = []
    if halo:
        body.append(path(d, stroke=halo_color, sw=2.6, sop=0.85))
    body.append(path(d, fill=fill, stroke=fill, sw=0.25))
    return group(body, t, op=op)


def svg(defs, body, view=f'0 0 {W} {H}'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}"><defs>{defs}</defs>{"".join(body)}</svg>'


# ---------------------------------------------------------------- parts
def screw_defs(bevel='screw_bevel', head='screw_head'):
    return (lin(bevel, [(0, '#565b6e', 1), (0.45, '#23252f', 1), (1, '#3c4050', 1)], 0, 0, 1, 1)
            + rad(head, [(0, '#22232d', 1), (1, '#0b0b11', 1)], '0.4', '0.35', '0.7'))


def screw(centre, rims, slot, crescents=(), dots=(), bevel='screw_bevel', head='screw_head'):
    """A dark cross-head screw in a recess, about 22 units in radius.

    rims: (radius, from, to, width, colour, opacity) lit arcs; slot: cross angle;
    crescents: path data of broad highlights; dots: (x, y, r, opacity) glints.
    """
    cx, cy = centre
    s = [circle(cx, cy, 21, '#14151e', stroke='#05060b', sw=2.2),
         circle(cx, cy, 17.6, stroke=f'url(#{bevel})', sw=3),
         circle(cx, cy, 13.8, '#07070c', stroke='#2c2e3c', sw=1.1),
         circle(cx, cy, 10.6, f'url(#{head})')]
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


def grain(rng, tones, x=(10, 921), bottom=579):
    """Sensor grain, one path per (colour, count, top, size, opacity) tone."""
    s = []
    for color, count, top, size, op in tones:
        d = ''.join(f'M{rng.uniform(*x):.1f} {rng.uniform(top, bottom):.1f}h{size}' for _ in range(count))
        s.append(path(d, stroke=color, sw=size, sop=op))
    return s


# ---------------------------------------------------------------- output
def _inner(doc):
    return doc[doc.index('>') + 1:doc.rindex('</svg>')]


def build(name, layers, *, hubs, hub_r, pack_max, window, drums, drum_r, label, on_label,
          pack_min=None, below=('shell',), under_hubs=(), over_hubs=('front',), tape_width=3.5,
          left_fill=1.0, tag='', hub_art=('hub', 'hub')):
    """Write the skin's layers, its geometry and a composed preview.

    layers: name -> SVG document; must include pack, hub, hub_light and every
    name in below / under_hubs / over_hubs. hubs and drums: ((x, y), (x, y)),
    left then right; drums are the guide wheels the tape runs round. window:
    (x, y, width, height, corner radius) the tape packs are clipped to. label:
    (x, y, width, height) of the track name; on_label when it is written on the
    printed label instead of on a paper sticker. left_fill: 0..1, how full the
    left reel is in the preview. tag: suffix for the preview and geometry files
    when several skins share one asset folder. hub_art: layer names of the
    left and right hub sprites, when they differ.

    Writes assets/cassette/<name>/*.svg, .tmp/<name>/preview.svg and
    .tmp/<name>/geometry.json (with `tag` before the extension).
    """
    pack_min = hub_r if pack_min is None else pack_min
    out = os.path.join(ROOT, 'assets', 'cassette', name)
    tmp = os.path.join(ROOT, '.tmp', name)
    os.makedirs(out, exist_ok=True)
    os.makedirs(tmp, exist_ok=True)
    for layer, doc in layers.items():
        with open(os.path.join(out, f'{layer}.svg'), 'w') as f:
            f.write(doc + '\n')

    body = [_inner(layers[layer]) for layer in below]
    packs = []
    for (cx, cy), fill in zip(hubs, (left_fill, 1 - left_fill)):
        r = pack_min + (pack_max - pack_min) * fill
        # ids repeat across the two copies on purpose: same gradient definitions
        packs.append(group([_inner(layers['pack'])], f'translate({cx - r} {cy - r}) scale({r / 100:.5f})'))
    body.append(group(packs, clip='pv_window'))
    body += [_inner(layers[layer]) for layer in under_hubs]
    for names in (hub_art, ('hub_light', 'hub_light')):
        for (cx, cy), layer in zip(hubs, names):
            body.append(group([_inner(layers[layer])],
                              f'translate({cx - hub_r} {cy - hub_r}) scale({hub_r / 100})'))
    body += [_inner(layers[layer]) for layer in over_hubs]
    x, y, w, h, r = window
    corner = f' rx="{r}"' if r else ''
    clip = f'<clipPath id="pv_window"><rect x="{x}" y="{y}" width="{w}" height="{h}"{corner}/></clipPath>'
    with open(os.path.join(tmp, f'preview{tag}.svg'), 'w') as f:
        f.write(svg(clip, body))

    with open(os.path.join(tmp, f'geometry{tag}.json'), 'w') as f:
        json.dump(dict(hubs=hubs, hub_r=hub_r, pack_min=pack_min, pack_max=pack_max, window=window,
                       drums=drums, drum_r=drum_r, label=label, on_label=on_label, below=below,
                       under_hubs=under_hubs, over_hubs=over_hubs, tape_width=tape_width,
                       hub_art=hub_art), f)
    print(name + tag, {layer: len(doc) for layer, doc in layers.items()})
