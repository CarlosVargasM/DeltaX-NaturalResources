"""Caudal diario simulado (GEOGLOWS v2, CC BY 4.0, archivo público en AWS) del tramo cuya cuenca cubre más superficie de las parcelas de cada territorio.
No son aforos: es un modelo mundial alimentado con ERA5. Entrada: fuentes/rio_tramos.json (cruce de cuencas y parcelas, modelos/caudal_tramos.py). Uso: caudal_geoglows.py -> fuentes/caudal.json"""
import json,requests,numpy as np
from datetime import date,timedelta
from pathlib import Path
from numcodecs import Blosc
from concurrent.futures import ThreadPoolExecutor
R=Path(__file__).resolve().parents[1]; U='https://geoglows-v2.s3.us-west-2.amazonaws.com/retrospective/'; S=requests.Session(); T=json.loads((R/'fuentes/rio_tramos.json').read_text())
def g(p): r=S.get(U+p,timeout=100); r.raise_for_status(); return r
z=g('daily.zarr/.zmetadata').json()['metadata']; nt,nr=z['Q/.zarray']['shape']; ct,cr=z['Q/.zarray']['chunks']; tr=lambda p,t:np.frombuffer(Blosc().decode(g(p).content),t)
n=z['river_id/.zarray']['chunks'][0]
with ThreadPoolExecutor(8) as e: ids=np.concatenate(list(e.map(lambda k:tr(f'daily.zarr/river_id/{k}','<i4'),range(-(-nr//n)))))[:nr]
ti=np.concatenate([tr(f'daily.zarr/time/{k}','<f8') for k in range(-(-nt//ct))])[:nt]; d=[date(1940,1,1)+timedelta(seconds=float(s)) for s in(ti[0],ti[-1])]; assert (d[1]-d[0]).days==nt-1
L=sorted({v['tramos'][0][0] for v in T.values() if v['tramos']}); pos={int(l):int(np.where(ids==l)[0][0]) for l in L}; a=(date(2020,1,1)-d[0]).days
def q(l):
    j=pos[l]; s=np.concatenate([tr(f'daily.zarr/Q/{k}.{j//cr}','<f4').reshape(ct,cr)[:,j%cr] for k in range(-(-nt//ct))])[:nt]; h=s[(date(1991,1,1)-d[0]).days:(date(2021,1,1)-d[0]).days]; m=np.array([(date(1991,1,1)+timedelta(i)).month for i in range(len(h))])
    return l,[None if not np.isfinite(v) else float(f'{v:.3g}') for v in s[a:]],[float(f'{np.nanmean(h[m==k]):.3g}') for k in range(1,13)],[float(f'{np.nanpercentile(h,p):.3g}') for p in(5,50,95)]
with ThreadPoolExecutor(3) as e: Q=list(e.map(q,L))
o={'d0':'2020-01-01','hasta':d[1].isoformat(),'unidad':'m3/s, media diaria','fuente':'GEOGLOWS v2, simulado','licencia':'CC BY 4.0','r':{str(l):{'q':s,'m':m,'p':p} for l,s,m,p in Q},'t':{i:(v['tramos'][0] if v['tramos'] else None) for i,v in T.items()}}
(R/'fuentes/caudal.json').write_text(json.dumps(o,separators=(',',':'))); print(len(L),d,len(Q[0][1]),{l:(p,sum(v is None for v in s)) for l,s,m,p in Q})
