"""Cobertura por foco, índice de selectividad, hexágonos H3 y serie mensual."""
import geopandas as gpd, pandas as pd, numpy as np, rasterio, h3, json
from rasterio.features import geometry_mask
from shapely.geometry import Polygon
CLASES={10:'Bosque',20:'Arbustal',30:'Pastizal',40:'Cultivos',50:'Urbano',60:'Suelo desnudo',80:'Agua',90:'Humedal herbáceo',95:'Manglar',100:'Musgos y líquenes'}
aoi=gpd.read_file('datos/delta.gpkg',layer='aoi'); f=gpd.read_file('datos/delta.gpkg',layer='focos_viirs')
with rasterio.open('datos/worldcover_30m_posgar5.tif') as r:
    a=r.read(1); tr=r.transform
    xy=[(p.x,p.y) for p in f.geometry]
    f['clase']=[v[0] for v in r.sample(xy)]
    m=~geometry_mask(aoi.geometry,a.shape,tr)
u,c=np.unique(a[m&(a>0)],return_counts=True)
area=pd.Series(c,index=u)*900/1e6
fa=f[f.en_aoi]
cnt=fa.clase.value_counts()
t=pd.DataFrame({'area_km2':area,'focos':cnt}).fillna(0)
t=t[t.index>0]; t['clase']=[CLASES.get(i,str(i)) for i in t.index]
t['pct_area']=100*t.area_km2/t.area_km2.sum(); t['pct_focos']=100*t.focos/t.focos.sum()
t['selectividad']=t.pct_focos/t.pct_area
t=t.sort_values('focos',ascending=False); print(t.round(2))
t.round(3).to_csv('datos/cobertura_vs_focos.csv',index_label='codigo')
f.to_file('datos/delta.gpkg',layer='focos_viirs',driver='GPKG')
# hexágonos H3 res 7
f4=f.to_crs(4326)
f4['h3']=[h3.latlng_to_cell(p.y,p.x,7) for p in f4.geometry]
agg=f4.groupby('h3').agg(focos=('frp','size'),frp_total=('frp','sum'),focos_2020=('anio',lambda s:(s==2020).sum())).reset_index()
agg['geometry']=[Polygon([(lng,lat) for lat,lng in h3.cell_to_boundary(c)]) for c in agg.h3]
hx=gpd.GeoDataFrame(agg,geometry='geometry',crs=4326).to_crs(5347)
hx['area_km2']=hx.area/1e6; hx['dens_km2']=hx.focos/hx.area_km2
hx.to_file('datos/delta.gpkg',layer='hex_h3_r7',driver='GPKG')
print('hex',len(hx),hx.focos.describe())
# serie mensual
s=fa.groupby(['anio','mes']).size().rename('focos').reset_index(); s.to_csv('datos/serie_mensual.csv',index=False)
res={'focos_aoi':int(len(fa)),'por_anio':fa.groupby('anio').size().to_dict(),'aoi_km2':float(aoi.area.iloc[0]/1e6),
     'mes_max':s.loc[s.focos.idxmax()].to_dict(),'pct_humedal_area':float(t.loc[90,'pct_area']),'pct_humedal_focos':float(t.loc[90,'pct_focos'])}
json.dump(res,open('datos/resumen.json','w'),indent=1,default=int); print(res)
