# -*- coding: utf-8 -*-
"""
Renderiza desde QGIS las capas cartográficas (sin textos) para el diseño final en Inkscape.
Correr en la consola de Python de QGIS DESPUÉS de 06_mapa_qgis.py (usa las capas de ese proyecto).
"""
import os, json
from qgis.core import QgsProject, QgsMapSettings, QgsMapRendererParallelJob, QgsRectangle
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QColor

BASE = r'C:\Users\pc\geopython\incendios-delta-parana'
OUT = os.path.join(BASE, 'salidas', 'capas'); os.makedirs(OUT, exist_ok=True)
prj = QgsProject.instance()
L = lambda n: prj.mapLayersByName(n)[0]
BG = QColor('#0E171C')

def render(capas, extent, w, h, nombre):
    ms = QgsMapSettings(); ms.setLayers(capas); ms.setDestinationCrs(prj.crs())
    ms.setOutputSize(QSize(w, h)); ms.setOutputDpi(300); ms.setBackgroundColor(BG)
    ms.setExtent(extent)
    job = QgsMapRendererParallelJob(ms); job.start(); job.waitForFinished()
    job.renderedImage().save(os.path.join(OUT, nombre), 'PNG')
    v = ms.visibleExtent()
    return {'xmin': v.xMinimum(), 'ymin': v.yMinimum(), 'xmax': v.xMaximum(), 'ymax': v.yMaximum(), 'w': w, 'h': h}

aoi = L('Área de estudio'); e = aoi.extent(); cx, cy = e.center().x(), e.center().y()
# mapa principal: 940 x 1280 px en el póster (x3)
W1, H1 = 940 * 3, 1280 * 3
wm = e.width() * 1.12; hm = wm * H1 / W1
E1 = QgsRectangle(cx - wm / 2, cy - hm / 2 + 4000, cx + wm / 2, cy + hm / 2 + 4000)
info = {'principal': render([L('Puntos calientes Gi* (95 %)'), L('Área de estudio'), L('Máscara fuera del área'),
                             L('Focos por hexágono H3 (res. 7)'), L('Ríos principales'), L('Provincias'), L('Cobertura (fondo oscuro)')],
                            E1, W1, H1, 'mapa_principal.png')}
# mapa de cobertura: 480 x 470 px (x3)
W2, H2 = 480 * 3, 470 * 3
ws = e.width() * 1.04; hs = ws * H2 / W2
E2 = QgsRectangle(cx - ws / 2, cy - hs / 2, cx + ws / 2, cy + hs / 2)
info['cobertura'] = render([L('Área de estudio (mapa chico)'), L('Máscara (mapa chico)'), L('Cobertura ESA WorldCover 2021')],
                           E2, W2, H2, 'mapa_cobertura.png')
json.dump(info, open(os.path.join(OUT, 'extensiones.json'), 'w'), indent=1)
print('Capas exportadas en', OUT, info)
