# -*- coding: utf-8 -*-
"""
Arma el proyecto de QGIS y la composición del mapa, y exporta PNG y PDF.
Correr desde la consola de Python de QGIS (3.34 o superior):
    exec(open(r'C:\\Users\\pc\\geopython\\incendios-delta-parana\\scripts\\06_mapa_qgis.py', encoding='utf-8').read())
"""
import os, json
from qgis.core import (QgsProject, QgsCoordinateReferenceSystem, QgsVectorLayer, QgsRasterLayer,
    QgsPalettedRasterRenderer, QgsFillSymbol, QgsLineSymbol, QgsMarkerSymbol, QgsRendererRange,
    QgsGraduatedSymbolRenderer, QgsPalLayerSettings, QgsTextFormat, QgsTextBufferSettings,
    QgsVectorLayerSimpleLabeling, QgsProperty, QgsPrintLayout, QgsLayoutItemMap, QgsLayoutPoint,
    QgsLayoutSize, QgsUnitTypes, QgsRectangle, QgsLayoutItemLabel, QgsLayoutItemPicture,
    QgsLayoutItemLegend, QgsLegendStyle, QgsLayoutItemScaleBar, QgsLayoutItemMapGrid,
    QgsLayoutItemMapOverview, QgsLayoutExporter, QgsApplication, QgsCoordinateTransform,
    QgsLayerTreeLayer, QgsSymbolLayer, Qgis, QgsLayoutItemShape, QgsSimpleFillSymbolLayer,
    QgsLayoutMeasurement, QgsLegendRenderer)
from qgis.PyQt.QtGui import QColor, QFont, QFontDatabase
from qgis.PyQt.QtCore import Qt

BASE = r'C:\Users\pc\geopython\incendios-delta-parana'
D = os.path.join(BASE, 'datos'); G = os.path.join(BASE, 'graficos'); OUT = os.path.join(BASE, 'salidas')
os.makedirs(OUT, exist_ok=True)
R = json.load(open(os.path.join(D, 'resumen.json'), encoding='utf-8'))

MM = QgsUnitTypes.LayoutMillimeters
BG = '#0B1622'; TXT = '#E6EDF3'; MUT = '#8FA3B8'; ACC = '#F57D15'
fams = set(QFontDatabase().families())
def fam(pref, fb='Segoe UI'):
    return pref if pref in fams else fb
F_TIT = fam('Fira Sans Black', fam('Fira Sans', 'Segoe UI Black'))
F_BOLD = fam('Fira Sans SemiBold', fam('Fira Sans', 'Segoe UI Semibold'))
F_REG = fam('Fira Sans', 'Segoe UI')
F_COND = fam('Fira Sans Condensed', F_REG)
print('Fuentes:', F_TIT, '|', F_BOLD, '|', F_REG, '|', F_COND)

prj = QgsProject.instance(); prj.clear()
CRS = QgsCoordinateReferenceSystem('EPSG:5347'); prj.setCrs(CRS)
prj.setTitle('Focos de calor en los humedales del Delta del Paraná (2020-2025)')

def vl(gpkg, layer, name):
    l = QgsVectorLayer(os.path.join(D, gpkg) + '|layername=' + layer, name, 'ogr')
    assert l.isValid(), name
    return l

def tfmt(size, color=TXT, family=None, bold=False):
    f = QFont(family or F_REG); f.setBold(bold)
    t = QgsTextFormat(); t.setFont(f); t.setSize(size); t.setSizeUnit(QgsUnitTypes.RenderPoints); t.setColor(QColor(color))
    return t

# ---------------- capas
WC = os.path.join(D, 'worldcover_30m_posgar5.tif')
OSC = {10: '#1F3427', 20: '#2B3427', 30: '#2C3532', 40: '#302F2A', 50: '#5C4B44', 60: '#3A3835', 80: '#0E2740', 90: '#173D3C', 95: '#173D3C'}
COL = {90: ('#2BB3A3', 'Humedal herbáceo'), 30: ('#C8C27A', 'Pastizal'), 10: ('#3F8F4F', 'Bosque'), 80: ('#2F6FA8', 'Agua'),
       40: ('#E3B66B', 'Cultivos'), 50: ('#E05A47', 'Urbano'), 60: ('#A89F91', 'Suelo desnudo'), 20: ('#8C7A4B', 'Arbustal')}
NOM = {10: 'Bosque', 20: 'Arbustal', 30: 'Pastizal', 40: 'Cultivos', 50: 'Urbano', 60: 'Suelo desnudo', 80: 'Agua', 90: 'Humedal herbáceo', 95: 'Manglar'}

wc_osc = QgsRasterLayer(WC, 'Cobertura (fondo oscuro)')
wc_osc.setRenderer(QgsPalettedRasterRenderer(wc_osc.dataProvider(), 1,
    [QgsPalettedRasterRenderer.Class(v, QColor(c), NOM[v]) for v, c in OSC.items()]))
wc_col = QgsRasterLayer(WC, 'Cobertura ESA WorldCover 2021')
wc_col.setRenderer(QgsPalettedRasterRenderer(wc_col.dataProvider(), 1,
    [QgsPalettedRasterRenderer.Class(v, QColor(c), n) for v, (c, n) in COL.items()]))

hexl = vl('delta.gpkg', 'hex_h3_r7', 'Focos por hexágono H3 (res. 7)')
bins = [(1, 4, '#3B0F6F', '1 – 4'), (5, 14, '#8C2981', '5 – 14'), (15, 39, '#DE4968', '15 – 39'),
        (40, 99, '#FE9F6D', '40 – 99'), (100, 100000, '#FCFDBF', '100 o más')]
rngs = []
for lo, hi, c, lab in bins:
    s = QgsFillSymbol.createSimple({'color': c, 'outline_style': 'no'})
    rngs.append(QgsRendererRange(lo - 0.5, hi + 0.5, s, lab))
hexl.setRenderer(QgsGraduatedSymbolRenderer('focos', rngs)); hexl.setOpacity(0.93)

mask = vl('delta.gpkg', 'mascara_fuera_aoi', 'Máscara fuera del área')
mask.setRenderer(mask.renderer().clone()); mask.renderer().setSymbol(QgsFillSymbol.createSimple({'color': '11,22,34,150', 'outline_style': 'no'}))
mask2 = vl('delta.gpkg', 'mascara_fuera_aoi', 'Máscara (mapa chico)')
mask2.renderer().setSymbol(QgsFillSymbol.createSimple({'color': '11,22,34,215', 'outline_style': 'no'}))

aoi = vl('delta.gpkg', 'aoi', 'Área de estudio')
aoi.renderer().setSymbol(QgsFillSymbol.createSimple({'style': 'no', 'outline_color': '#6FD6E3', 'outline_width': '0.45'}))
aoi2 = vl('delta.gpkg', 'aoi', 'Área de estudio (mapa chico)')
aoi2.renderer().setSymbol(QgsFillSymbol.createSimple({'style': 'no', 'outline_color': '#E6EDF3', 'outline_width': '0.3'}))

hot = vl('delta.gpkg', 'hotspots_gi_disuelto', 'Puntos calientes Gi* (95 %)')
hot.renderer().setSymbol(QgsFillSymbol.createSimple({'style': 'no', 'outline_color': '255,255,255,235', 'outline_width': '0.55', 'outline_style': 'dash'}))

prov = vl('base.gpkg', 'provincias', 'Provincias')
prov.renderer().setSymbol(QgsFillSymbol.createSimple({'style': 'no', 'outline_color': '#7D8FA3', 'outline_width': '0.35', 'outline_style': 'dot'}))

rios = vl('base.gpkg', 'rios', 'Ríos principales')
rios.setSubsetString("gna IN ('Río') AND (fna LIKE 'Río Paraná%' OR fna IN ('Río Coronda','Río Uruguay','Río Gualeguay','Río Carcarañá','Río Salado','Río Luján','Río Ibicuy'))")
rios.renderer().setSymbol(QgsLineSymbol.createSimple({'color': '#4F86BD', 'width': '0.35'}))

loc = vl('base.gpkg', 'localidades', 'Localidades')
ms = QgsMarkerSymbol.createSimple({'name': 'circle', 'color': TXT, 'outline_color': BG, 'outline_width': '0.35', 'size': '1.6'})
ms.setDataDefinedSize(QgsProperty.fromExpression('CASE WHEN jerarquia=1 THEN 2.6 ELSE 1.5 END'))
loc.renderer().setSymbol(ms)
pal = QgsPalLayerSettings(); pal.fieldName = 'nombre'
tf = tfmt(9.5, TXT, F_BOLD)
b = QgsTextBufferSettings(); b.setEnabled(True); b.setSize(1.0); b.setColor(QColor(BG)); tf.setBuffer(b)
pal.setFormat(tf)
try: pal.placement = Qgis.LabelPlacement.OrderedPositionsAroundPoint
except Exception: pal.placement = QgsPalLayerSettings.OrderedPositionsAroundPoint
pal.dist = 1.0
prop = getattr(QgsPalLayerSettings, 'Size', None) or QgsPalLayerSettings.Property.Size
pal.dataDefinedProperties().setProperty(prop, QgsProperty.fromExpression('CASE WHEN jerarquia=1 THEN 13 ELSE 9.5 END'))
loc.setLabeling(QgsVectorLayerSimpleLabeling(pal)); loc.setLabelsEnabled(True)

pais = vl('base.gpkg', 'provincias_pais', 'Argentina (provincias)')
pais.renderer().setSymbol(QgsFillSymbol.createSimple({'color': '#3A5068', 'outline_color': '#0B1622', 'outline_width': '0.12'}))

for l in [wc_osc, wc_col, hexl, mask, mask2, aoi, aoi2, hot, prov, rios, loc, pais]:
    prj.addMapLayer(l)

# ---------------- composición 400 x 500 mm
lay = QgsPrintLayout(prj); lay.initializeDefaults(); lay.setName('Mapa - Fuego en los humedales del Delta')
pg = lay.pageCollection().page(0); pg.setPageSize(QgsLayoutSize(400, 500, MM))
lay.pageCollection().setPageStyleSymbol(QgsFillSymbol.createSimple({'color': BG, 'outline_style': 'no'}))
prj.layoutManager().addLayout(lay)

def label(txt, x, y, w, h, size, color=TXT, family=None, align=Qt.AlignLeft, valign=Qt.AlignTop, html=False):
    it = QgsLayoutItemLabel(lay); it.setText(txt)
    it.setTextFormat(tfmt(size, color, family))
    it.setHAlign(align); it.setVAlign(valign)
    if html: it.setMode(QgsLayoutItemLabel.ModeHtml)
    it.attemptMove(QgsLayoutPoint(x, y, MM)); it.attemptResize(QgsLayoutSize(w, h, MM))
    it.setMarginX(0); it.setMarginY(0)
    lay.addLayoutItem(it); return it

def rect(x, y, w, h, color, alpha=255):
    s = QgsLayoutItemShape(lay); s.setShapeType(QgsLayoutItemShape.Rectangle)
    c = QColor(color); c.setAlpha(alpha)
    s.setSymbol(QgsFillSymbol.createSimple({'color': f'{c.red()},{c.green()},{c.blue()},{alpha}', 'outline_style': 'no'}))
    s.attemptMove(QgsLayoutPoint(x, y, MM)); s.attemptResize(QgsLayoutSize(w, h, MM)); lay.addLayoutItem(s); return s

def pic(path, x, y, w, h):
    p = QgsLayoutItemPicture(lay); p.setPicturePath(path); p.setResizeMode(QgsLayoutItemPicture.Zoom)
    p.attemptMove(QgsLayoutPoint(x, y, MM)); p.attemptResize(QgsLayoutSize(w, h, MM)); lay.addLayoutItem(p); return p

def fmt_int(n): return f'{int(n):,}'.replace(',', '.')
def fmt_pct(v): return f'{v:.1f}'.replace('.', ',') + ' %'

# encabezado
rect(18, 14, 6, 6, ACC)
label('ANÁLISIS ESPACIAL  ·  FOCOS DE CALOR VIIRS  ·  2020–2025', 28, 13.6, 300, 8, 14, ACC, F_BOLD)
label('El fuego en los humedales del Delta del Paraná', 18, 24, 370, 22, 44, TXT, F_TIT)
label('Densidad de focos de calor detectados por satélite en el valle aluvial del Paraná, de Santa Fe al Río de la Plata. '
      'Los humedales herbáceos concentran la mayor parte de las quemas.', 18, 50, 360, 18, 17, '#B8C7D6', F_REG)

# mapa principal
MX, MY, MW, MH = 30, 80, 238, 340
main = QgsLayoutItemMap(lay)
main.attemptMove(QgsLayoutPoint(MX, MY, MM)); main.attemptResize(QgsLayoutSize(MW, MH, MM))
main.setCrs(CRS)
main.setLayers([loc, hot, aoi, mask, hexl, rios, prov, wc_osc])
e = aoi.extent(); cx, cy = e.center().x(), e.center().y()
wkm = e.width() * 1.10; hkm = wkm * MH / MW
main.setExtent(QgsRectangle(cx - wkm / 2, cy - hkm / 2 + 6000, cx + wkm / 2, cy + hkm / 2 + 6000))
main.setBackgroundColor(QColor(BG)); main.setFrameEnabled(True); main.setFrameStrokeColor(QColor('#2A3B50')); main.setFrameStrokeWidth(QgsLayoutMeasurement(0.3, MM))
lay.addLayoutItem(main)
gr = QgsLayoutItemMapGrid('Grilla geográfica', main); main.grids().addGrid(gr)
gr.setCrs(QgsCoordinateReferenceSystem('EPSG:4326')); gr.setIntervalX(1.0); gr.setIntervalY(1.0)
gr.setStyle(QgsLayoutItemMapGrid.Solid)
ls = QgsLineSymbol.createSimple({'color': '143,163,184,60', 'width': '0.2'}); gr.setLineSymbol(ls)
gr.setAnnotationEnabled(True); gr.setAnnotationFormat(QgsLayoutItemMapGrid.DegreeMinute)
gr.setAnnotationTextFormat(tfmt(9, MUT, F_COND)); gr.setAnnotationPrecision(0)
for side in (QgsLayoutItemMapGrid.Top, QgsLayoutItemMapGrid.Right):
    gr.setAnnotationDisplay(QgsLayoutItemMapGrid.HideAll, side)
gr.setAnnotationDisplay(QgsLayoutItemMapGrid.LatitudeOnly, QgsLayoutItemMapGrid.Left)
gr.setAnnotationDisplay(QgsLayoutItemMapGrid.LongitudeOnly, QgsLayoutItemMapGrid.Bottom)
gr.setAnnotationPosition(QgsLayoutItemMapGrid.OutsideMapFrame, QgsLayoutItemMapGrid.Left)
gr.setAnnotationPosition(QgsLayoutItemMapGrid.OutsideMapFrame, QgsLayoutItemMapGrid.Bottom)
gr.setAnnotationDirection(QgsLayoutItemMapGrid.Vertical, QgsLayoutItemMapGrid.Left)
gr.setAnnotationFrameDistance(1.5)
main.updateBoundingRect()

# localizador
inset = QgsLayoutItemMap(lay)
IX, IY, IW, IH = MX + MW - 52, MY + 4, 48, 86
inset.attemptMove(QgsLayoutPoint(IX, IY, MM)); inset.attemptResize(QgsLayoutSize(IW, IH, MM))
inset.setCrs(CRS); inset.setLayers([pais])
tr = QgsCoordinateTransform(QgsCoordinateReferenceSystem('EPSG:4326'), CRS, prj)
ar = tr.transformBoundingBox(QgsRectangle(-73.8, -55.2, -53.4, -21.6))
acx, acy = ar.center().x(), ar.center().y(); ah = ar.height() * 1.02; aw = ah * IW / IH
inset.setExtent(QgsRectangle(acx - aw / 2, acy - ah / 2, acx + aw / 2, acy + ah / 2))
inset.setBackgroundColor(QColor(11, 22, 34, 235)); inset.setFrameEnabled(True); inset.setFrameStrokeColor(QColor('#3A4D63'))
lay.addLayoutItem(inset)
ov = QgsLayoutItemMapOverview('Área del mapa', inset); inset.overviews().addOverview(ov); ov.setLinkedMap(main)
ov.setFrameSymbol(QgsFillSymbol.createSimple({'color': '245,125,21,120', 'outline_color': ACC, 'outline_width': '0.4'}))

# leyenda de densidad
leg = QgsLayoutItemLegend(lay); leg.setTitle('Focos por hexágono (2020–2025)')
leg.setAutoUpdateModel(False); root = leg.model().rootGroup(); root.removeAllChildren()
root.addLayer(hexl); root.addLayer(hot); root.addLayer(aoi)
leg.setLinkedMap(main)
for st in (QgsLegendStyle.Title, QgsLegendStyle.SymbolLabel, QgsLegendStyle.Subgroup, QgsLegendStyle.Group):
    s = leg.rstyle(st); s.setTextFormat(tfmt(13 if st == QgsLegendStyle.Title else 10.5, TXT, F_BOLD if st == QgsLegendStyle.Title else F_REG))
leg.setSymbolWidth(7); leg.setSymbolHeight(4.5)
leg.setBackgroundColor(QColor(11, 22, 34, 225)); leg.setBackgroundEnabled(True)
leg.setFrameEnabled(False); leg.setBoxSpace(3.5)
leg.attemptMove(QgsLayoutPoint(MX + 4, MY + MH - 84, MM))
lay.addLayoutItem(leg)
for nl in root.findLayers():
    if nl.layer() == hexl:
        QgsLegendRenderer.setNodeLegendStyle(nl, QgsLegendStyle.Hidden)
leg.adjustBoxSize()

# escala y norte
sb = QgsLayoutItemScaleBar(lay); sb.setLinkedMap(main); sb.setStyle('Single Box')
sb.setUnits(QgsUnitTypes.DistanceKilometers); sb.setUnitLabel('km')
sb.setNumberOfSegments(3); sb.setNumberOfSegmentsLeft(0); sb.setUnitsPerSegment(20); sb.setHeight(2.2)
sb.setTextFormat(tfmt(9.5, TXT, F_REG))
try:
    sb.fillSymbol().setColor(QColor(TXT)); sb.alternateFillSymbol().setColor(QColor(BG))
    sb.lineSymbol().setColor(QColor(TXT))
except Exception: pass
sb.attemptMove(QgsLayoutPoint(MX + MW - 62, MY + MH - 16, MM)); lay.addLayoutItem(sb)
na = QgsLayoutItemPicture(lay)
for p in QgsApplication.svgPaths():
    c = os.path.join(p, 'arrows', 'NorthArrow_11.svg')
    if os.path.exists(c): na.setPicturePath(c); break
na.setSvgFillColor(QColor(TXT)); na.setSvgStrokeColor(QColor(TXT))
na.attemptMove(QgsLayoutPoint(MX + MW - 16, MY + MH - 34, MM)); na.attemptResize(QgsLayoutSize(10, 14, MM)); lay.addLayoutItem(na)

# columna derecha: cifras
CX0 = 282; CW = 100
def cifra(y, big, txt):
    label(big, CX0, y, CW, 16, 38, ACC, F_TIT)
    label(txt, CX0, y + 17, CW, 20, 12.5, '#C9D6E3', F_REG)
cifra(80, fmt_int(R['focos_aoi']), f"focos de calor detectados entre 2020 y 2025 en {fmt_int(R['aoi_km2'])} km² de valle aluvial.")
cifra(118, fmt_pct(R['pct_humedal_focos']), f"cayó sobre humedales herbáceos, que ocupan el {fmt_pct(R['pct_humedal_area'])} del área.")
cifra(156, fmt_pct(R['pct_focos_hot']), f"se concentra en puntos calientes estadísticos (Getis-Ord Gi*) que cubren el {fmt_pct(R['pct_area_hot'])} del área.")

# mapa chico de cobertura
label('COBERTURA DEL SUELO', CX0, 200, CW, 6, 12, ACC, F_BOLD)
small = QgsLayoutItemMap(lay)
small.attemptMove(QgsLayoutPoint(CX0, 208, MM)); small.attemptResize(QgsLayoutSize(CW, 104, MM))
small.setCrs(CRS); small.setLayers([aoi2, mask2, wc_col])
sw = e.width() * 1.06; sh = sw * 104 / CW
small.setExtent(QgsRectangle(cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2))
small.setBackgroundColor(QColor(BG)); lay.addLayoutItem(small)
ly = 316
items = [90, 30, 10, 80, 40, 50]
for i, v in enumerate(items):
    c, n = COL[v]
    xx = CX0 + (i % 2) * 50; yy = ly + (i // 2) * 7
    rect(xx, yy + 0.8, 4.5, 4.5, c)
    label(n, xx + 6.5, yy, 43, 6, 10.5, TXT, F_REG)

label('% DEL ÁREA Y % DE LOS FOCOS', CX0, 342, CW, 6, 12, ACC, F_BOLD)
pic(os.path.join(G, 'cobertura_vs_focos.svg'), CX0, 349, CW, 72)

# serie mensual
label('DETECCIONES MENSUALES EN EL ÁREA DE ESTUDIO', 18, 428, 300, 6, 12, ACC, F_BOLD)
pic(os.path.join(G, 'serie_mensual.svg'), 18, 434, 364, 52)

# pie
label('Fuentes: NASA FIRMS, VIIRS S-NPP 375 m (focos de vegetación, confianza nominal y alta) · ESA WorldCover 2021 v200 (10 m, remuestreado a 30 m por moda) · '
      'Área de estudio: ecorregión Paraná flooded savanna (Dinerstein et al., 2017) al sur de 31,6° S · Límites, localidades y ríos: IGN. '
      'Método: grilla hexagonal H3 res. 7 (≈5,2 km²) y Getis-Ord Gi* (vecindad k=2, corrección FDR de Benjamini-Hochberg, q < 0,05). '
      'Un foco de calor es una detección satelital, no un incendio individual. Proyección: POSGAR 2007 / Argentina faja 5 (EPSG:5347).',
      18, 488, 285, 12, 8.5, MUT, F_REG)
label('Fabricio Ezequiel Vera\nGeografía · FHUC-UNL · github.com/fabricioeze66', 305, 488, 77, 12, 9.5, TXT, F_BOLD, Qt.AlignRight)

prj.write(os.path.join(BASE, 'incendios_delta_parana.qgz'))
ex = QgsLayoutExporter(lay)
si = QgsLayoutExporter.ImageExportSettings(); si.dpi = 300
r1 = ex.exportToImage(os.path.join(OUT, 'mapa_fuego_humedales_delta_parana_300dpi.png'), si)
sp = QgsLayoutExporter.PdfExportSettings(); sp.dpi = 300; sp.rasterizeWholeImage = False
r2 = ex.exportToPdf(os.path.join(OUT, 'mapa_fuego_humedales_delta_parana.pdf'), sp)
si2 = QgsLayoutExporter.ImageExportSettings(); si2.dpi = 1080 / (400 / 25.4)
r3 = ex.exportToImage(os.path.join(OUT, 'mapa_instagram_1080x1350.png'), si2)
print('Exportado:', r1, r2, r3, '->', OUT)
