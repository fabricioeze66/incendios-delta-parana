"""Getis-Ord Gi* sobre grilla H3 (res 7) dentro del área de estudio, con corrección FDR."""
import geopandas as gpd, pandas as pd, numpy as np, h3
from shapely.geometry import Polygon, mapping
from scipy.stats import norm
aoi=gpd.read_file('datos/delta.gpkg',layer='aoi').to_crs(4326)
f=gpd.read_file('datos/delta.gpkg',layer='focos_viirs'); f=f[f.en_aoi==1].to_crs(4326)
geom=aoi.geometry.iloc[0]
polys=[geom] if geom.geom_type=='Polygon' else list(geom.geoms)
cells=set()
for p in polys:
    cells|=set(h3.geo_to_cells(h3.geo_to_h3shape(mapping(p)) if hasattr(h3,'geo_to_h3shape') else mapping(p),7))
cells=sorted(cells)
cnt=pd.Series([h3.latlng_to_cell(p.y,p.x,7) for p in f.geometry]).value_counts()
x=pd.Series(0.0,index=cells); x.update(cnt.reindex(cells).fillna(0))
n=len(x); xb=x.mean(); S=np.sqrt((x**2).mean()-xb**2)
idx={c:i for i,c in enumerate(cells)}; xv=x.values
z=np.zeros(n)
for i,c in enumerate(cells):
    nb=[idx[k] for k in h3.grid_disk(c,2) if k in idx]   # incluye la propia celda (Gi*)
    w=len(nb); sx=xv[nb].sum()
    z[i]=(sx-xb*w)/(S*np.sqrt((n*w-w**2)/(n-1)))
p=2*(1-norm.cdf(np.abs(z)))
# Benjamini-Hochberg
o=np.argsort(p); ranks=np.empty(n); ranks[o]=np.arange(1,n+1)
q=np.minimum.accumulate((p[o]*n/np.arange(1,n+1))[::-1])[::-1]; qv=np.empty(n); qv[o]=q
cls=np.where((z>0)&(qv<0.01),'Punto caliente 99%',np.where((z>0)&(qv<0.05),'Punto caliente 95%',
    np.where((z<0)&(qv<0.05),'Punto frío 95%','No significativo')))
g=gpd.GeoDataFrame({'h3':cells,'focos':xv.astype(int),'gi_z':z,'p':p,'q_fdr':qv,'clase_gi':cls},
    geometry=[Polygon([(lng,lat) for lat,lng in h3.cell_to_boundary(c)]) for c in cells],crs=4326).to_crs(5347)
g.to_file('datos/delta.gpkg',layer='getis_ord_gi',driver='GPKG')
print(n, pd.Series(cls).value_counts())
hot=g[g.clase_gi.str.startswith('Punto caliente')].dissolve()[['geometry']]
hot.to_file('datos/delta.gpkg',layer='hotspots_gi_disuelto',driver='GPKG')
print('area hot km2', hot.area.sum()/1e6, 'focos en hot', g[g.clase_gi.str.startswith('Punto caliente')].focos.sum(), 'de', int(xv.sum()))
# cifras para la composición
import json
h=g[g.clase_gi.str.startswith('Punto caliente')]
res=json.load(open('datos/resumen.json'))
res.update({'pct_focos_hot':float(100*h.focos.sum()/g.focos.sum()),'pct_area_hot':float(100*h.area.sum()/g.area.sum()),
            'celdas_hot':int(len(h)),'area_hot_km2':float(h.area.sum()/1e6)})
json.dump(res,open('datos/resumen.json','w'),indent=1,default=int,ensure_ascii=False)
