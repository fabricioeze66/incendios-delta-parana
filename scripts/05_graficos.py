"""Gráficos del mapa (SVG con texto en trazos, tema oscuro)."""
import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
for f in ['FiraSans-Regular','FiraSans-Medium','FiraSans-SemiBold','FiraSans-Bold','FiraSansCondensed-Regular','FiraSansCondensed-Medium','FiraSansCondensed-SemiBold']:
    fm.fontManager.addfont(f'fuentes/{f}.ttf')
plt.rcParams.update({'font.family':'Fira Sans Condensed','svg.fonttype':'path','axes.edgecolor':'#3A4A5C','text.color':'#E6EDF3',
    'axes.labelcolor':'#AFC0D2','xtick.color':'#AFC0D2','ytick.color':'#AFC0D2','font.size':11})
BG='#0B1622'; MUT='#8FA3B8'; TXT='#E6EDF3'
MESES='EFMAMJJASOND'
# --- A: serie mensual
s=pd.read_csv('datos/serie_mensual.csv')
idx=pd.MultiIndex.from_product([range(2020,2026),range(1,13)],names=['anio','mes'])
s=s.set_index(['anio','mes']).reindex(idx,fill_value=0).reset_index()
cm=matplotlib.colormaps['inferno']
v=s.focos.values; norm=np.sqrt(v/v.max())
fig,ax=plt.subplots(figsize=(15.8,2.35),dpi=100); fig.patch.set_alpha(0); ax.set_facecolor('none')
x=np.arange(len(s))
ax.bar(x,v,width=0.82,color=[cm(0.25+0.72*n) for n in norm])
for sp in ['top','right','left']: ax.spines[sp].set_visible(False)
ax.set_xlim(-0.8,len(s)-0.2); ax.set_ylim(0,v.max()*1.22)
ax.set_xticks(x); ax.set_xticklabels([MESES[m-1] for m in s.mes],fontsize=8.5,color=MUT)
ax.tick_params(axis='x',length=0,pad=3); ax.yaxis.grid(True,color='#24354A',lw=0.8); ax.set_axisbelow(True)
ax.set_yticks([0,5000,10000,15000]); ax.set_yticklabels(['0','5.000','10.000','15.000'],fontsize=9.5)
tot=s.groupby('anio').focos.sum()
for i,a in enumerate(range(2020,2026)):
    ax.text(i*12+5.5,-0.2*v.max(),str(a),ha='center',va='top',fontsize=13,fontweight='semibold',color=TXT,transform=ax.transData)
    ax.text(i*12+5.5,v.max()*1.17,f'{tot[a]:,}'.replace(',','.')+' focos',ha='center',va='top',fontsize=11,color=MUT)
    if i>0: ax.axvline(i*12-0.5,color='#2A3B50',lw=1)
im=int(np.argmax(v))
ax.annotate(f'Agosto 2020: {v[im]:,}'.replace(',','.')+' detecciones',xy=(im,v[im]),xytext=(im+1.6,v[im]*0.93),fontsize=12,color='#FCA50A',
            arrowprops=dict(arrowstyle='-',color='#FCA50A',lw=1))
fig.subplots_adjust(left=0.045,right=0.995,top=0.96,bottom=0.27)
fig.savefig('graficos/serie_mensual.svg',transparent=True); fig.savefig('graficos/serie_mensual.png',dpi=150,facecolor=BG)
# --- B: cobertura vs focos
t=pd.read_csv('datos/cobertura_vs_focos.csv').sort_values('pct_area',ascending=False)
t=t[t.codigo.isin([90,30,10,80,40])]
orden=[90,30,10,80,40]; t=t.set_index('codigo').loc[orden].reset_index()
fig,ax=plt.subplots(figsize=(5.0,3.6),dpi=100); fig.patch.set_alpha(0); ax.set_facecolor('none')
y=np.arange(len(t))[::-1]; h=0.36
ax.barh(y+h/2,t.pct_area,height=h,color='#4A6178',label='% del área')
ax.barh(y-h/2,t.pct_focos,height=h,color='#F57D15',label='% de los focos')
for yi,(a,fo,sel) in zip(y,t[['pct_area','pct_focos','selectividad']].values):
    ax.text(a+1,yi+h/2,f'{a:.1f}%'.replace('.',','),va='center',fontsize=9.5,color=MUT)
    ax.text(fo+1,yi-h/2,(f'{fo:.1f}%'.replace('.',',') if fo>=0.1 else '<0,1%'),va='center',fontsize=9.5,color='#FFB347')
ax.set_yticks(y); ax.set_yticklabels(t.clase,fontsize=11.5,color=TXT)
for sp in ['top','right','bottom']: ax.spines[sp].set_visible(False)
ax.set_xticks([]); ax.set_xlim(0,100); ax.tick_params(axis='y',length=0)
ax.legend(loc='lower right',frameon=False,fontsize=10,labelcolor=TXT)
fig.subplots_adjust(left=0.29,right=0.98,top=0.98,bottom=0.03)
fig.savefig('graficos/cobertura_vs_focos.svg',transparent=True); fig.savefig('graficos/cobertura_vs_focos.png',dpi=150,facecolor=BG)
print(t)
