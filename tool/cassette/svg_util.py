"""SVG helpers shared by the TDK cassette generators."""
from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS = '/System/Library/Fonts/Supplemental/'
_fonts = {}


def _font(font_file):
    if font_file not in _fonts:
        f = TTFont(FONTS + font_file)
        _fonts[font_file] = (f.getBestCmap(), f.getGlyphSet(), f['hmtx'], f['head'].unitsPerEm)
    return _fonts[font_file]


def text_width(text, font_file, size):
    cmap, _, hmtx, upem = _font(font_file)
    return sum(hmtx[cmap[ord(c)]][0] * size / upem if ord(c) in cmap else size * 0.28 for c in text)


def text_path(text, font_file, size):
    cmap, gs, hmtx, upem = _font(font_file)
    sc = size / upem
    x = 0.0
    ds = []
    for ch in text:
        gn = cmap.get(ord(ch))
        if gn is None:
            x += size * 0.28
            continue
        pen = SVGPathPen(gs)
        gs[gn].draw(TransformPen(pen, Transform().translate(x, 0).scale(sc, -sc)))
        d = pen.getCommands()
        if d:
            ds.append(d)
        x += hmtx[gn][0] * sc
    return ' '.join(ds)


def _stops(stops):
    return ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)


def lin(id, stops, x1=0, y1=0, x2=0, y2=1):
    return f'<linearGradient id="{id}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{_stops(stops)}</linearGradient>'


def rad(id, stops, cx='0.5', cy='0.5', r='0.5'):
    return f'<radialGradient id="{id}" cx="{cx}" cy="{cy}" r="{r}">{_stops(stops)}</radialGradient>'
