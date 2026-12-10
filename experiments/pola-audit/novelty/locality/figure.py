"""Render the two possible longitudes against Natural Earth's regional land outlines."""
from pathlib import Path
import gzip
import json
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from check import replay

base=Path(__file__).resolve().parent
rows=replay()['endpoints']
fig,ax=plt.subplots(figsize=(8.3,4.35),layout='constrained')
ax.set_facecolor('#ebf4f7')
for g in json.loads(gzip.decompress((base/'sources/region.json.gz').read_bytes())):
    x,y=zip(*g['rings'][0])
    ax.fill(x,y,facecolor='#eeebe3',edgecolor='#aba89c',linewidth=.6,zorder=1)
ax.set(xlim=(-6.3,5.55),ylim=(34.3,39.3),aspect=1/math.cos(math.radians(36.5)))
ax.text(-4.6,37.8,'SPAIN',color='#777569',fontsize=10)
ax.text(-5.1,34.7,'MOROCCO',color='#777569',fontsize=9)
ax.text(1.1,35.1,'ALGERIA',color='#777569',fontsize=10)
a,b=rows['west-start'],rows['east-start']
ax.plot([a['longitude'],b['longitude']],[a['latitude'],b['latitude']],ls='--',color='#586269',lw=1,zorder=3)
for r,color in [(a,'#006d69'),(b,'#ac3d27')]:
    ax.scatter(r['longitude'],r['latitude'],s=70,c=color,edgecolor='white',linewidth=1.3,zorder=4)
ax.annotate('Same trawl, west longitude\nAlgarrobo Bank',xy=(a['longitude'],a['latitude']),xytext=(-3.58,37.05),ha='left',fontsize=10,color='#075652',arrowprops=dict(arrowstyle='-',color='#075652'))
ax.annotate('Printed east longitude\nInland Algeria',xy=(b['longitude'],b['latitude']),xytext=(3.96,37.5),ha='center',fontsize=10,color='#8e3528',arrowprops=dict(arrowstyle='-',color='#8e3528'))
ax.text(0.,36.56,'712 km',ha='center',fontsize=10,color='#3e494d')
ax.set_title('One trawl, two published longitudes',loc='left',fontsize=17,pad=12,color='#1d292c')
ax.set_xticks([-6,-4,-2,0,2,4]);ax.set_yticks([35,37,39])
ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{abs(v):g}°'+('W' if v<0 else 'E' if v>0 else '')))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}°N'))
ax.tick_params(length=0,pad=4,labelsize=8,labelcolor='#606765')
for spine in ax.spines.values():spine.set_edgecolor('#b8c2bd')
fig.savefig(base/'haul-bt04.png',dpi=170,pad_inches=.09)
