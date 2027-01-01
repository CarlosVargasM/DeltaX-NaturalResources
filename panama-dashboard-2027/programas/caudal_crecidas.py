"""Crecidas simuladas del río de cada territorio: caudal de retorno (2 a 100 años) y máximo anual desde 2020. GEOGLOWS v2, CC BY-NC-SA 4.0: uso no comercial, con atribución y misma licencia.
Uso: caudal_crecidas.py -> fuentes/caudal_crecidas.json"""
import json,requests,numpy as np
from datetime import date,timedelta
from pathlib import Path
from numcodecs import Blosc
from concurrent.futures import ThreadPoolExecutor
R=Path(__file__).resolve().parents[1]; U='https://geoglows-v2.s3.us-west-2.amazonaws.com/retrospective/'; S=requests.Session(); L=sorted(map(int,json.loads((R/'fuentes/caudal.json').read_text())['r']))
def g(p): r=S.get(U+p,timeout=100); r.raise_for_status(); return r
def abre(z):
    m=g(z+'/.zmetadata').json()['metadata']; rid=m['river_id/.zarray']; n,c=rid['shape'][0],rid['chunks'][0]
    with ThreadPoolExecutor(6) as e: ids=np.concatenate(list(e.map(lambda k:np.frombuffer(Blosc().decode(g(f'{z}/river_id/{k}').content),rid['dtype']),range(-(-n//c)))))[:n]
    return m,{l:int(np.where(ids==l)[0][0]) for l in L}
def col(z,m,v,pos):
    a=m[v+'/.zarray']; (n0,_),(c0,c1)=a['shape'],a['chunks']; f=lambda l:(l,np.concatenate([np.frombuffer(Blosc().decode(g(f'{z}/{v}/{k}.{pos[l]//c1}').content),a['dtype']).reshape(c0,c1,order=a['order'])[:,pos[l]%c1] for k in range(-(-n0//c0))])[:n0])
    with ThreadPoolExecutor(6) as e: return dict(e.map(f,L))
m,p=abre('return-periods.zarr'); a=m['return_period/.zarray']; rp=np.frombuffer(Blosc().decode(g('return-periods.zarr/return_period/0').content),a['dtype'])[:a['shape'][0]].tolist(); G=col('return-periods.zarr',m,'gumbel',p)
m2,p2=abre('maximums.zarr'); a=m2['time/.zarray']; t=[(date(1940,1,1)+timedelta(int(x))).year for x in np.frombuffer(Blosc().decode(g('maximums.zarr/time/0').content),a['dtype'])[:a['shape'][0]]]; V='daily' if 'daily/.zarray' in m2 else 'hourly'; X=col('maximums.zarr',m2,V,p2)
f=lambda v:None if not np.isfinite(v) else float(f'{v:.3g}'); o={'periodos':[int(x) for x in rp],'anos':t,'serie':V,'licencia':'CC BY-NC-SA 4.0','atribucion':m['.zattrs']['author']+', GEOGLOWS; ERA5, ECMWF','r':{str(l):{'rp':[f(v) for v in G[l]],'max':[f(v) for v in X[l]]} for l in L}}
(R/'fuentes/caudal_crecidas.json').write_text(json.dumps(o,separators=(',',':'))); print(o['periodos'],t[0],t[-1],V,{l:(q['rp'],q['max'][-5:]) for l,q in list(o['r'].items())[:4]})
