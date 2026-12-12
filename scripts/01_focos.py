"""Focos VIIRS 375 m (S-NPP, NASA FIRMS) 2020-2025 en el Delta del Paraná."""
import pandas as pd, geopandas as gpd, glob
from shapely.geometry import box
CRS='EPSG:5347'  # POSGAR 2007 / Argentina 5
BBOX=(-61.45,-34.85,-57.75,-31.05)
eco=gpd.read_file('datos/crudos/eco_parana.gpkg')
eco=eco[eco.ECO_NAME=='Paraná flooded savanna'].to_crs(4326)
aoi=gpd.clip(eco, box(-61.2,-34.6,-57.9,-31.60)).dissolve()[['geometry']]
aoi['nombre']='Valle aluvial y Delta del Paraná (Santa Fe – Río de la Plata)'
aoi=aoi.to_crs(CRS); aoi['area_km2']=aoi.area/1e6
aoi.to_file('datos/delta.gpkg',layer='aoi',driver='GPKG')
print('AOI km2',aoi.area_km2.iloc[0])
df=pd.concat([pd.read_csv(f) for f in sorted(glob.glob('datos/crudos/firms/*.csv'))])
df=df[(df.longitude.between(BBOX[0],BBOX[2]))&(df.latitude.between(BBOX[1],BBOX[3]))]
df=df[(df.type==0)&(df.confidence.isin(['n','h']))]
df['fecha']=pd.to_datetime(df.acq_date); df['anio']=df.fecha.dt.year; df['mes']=df.fecha.dt.month
g=gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(df.longitude,df.latitude),crs=4326).to_crs(CRS)
g['en_aoi']=g.within(aoi.geometry.iloc[0])
g=g[['acq_date','acq_time','anio','mes','frp','confidence','daynight','bright_ti4','en_aoi','geometry']]
g.to_file('datos/delta.gpkg',layer='focos_viirs',driver='GPKG')
print('focos extent',len(g),'en aoi',g.en_aoi.sum())
print(g[g.en_aoi].groupby('anio').size())
