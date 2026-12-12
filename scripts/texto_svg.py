"""Convierte texto en trazos SVG con fontTools (las letras se ven igual en cualquier compu)."""
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
FD = 'fuentes/'
_f = {}
def _font(n):
    if n not in _f:
        f = TTFont(FD + n); _f[n] = (f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm)
    return _f[n]
def ancho(t, size, fname, track=0):
    gs, cmap, upm = _font(fname); s = size / upm
    return sum(gs[cmap.get(ord(c))].width * s + track for c in t) - track
def texto_trazo(t, x, y, size, fname, track=0):
    gs, cmap, upm = _font(fname); s = size / upm; pen = SVGPathPen(gs); cx = x
    for c in t:
        g = cmap.get(ord(c)); gs[g].draw(TransformPen(pen, (s, 0, 0, -s, cx, y))); cx += gs[g].width * s + track
    return pen.getCommands(), cx - track - x
