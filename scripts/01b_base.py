"""Capas de base para la cartografía: provincias, ríos, localidades, máscara fuera del área de estudio."""
import os
os.environ['OGR_GEOJSON_MAX_OBJ_SIZE'] = '0'
import geopandas as gpd
from shapely.geometry import box
CRS = 5347
I = 'datos/crudos/ign'
p = gpd.read_file(f'{I}/provincia_pais.geojson').to_crs(4326)
p = gpd.clip(p, box(-74.5, -56.0, -53.0, -21.0))   # continente + Tierra del Fuego (sin sector antártico)
p['geometry'] = p.simplify(0.01)
p = p.to_crs(CRS)
p[['nam', 'geometry']].to_file('datos/base.gpkg', layer='provincias_pais', driver='GPKG')
gpd.read_file(f'{I}/provincia.geojson').to_crs(CRS)[['nam', 'geometry']].to_file('datos/base.gpkg', layer='provincias', driver='GPKG')
r = gpd.read_file(f'{I}/lineas_de_aguas_continentales_perenne.geojson').to_crs(CRS)
r[['fna', 'gna', 'nam', 'geometry']].to_file('datos/base.gpkg', layer='rios', driver='GPKG')
l = gpd.read_file(f'{I}/localidad_bahra.geojson').to_crs(CRS)
nombres = ['Santa Fe', 'Paraná', 'Rosario', 'Victoria', 'San Nicolás de los Arroyos', 'Zárate', 'Campana', 'Diamante',
           'San Pedro', 'Baradero', 'Villa Constitución', 'Gualeguay', 'San Lorenzo', 'Coronda', 'Tigre', 'Ramallo']
s = l[l.fna.isin(nombres)].copy()
s['nombre'] = s.fna.replace({'San Nicolás de los Arroyos': 'San Nicolás'})
s['jerarquia'] = s.nombre.apply(lambda n: 1 if n in ('Santa Fe', 'Paraná', 'Rosario') else 2)
s['geometry'] = s.geometry.apply(lambda g: g.geoms[0] if g.geom_type == 'MultiPoint' else g)
s[['nombre', 'jerarquia', 'nom_pcia', 'geometry']].to_file('datos/base.gpkg', layer='localidades', driver='GPKG')
aoi = gpd.read_file('datos/delta.gpkg', layer='aoi')
b = aoi.total_bounds
ext = box(b[0] - 2e5, b[1] - 2e5, b[2] + 2e5, b[3] + 2e5)
gpd.GeoDataFrame(geometry=[ext.difference(aoi.geometry.iloc[0])], crs=aoi.crs).to_file('datos/delta.gpkg', layer='mascara_fuera_aoi', driver='GPKG')
print('Base lista')
