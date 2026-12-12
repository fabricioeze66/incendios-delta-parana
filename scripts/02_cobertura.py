"""ESA WorldCover 2021 v200 (10 m) -> mosaico 30 m en POSGAR 2007 / Argentina 5 (moda)."""
import rasterio, numpy as np, glob
from rasterio.warp import reproject, Resampling, transform_bounds
from rasterio.transform import from_origin
from rasterio.windows import from_bounds
CRS='EPSG:5347'; RES=30
l,b,r,t=transform_bounds('EPSG:4326',CRS,-61.45,-34.85,-57.75,-31.05,densify_pts=50)
l,b=np.floor(l/RES)*RES,np.floor(b/RES)*RES; r,t=np.ceil(r/RES)*RES,np.ceil(t/RES)*RES
W,H=int((r-l)/RES),int((t-b)/RES); tr=from_origin(l,t,RES,RES)
print('grid',W,H)
dst=np.zeros((H,W),np.uint8)
for f in sorted(glob.glob('datos/crudos/worldcover/*.tif')):
    with rasterio.open(f) as src:
        # ventana del tile dentro del bbox geográfico (con margen), leída a 20 m (overview x2)
        win=from_bounds(-61.6,-35.0,-57.6,-30.9,src.transform).intersection(rasterio.windows.Window(0,0,src.width,src.height))
        oh,ow=int(win.height/2),int(win.width/2)
        a=src.read(1,window=win,out_shape=(oh,ow),resampling=Resampling.nearest)
        wt=src.window_transform(win)*rasterio.Affine.scale(win.width/ow,win.height/oh)
        tmp=np.zeros_like(dst)
        reproject(a,tmp,src_transform=wt,src_crs=src.crs,dst_transform=tr,dst_crs=CRS,resampling=Resampling.mode,src_nodata=0,dst_nodata=0)
        dst=np.where(tmp>0,tmp,dst); print(f,'ok')
prof=dict(driver='GTiff',width=W,height=H,count=1,dtype='uint8',crs=CRS,transform=tr,nodata=0,compress='deflate',tiled=True,blockxsize=512,blockysize=512)
with rasterio.open('datos/worldcover_30m_posgar5.tif','w',**prof) as d:
    d.write(dst,1)
    d.write_colormap(1,{10:(0,100,0,255),20:(255,187,34,255),30:(255,255,76,255),40:(240,150,255,255),50:(250,0,0,255),60:(180,180,180,255),70:(240,240,240,255),80:(0,100,200,255),90:(0,150,160,255),95:(0,207,117,255),100:(250,230,160,255)})
    d.build_overviews([2,4,8,16],Resampling.mode); d.update_tags(ns='rio_overview',resampling='mode')
u,c=np.unique(dst,return_counts=True); print(dict(zip(u.tolist(),c.tolist())))
