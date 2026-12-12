# Textos para publicar

## LinkedIn

🔥 El fuego en los humedales del Delta del Paraná (2020–2025)

Entre 2020 y 2025, los satélites detectaron 80.597 focos de calor en el valle aluvial del Paraná, de Santa Fe al Río de la Plata. Quise ver dónde se concentran y sobre qué tipo de cobertura caen.

Lo que encontré:
🔸 El 81,8 % de los focos cayó sobre humedales herbáceos, que ocupan el 63,9 % del área.
🔸 El 58 % de las detecciones se concentra en puntos calientes estadísticamente significativos, que cubren apenas el 22 % del área, sobre todo en las islas del Delta entre Rosario y San Pedro.
🔸 2020 fue el peor año: 34.519 detecciones, con un pico de 14.246 solo en agosto.

Cómo lo hice:
• Focos VIIRS 375 m (NASA FIRMS) y cobertura ESA WorldCover 10 m
• Agregación en grilla hexagonal H3 y análisis de puntos calientes Getis-Ord Gi* con corrección FDR
• Procesamiento en Python (GeoPandas, Rasterio, H3, SciPy)
• Cartografía armada por código con PyQGIS, en POSGAR 2007 / Argentina faja 5

Todo el flujo es reproducible con datos abiertos. El código y los datos están en GitHub: [link al repositorio]

#SIG #GIS #QGIS #Python #Teledetección #Humedales #DeltaDelParaná #Geografía #CienciaDeDatos #Cartografía

## Instagram

🔥 El fuego en los humedales del Delta del Paraná

80.597 focos de calor detectados por satélite entre 2020 y 2025, de Santa Fe al Río de la Plata.

📍 El 81,8 % cayó sobre humedales herbáceos.
📍 Más de la mitad se concentra en las islas entre Rosario y San Pedro.
📍 Agosto de 2020 fue el peor mes: 14.246 detecciones.

Datos: NASA FIRMS (VIIRS) · ESA WorldCover · IGN
Análisis: Python + QGIS · Getis-Ord Gi* sobre hexágonos H3

#mapas #cartografia #SIG #QGIS #humedales #deltadelparana #leydehumedales #santafe #rosario #geografia #medioambiente #teledeteccion
