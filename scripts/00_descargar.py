"""Descarga los datos crudos (todas fuentes abiertas, sin login).

- NASA FIRMS: resúmenes anuales por país, VIIRS S-NPP 375 m (2020-2025)
- ESA WorldCover 2021 v200: 4 tiles de 3x3 grados que cubren el Delta
- RESOLVE Ecoregions 2017 (Dinerstein et al.): se extrae 'Paraná flooded savanna'
- IGN (WFS): provincias, ríos y localidades
"""
import os, subprocess, zipfile, glob
import geopandas as gpd

C = 'datos/crudos'
for d in ['firms', 'worldcover', 'ign']:
    os.makedirs(f'{C}/{d}', exist_ok=True)

def bajar(url, dest):
    if not os.path.exists(dest):
        subprocess.run(['curl', '-sL', '-o', dest, url], check=True)
    return dest

# 1) FIRMS (un zip global por año, ~300 MB; se queda solo el CSV de Argentina)
for y in range(2020, 2026):
    z = bajar(f'https://firms.modaps.eosdis.nasa.gov/data/country/zips/viirs-snpp_{y}_all_countries.zip', f'{C}/firms/{y}.zip')
    with zipfile.ZipFile(z) as zf:
        for n in zf.namelist():
            if n.endswith('_Argentina.csv'):
                open(f'{C}/firms/{os.path.basename(n)}', 'wb').write(zf.read(n))
    os.remove(z)

# 2) WorldCover
for t in ['S33W063', 'S33W060', 'S36W063', 'S36W060']:
    bajar(f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{t}_Map.tif',
          f'{C}/worldcover/{t}.tif')

# 3) Ecorregiones
z = bajar('https://storage.googleapis.com/teow2016/Ecoregions2017.zip', f'{C}/Ecoregions2017.zip')
eco = gpd.read_file(f'zip://{z}')
eco[eco.ECO_NAME == 'Paraná flooded savanna'].to_file(f'{C}/eco_parana.gpkg')
os.remove(z)

# 4) IGN
B = ('https://wms.ign.gob.ar/geoserver/ows?service=WFS&version=2.0.0&request=GetFeature'
     '&outputFormat=application/json&srsName=EPSG:4326')
BBOX = '&bbox=-34.8,-61.6,-31.6,-57.8,urn:ogc:def:crs:EPSG::4326'
for capa in ['provincia', 'lineas_de_aguas_continentales_perenne', 'localidad_bahra']:
    bajar(f'{B}&typeNames=ign:{capa}{BBOX}', f'{C}/ign/{capa}.geojson')
bajar(f'{B}&typeNames=ign:provincia', f'{C}/ign/provincia_pais.geojson')
print('Descarga completa')
