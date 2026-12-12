"""Póster final para Inkscape (correr desde la raíz del repo, después de 07 en QGIS): El fuego en los humedales del Delta del Paraná."""
import sys, json, math, base64
sys.path.insert(0, 'scripts')
from texto_svg import texto_trazo, ancho
import geopandas as gpd, pandas as pd, numpy as np
from pyproj import Transformer

R = 'datos/'; C = 'salidas/capas/'
EXT = json.load(open(C + 'extensiones.json'))
RES = json.load(open(R + 'resumen.json'))
W, H = 1600, 2000
BG = '#0E171C'; TXT = '#EEF2F1'; MUT = '#9AAAB0'; ACC = '#7FD8CF'; NUM = '#FCF3C4'; LINE = '#2A3A42'
DS = 'DMSerifDisplay-Regular.ttf'; FR = 'FiraSans-Regular.ttf'; FM = 'FiraSans-Medium.ttf'; FSB = 'FiraSans-SemiBold.ttf'
FB = 'FiraSans-Bold.ttf'; CR = 'FiraSansCondensed-Regular.ttf'; CM = 'FiraSansCondensed-Medium.ttf'; CSB = 'FiraSansCondensed-SemiBold.ttf'
HEX = ['#3B0F6F', '#8C2981', '#DE4968', '#FE9F6D', '#FCFDBF']
def b64(f): return 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
def T(t, x, y, s, f, fill, anchor='start', track=0, halo=None, extra=''):
    w = ancho(t, s, f, track)
    if anchor == 'middle': x -= w / 2
    elif anchor == 'end': x -= w
    d, _ = texto_trazo(t, x, y, s, f, track)
    h = f'<path d="{d}" fill="none" stroke="{halo}" stroke-width="{s*0.22:.1f}" stroke-linejoin="round" opacity="0.9"/>' if halo else ''
    return h + f'<path d="{d}" fill="{fill}" {extra}/>'
def fint(n): return f'{int(round(n)):,}'.replace(',', '.')
def fpct(v): return f'{v:.1f}'.replace('.', ',') + ' %'
def lineas(texto, s, f, wmax):
    out, cur = [], ''
    for p in texto.split():
        prueba = (cur + ' ' + p).strip()
        if ancho(prueba, s, f) <= wmax: cur = prueba
        else: out.append(cur); cur = p
    out.append(cur); return out

o = [f'''<?xml version="1.0" encoding="UTF-8"?>
<!-- El fuego en los humedales del Delta del Paraná · Fabricio Ezequiel Vera · cartografía QGIS + diseño Inkscape -->
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
 <clipPath id="cmap"><rect x="70" y="370" width="940" height="1280"/></clipPath>
 <clipPath id="ccob"><rect x="1050" y="872" width="480" height="470" rx="6"/></clipPath>
 <linearGradient id="vel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0.0"/><stop offset="1" stop-color="{BG}" stop-opacity="0.55"/></linearGradient>
</defs>''']
o.append(f'<g inkscape:groupmode="layer" inkscape:label="Fondo"><rect width="{W}" height="{H}" fill="{BG}"/></g>')

# ---------------- encabezado
o.append('<g inkscape:groupmode="layer" inkscape:label="Encabezado">')
o.append(f'<rect x="70" y="72" width="34" height="3" fill="{ACC}"/>')
o.append(T('ANÁLISIS ESPACIAL  ·  TELEDETECCIÓN  ·  2020–2025', 116, 82, 19, FSB, ACC, track=2.5))
o.append(T('El fuego en los humedales', 66, 170, 88, DS, TXT))
o.append(T('del Delta del Paraná', 66, 258, 88, DS, TXT))
sub = ('Focos de calor detectados por satélite en el valle aluvial del Paraná, de Santa Fe al Río de la Plata. '
       'Los humedales herbáceos concentran la mayor parte de las quemas.')
for i, l in enumerate(lineas(sub, 24, FR, 1460)):
    o.append(T(l, 70, 304 + i * 31, 24, FR, MUT))
o.append('</g>')

# ---------------- mapa principal
MX, MY, MW, MH = 70, 370, 940, 1280
E = EXT['principal']; sx = MW / (E['xmax'] - E['xmin']); sy = MH / (E['ymax'] - E['ymin'])
def P(x, y): return MX + (x - E['xmin']) * sx, MY + (E['ymax'] - y) * sy
tr = Transformer.from_crs(4326, 5347, always_xy=True)
o.append('<g inkscape:groupmode="layer" inkscape:label="Mapa principal (QGIS)">')
o.append(f'<image x="{MX}" y="{MY}" width="{MW}" height="{MH}" preserveAspectRatio="none" xlink:href="{b64(C + "mapa_principal.png")}"/>')
# grilla
g = ''
for lon in (-61, -60, -59, -58):
    pts = [P(*tr.transform(lon, la)) for la in np.linspace(-35.5, -30.5, 60)]
    g += 'M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + ' '
for lat in (-32, -33, -34):
    pts = [P(*tr.transform(lo, lat)) for lo in np.linspace(-62, -57, 60)]
    g += 'M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + ' '
o.append(f'<path d="{g}" fill="none" stroke="#C9D6DA" stroke-opacity="0.14" stroke-width="1" clip-path="url(#cmap)"/>')
o.append(f'<rect x="{MX}" y="{MY}" width="{MW}" height="{MH}" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
o.append('</g>')
# rótulos de la grilla (fuera del marco)
o.append('<g inkscape:groupmode="layer" inkscape:label="Coordenadas">')
def cruce_lat(lat):  # x del borde izquierdo
    lo = np.linspace(-62, -57, 4000); xs = [P(*tr.transform(l, lat)) for l in lo]
    best = min(xs, key=lambda p: abs(p[0] - MX)); return best[1]
def cruce_lon(lon):
    la = np.linspace(-36, -30, 4000); ys = [P(*tr.transform(lon, l)) for l in la]
    best = min(ys, key=lambda p: abs(p[1] - (MY + MH))); return best[0]
for lat in (-32, -33, -34):
    y = cruce_lat(lat)
    if MY + 20 < y < MY + MH - 20:
        o.append(f'<path d="M{MX-7},{y:.1f} L{MX},{y:.1f}" stroke="{MUT}" stroke-width="1"/>')
        o.append(T(f'{abs(lat)}° S', MX - 11, y + 5, 15, CR, MUT, 'end'))
for lon in (-61, -60, -59, -58):
    x = cruce_lon(lon)
    if MX + 20 < x < MX + MW - 20:
        o.append(f'<path d="M{x:.1f},{MY+MH} L{x:.1f},{MY+MH+7}" stroke="{MUT}" stroke-width="1"/>')
        o.append(T(f'{abs(lon)}° O', x, MY + MH + 24, 15, CR, MUT, 'middle'))
o.append('</g>')

# localidades
loc = gpd.read_file(R + 'base.gpkg', layer='localidades')
lado = {'Santa Fe': 'izq', 'Paraná': 'der', 'Coronda': 'izq', 'Diamante': 'der', 'Victoria': 'der', 'San Lorenzo': 'izq',
        'Rosario': 'izq', 'Villa Constitución': 'izq', 'San Nicolás': 'izq', 'Ramallo': 'izq', 'San Pedro': 'izq',
        'Baradero': 'izq', 'Gualeguay': 'der', 'Zárate': 'izq', 'Campana': 'der', 'Tigre': 'der'}
o.append('<g inkscape:groupmode="layer" inkscape:label="Localidades">')
for _, r in loc.iterrows():
    x, y = P(r.geometry.x, r.geometry.y)
    if not (MX < x < MX + MW and MY < y < MY + MH): continue
    big = r.jerarquia == 1; s = 21 if big else 16; f = FSB if big else FM
    rad = 4.2 if big else 3.0
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad}" fill="{TXT}" stroke="{BG}" stroke-width="1.6"/>')
    w = ancho(r.nombre, s, f); side = lado.get(r.nombre, 'der')
    if side == 'izq' and x - 9 - w < MX + 6: side = 'der'
    if side == 'der' and x + 9 + w > MX + MW - 6: side = 'izq'
    if side == 'izq': o.append(T(r.nombre, x - 8, y + s * 0.34, s, f, TXT, 'end', halo=BG))
    else: o.append(T(r.nombre, x + 8, y + s * 0.34, s, f, TXT, halo=BG))
o.append('</g>')

# localizador (Argentina)
pais = gpd.read_file(R + 'base.gpkg', layer='provincias_pais')
IX, IY, IW, IH = MX + MW - 176, MY + 18, 158, 300
b = pais.total_bounds; k = min((IW - 20) / (b[2] - b[0]), (IH - 20) / (b[3] - b[1]))
ox = IX + (IW - (b[2] - b[0]) * k) / 2; oy = IY + (IH - (b[3] - b[1]) * k) / 2
def Q(x, y): return ox + (x - b[0]) * k, oy + (b[3] - y) * k
def path_geom(geom):
    d = ''
    polys = [geom] if geom.geom_type == 'Polygon' else list(geom.geoms)
    for p in polys:
        for ring in [p.exterior] + list(p.interiors):
            cs = [Q(x, y) for x, y in ring.coords]
            if len(cs) > 2: d += 'M' + ' L'.join(f'{a:.1f},{c:.1f}' for a, c in cs) + 'Z '
    return d
o.append('<g inkscape:groupmode="layer" inkscape:label="Localizador">')
o.append(f'<rect x="{IX}" y="{IY}" width="{IW}" height="{IH}" rx="6" fill="{BG}" fill-opacity="0.88" stroke="{LINE}" stroke-width="1"/>')
o.append(f'<path d="{"".join(path_geom(gg) for gg in pais.geometry)}" fill="#33464F" stroke="{BG}" stroke-width="0.6"/>')
x0, y0 = Q(E['xmin'], E['ymax']); x1, y1 = Q(E['xmax'], E['ymin'])
o.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1-x0:.1f}" height="{y1-y0:.1f}" fill="{ACC}" fill-opacity="0.25" stroke="{ACC}" stroke-width="1.5"/>')
o.append(T('ARGENTINA', IX + 12, IY + IH - 12, 12, CSB, MUT, track=1.5))
o.append('</g>')

# leyenda
LX, LY = MX + 22, MY + MH - 286
o.append('<g inkscape:groupmode="layer" inkscape:label="Leyenda">')
o.append(f'<rect x="{LX}" y="{LY}" width="300" height="262" rx="8" fill="{BG}" fill-opacity="0.9" stroke="{LINE}" stroke-width="1"/>')
o.append(T('Focos de calor por hexágono', LX + 20, LY + 36, 19, FSB, TXT))
o.append(T('2020–2025 · grilla H3 de ≈5,2 km²', LX + 20, LY + 60, 14.5, FR, MUT))
labs = ['1–4', '5–14', '15–39', '40–99', '100+']
for i, (c, l) in enumerate(zip(HEX, labs)):
    xx = LX + 20 + i * 52
    o.append(f'<rect x="{xx}" y="{LY+78}" width="50" height="16" fill="{c}"/>')
    o.append(T(l, xx + 25, LY + 116, 14, CM, TXT, 'middle'))
o.append(f'<rect x="{LX+20}" y="{LY+142}" width="30" height="20" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="6 4"/>')
o.append(T('Punto caliente significativo', LX + 62, LY + 152, 15.5, FM, TXT))
o.append(T('Getis-Ord Gi*, FDR q < 0,05', LX + 62, LY + 171, 13.5, FR, MUT))
o.append(f'<rect x="{LX+20}" y="{LY+196}" width="30" height="20" fill="none" stroke="#6FD6E3" stroke-width="2"/>')
o.append(T('Área de estudio', LX + 62, LY + 206, 15.5, FM, TXT))
o.append(T('valle aluvial del Paraná', LX + 62, LY + 225, 13.5, FR, MUT))
o.append('</g>')

# escala y norte
o.append('<g inkscape:groupmode="layer" inkscape:label="Escala y norte">')
kmpx = 1000 * sx; bx = MX + MW - 34 - 60 * kmpx; byy = MY + MH - 38
for i in range(3):
    o.append(f'<rect x="{bx + i*20*kmpx:.1f}" y="{byy}" width="{20*kmpx:.1f}" height="7" fill="{TXT if i % 2 == 0 else BG}" stroke="{TXT}" stroke-width="1"/>')
for i, v in enumerate([0, 20, 40, 60]):
    o.append(T(str(v) + (' km' if v == 60 else ''), bx + i * 20 * kmpx, byy - 9, 14, CR, TXT, 'middle' if v < 60 else 'middle', halo=BG))
nx, ny = MX + MW - 52, MY + MH - 128
o.append(f'<path d="M{nx},{ny-34} L{nx+13},{ny+8} L{nx},{ny} L{nx-13},{ny+8} Z" fill="{TXT}"/>')
o.append(f'<path d="M{nx},{ny-34} L{nx},{ny} L{nx-13},{ny+8} Z" fill="#9AAAB0"/>')
o.append(T('N', nx, ny + 32, 16, FSB, TXT, 'middle'))
o.append('</g>')

# ---------------- columna derecha: cifras
CX = 1050; CW = 480
o.append('<g inkscape:groupmode="layer" inkscape:label="Cifras">')
cifras = [(fint(RES['focos_aoi']), f"focos de calor detectados entre 2020 y 2025 en {fint(RES['aoi_km2'])} km² de valle aluvial."),
          (fpct(RES['pct_humedal_focos']), f"cayó sobre humedales herbáceos, que ocupan el {fpct(RES['pct_humedal_area'])} del área."),
          (fpct(RES['pct_focos_hot']), f"se concentra en puntos calientes estadísticos que cubren solo el {fpct(RES['pct_area_hot'])} del área.")]
y = 432
for big, txt in cifras:
    o.append(T(big, CX - 3, y, 78, DS, NUM))
    for j, l in enumerate(lineas(txt, 20.5, FR, CW)):
        o.append(T(l, CX, y + 36 + j * 27, 20.5, FR, '#C9D3D6'))
    o.append(f'<rect x="{CX}" y="{y + 108}" width="{CW}" height="1" fill="{LINE}"/>')
    y += 150
o.append('</g>')

# mapa de cobertura
o.append('<g inkscape:groupmode="layer" inkscape:label="Cobertura del suelo">')
o.append(T('COBERTURA DEL SUELO · ESA WORLDCOVER 2021', CX, 856, 15, FSB, ACC, track=1.8))
o.append(f'<image x="{CX}" y="872" width="{CW}" height="470" preserveAspectRatio="none" clip-path="url(#ccob)" xlink:href="{b64(C + "mapa_cobertura.png")}"/>')
COL = [('#2BB3A3', 'Humedal herbáceo'), ('#C8C27A', 'Pastizal'), ('#3F8F4F', 'Bosque'), ('#2F6FA8', 'Agua'), ('#E3B66B', 'Cultivos'), ('#E05A47', 'Urbano')]
for i, (c, n) in enumerate(COL):
    xx = CX + [0, 190, 335][i % 3]; yy = 1362 + (i // 3) * 28
    o.append(f'<rect x="{xx}" y="{yy}" width="15" height="15" rx="3" fill="{c}"/>')
    o.append(T(n, xx + 24, yy + 13, 15.5, FR, TXT))
o.append('</g>')

# gráfico área vs focos (vectorial)
t = pd.read_csv(R + 'cobertura_vs_focos.csv').set_index('codigo').loc[[90, 30, 10, 80, 40]]
o.append('<g inkscape:groupmode="layer" inkscape:label="Gráfico área vs focos">')
o.append(T('% DEL ÁREA Y % DE LOS FOCOS', CX, 1452, 15, FSB, ACC, track=1.8))
o.append(f'<rect x="{CX+346}" y="1440" width="14" height="10" fill="#5B7480"/>')
o.append(T('área', CX + 366, 1450, 14, FR, MUT))
o.append(f'<rect x="{CX+410}" y="1440" width="14" height="10" fill="#DE4968"/>')
o.append(T('focos', CX + 430, 1450, 14, FR, MUT))
bx0 = CX + 130; bw = CW - 130 - 62
for i, (cod, r) in enumerate(t.iterrows()):
    yy = 1476 + i * 34
    o.append(T(r.clase, bx0 - 10, yy + 17, 15.5, FR, TXT, 'end'))
    a = r.pct_area / 100 * bw; f = r.pct_focos / 100 * bw
    o.append(f'<rect x="{bx0}" y="{yy}" width="{max(a,1.5):.1f}" height="10" fill="#5B7480"/>')
    o.append(f'<rect x="{bx0}" y="{yy+12}" width="{max(f,1.5):.1f}" height="10" fill="#DE4968"/>')
    o.append(T(fpct(r.pct_area).replace(' %', '%'), bx0 + a + 6, yy + 9, 12.5, CR, MUT))
    o.append(T((fpct(r.pct_focos).replace(' %', '%') if r.pct_focos >= 0.1 else '<0,1%'), bx0 + f + 6, yy + 22, 12.5, CSB, '#F2A0AC'))
o.append('</g>')

# ---------------- serie mensual (vectorial)
s = pd.read_csv(R + 'serie_mensual.csv')
idx = pd.MultiIndex.from_product([range(2020, 2026), range(1, 13)], names=['anio', 'mes'])
s = s.set_index(['anio', 'mes']).reindex(idx, fill_value=0).reset_index()
SX0, SX1, SY0, SY1 = 120, 1530, 1738, 1868
vmax = 15000; n = len(s); bwid = (SX1 - SX0) / n
def interp(c1, c2, t):
    a = [int(c1[i:i+2], 16) for i in (1, 3, 5)]; b2 = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{int(a[k] + (b2[k]-a[k])*t):02X}' for k in range(3))
def color(v):
    t = math.sqrt(v / s.focos.max()) * 4; i = min(int(t), 3); return interp(HEX[i], HEX[i+1], t - i)
o.append('<g inkscape:groupmode="layer" inkscape:label="Serie mensual">')
o.append(T('DETECCIONES MENSUALES EN EL ÁREA DE ESTUDIO', 70, 1702, 15, FSB, ACC, track=1.8))
for v in (5000, 10000, 15000):
    yy = SY1 - v / vmax * (SY1 - SY0)
    o.append(f'<path d="M{SX0},{yy:.1f} L{SX1},{yy:.1f}" stroke="{LINE}" stroke-width="1"/>')
    o.append(T(fint(v), SX0 - 8, yy + 5, 13, CR, MUT, 'end'))
o.append(f'<path d="M{SX0},{SY1} L{SX1},{SY1}" stroke="#4A5A62" stroke-width="1.2"/>')
for i, r in s.iterrows():
    hgt = r.focos / vmax * (SY1 - SY0); x = SX0 + i * bwid + 1.2
    if r.focos > 0: o.append(f'<rect x="{x:.1f}" y="{SY1-hgt:.1f}" width="{bwid-2.4:.1f}" height="{hgt:.1f}" fill="{color(r.focos)}"/>')
tot = s.groupby('anio').focos.sum()
for k, a in enumerate(range(2020, 2026)):
    xc = SX0 + (k * 12 + 6) * bwid
    if k > 0: o.append(f'<path d="M{SX0 + k*12*bwid:.1f},{SY0-14} L{SX0 + k*12*bwid:.1f},{SY1+26}" stroke="{LINE}" stroke-width="1"/>')
    o.append(T(str(a), xc, SY1 + 24, 17, FSB, TXT, 'middle'))
    o.append(T(fint(tot[a]) + ' focos', xc, SY0 - 6, 13.5, CR, MUT, 'middle'))
im = int(s.focos.idxmax()); xm = SX0 + (im + 1) * bwid
o.append(f'<path d="M{xm+2:.1f},{SY0+6} L{xm+26:.1f},{SY0+6}" stroke="{NUM}" stroke-width="1.2"/>')
o.append(T(f"Agosto de 2020: {fint(s.focos.max())} detecciones", xm + 32, SY0 + 11, 15, FM, NUM))
o.append('</g>')

# ---------------- pie
o.append('<g inkscape:groupmode="layer" inkscape:label="Fuentes y autor">')
o.append(f'<rect x="70" y="1912" width="{W-140}" height="1" fill="{LINE}"/>')
pie = ('Fuentes: NASA FIRMS, VIIRS S-NPP 375 m (focos de vegetación, confianza nominal y alta) · ESA WorldCover 2021 v200 · '
       'Ecorregión Paraná flooded savanna (Dinerstein et al., 2017), al sur de 31,6° S · IGN. Método: grilla H3 res. 7 y Getis-Ord Gi* '
       '(k = 2, corrección FDR). Un foco de calor es una detección satelital, no un incendio individual. POSGAR 2007 / Argentina 5 (EPSG:5347).')
for i, l in enumerate(lineas(pie, 13.5, FR, 1050)):
    o.append(T(l, 70, 1938 + i * 19, 13.5, FR, MUT))
o.append(T('Fabricio Ezequiel Vera', W - 70, 1940, 19, FSB, TXT, 'end'))
o.append(T('Geografía · FHUC-UNL · github.com/fabricioeze66', W - 70, 1964, 14, FR, MUT, 'end'))
o.append(T('Cartografía: QGIS · Diseño: Inkscape · Análisis: Python', W - 70, 1984, 12.5, FR, MUT, 'end'))
o.append('</g>')
o.append('</svg>')
open('diseno/mapa_fuego_humedales_delta_parana.svg', 'w').write('\n'.join(o))
print('ok')
