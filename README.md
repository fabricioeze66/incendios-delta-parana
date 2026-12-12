# El fuego en los humedales del Delta del Paraná (2020–2025)

Análisis espacial de los **focos de calor satelitales VIIRS** en el valle aluvial y Delta del Paraná, de Santa Fe al Río de la Plata, cruzados con la **cobertura del suelo ESA WorldCover** y evaluados con **estadística espacial local (Getis-Ord Gi\*)**.

[![Mapa: el fuego en los humedales del Delta del Paraná](salidas/mapa_vista_previa.jpg)](salidas/poster_3200x4000.png)

## Resultados principales

| Indicador | Valor |
|---|---|
| Focos de calor detectados en el área de estudio (2020–2025) | **80.597** |
| Superficie del área de estudio | 16.673 km² |
| Focos sobre humedales herbáceos | **81,8 %** (la clase ocupa el 63,9 % del área) |
| Focos dentro de puntos calientes Gi\* (FDR q < 0,05) | **58,4 %**, en el 21,9 % del área |
| Año con más detecciones | 2020: 34.519 (pico en agosto: 14.246) |

Detecciones por año: 2020: 34.519 · 2021: 12.817 · 2022: 20.085 · 2023: 9.466 · 2024: 1.381 · 2025: 2.329.

El **índice de selectividad** (% de focos / % de área) es 1,28 para el humedal herbáceo, frente a 0,71 en pastizales, 0,52 en bosques y 0,03 en cultivos: el fuego se concentra en los humedales más de lo que su superficie haría esperar ([tabla completa](datos/cobertura_vs_focos.csv)).

## Datos

| Fuente | Uso |
|---|---|
| [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/) – VIIRS S-NPP 375 m, archivo estándar 2020–2025 | Focos de calor (tipo 0 = vegetación; confianza nominal y alta) |
| [ESA WorldCover 2021 v200](https://esa-worldcover.org/) (10 m) | Cobertura del suelo, remuestreada a 30 m por moda |
| [RESOLVE Ecoregions 2017](https://ecoregions.appspot.com/) (Dinerstein et al., 2017) | Área de estudio: *Paraná flooded savanna* al sur de 31,6° S |
| [IGN – WFS](https://www.ign.gob.ar/) | Provincias, ríos y localidades |

Todos los datos son abiertos y se descargan sin registro con `scripts/00_descargar.py`.

## Método

1. **Filtrado de focos**: VIIRS tipo 0 (incendio de vegetación presunto), confianza nominal y alta, dentro del área de estudio.
2. **Cobertura por foco**: muestreo de WorldCover en cada detección y comparación con la composición del área (índice de selectividad).
3. **Agregación hexagonal**: grilla [H3](https://h3geo.org/) de Uber, resolución 7 (≈5,2 km² por celda).
4. **Puntos calientes**: Getis-Ord Gi\* sobre la grilla completa del área (celdas con y sin focos), vecindad de anillo k = 2, con corrección por comparaciones múltiples de Benjamini-Hochberg (FDR).
5. **Cartografía**: capas simbolizadas y renderizadas con PyQGIS (QGIS 3.38) en POSGAR 2007 / Argentina faja 5 (EPSG:5347).
6. **Diseño final**: póster SVG armado por código y terminado en Inkscape (textos en trazos, gráficos vectoriales, localizador y escala calculados desde la extensión del mapa).

> Un foco de calor es una detección satelital de un píxel de 375 m con anomalía térmica, no un incendio individual: un mismo incendio puede generar muchas detecciones en días sucesivos.

## Cómo reproducirlo

```bash
pip install -r requirements.txt
python scripts/00_descargar.py   # ~2 GB de descarga, se conservan ~400 MB
python scripts/01_focos.py
python scripts/02_cobertura.py
python scripts/01b_base.py
python scripts/03_analisis.py
python scripts/04_getis.py
python scripts/05_graficos.py
```

Después, en la consola de Python de QGIS (cambiar `BASE` por la carpeta del repositorio):

```python
exec(open(r'scripts/06_mapa_qgis.py', encoding='utf-8').read())
```

Genera `incendios_delta_parana.qgz` y una lámina de QGIS (PNG 300 dpi y PDF). Para el póster final:

```python
exec(open(r'scripts/07_capas_para_inkscape.py', encoding='utf-8').read())   # en QGIS: exporta las capas
```
```bash
python scripts/08_poster_inkscape.py   # arma diseno/mapa_fuego_humedales_delta_parana.svg
inkscape diseno/mapa_fuego_humedales_delta_parana.svg --export-type=png --export-width=3200 --export-filename=salidas/poster_3200x4000.png
```

## Estructura

```
datos/      capas procesadas (GeoPackage, GeoTIFF) y tablas de resultados
scripts/    00–05 y 08 en Python (GeoPandas, Rasterio, H3, SciPy, fontTools) · 06–07 en PyQGIS
diseno/     póster SVG para Inkscape
graficos/   gráficos de la composición (SVG)
salidas/    póster final (PNG 3200×4000, 1080×1350, PDF), lámina de QGIS y capas renderizadas
fuentes/    Fira Sans (SIL Open Font License)
```

## Autor

**Fabricio Ezequiel Vera** — Estudiante de la Licenciatura y el Profesorado en Geografía (FHUC-UNL, Santa Fe, Argentina).

Licencia del código: MIT. Los datos conservan las condiciones de sus fuentes: FIRMS (datos abiertos de la NASA, sin restricciones de uso), ESA WorldCover y RESOLVE Ecoregions (CC BY 4.0), IGN (con atribución).
