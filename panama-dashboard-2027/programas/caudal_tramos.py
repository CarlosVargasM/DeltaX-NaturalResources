"""Cruza las cuencas de GEOGLOWS v2 con las parcelas de cada territorio y ordena los tramos por superficie compartida.
Entrada: modelo.npz, recorte del catálogo público de tramos (L=linkno, x, y, VPUCode, strmOrder, DSContArea) alrededor de los territorios. Uso: caudal_tramos.py <modelo.npz> -> fuentes/rio_tramos.json"""
import json,sys,fsspec,numpy as np,pyarrow as pa,pyarrow.compute as pc,pyarrow.parquet as pq,shapely
from pathlib import Path
R=Path(__file__).resolve().parents[1]; U='https://geoglows-v2.s3.us-west-2.amazonaws.com/hydrography/'; z=np.load(sys.argv[1]); G=json.loads((R/'fuentes/datos.json').read_text())['geometry']; N={}
for v in np.unique(z['VPUCode']):
    t=pq.ParquetFile(fsspec.open(f'{U}vpu={v}/catchments_{v}.parquet',block_size=2**24).open()).read(); t=t.filter(pc.is_in(t['linkno'],pa.array(z['L'][z['VPUCode']==v]))); N.update(zip(t['linkno'].to_pylist(),shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False))))
K=list(N); T=shapely.STRtree([N[k] for k in K]); M={int(a):i for i,a in enumerate(z['L'])}; o={}
for i,g in G.items():
    a,b,c,d=g['bounds']; m=max(c-a,d-b)/25000; u=shapely.union_all([shapely.Polygon([(a+x*m,d-y*m) for x,y in p[0]]).buffer(0) for p in g['rings']]); w={int(K[j]):N[K[j]].buffer(0).intersection(u).area for j in T.query(u)}; w={k:v for k,v in w.items() if v>0}; s=sum(w.values())
    o[i]={'cubre':round(s/u.area,3),'tramos':[[k,round(v/s,3),int(z['strmOrder'][M[k]]),round(float(z['DSContArea'][M[k]])/1e6,1),round(float(z['x'][M[k]]),4),round(float(z['y'][M[k]]),4)] for k,v in sorted(w.items(),key=lambda q:-q[1])]}
(R/'fuentes/rio_tramos.json').write_text(json.dumps(o,separators=(',',':'))); print(len(o),sum(bool(q['tramos']) for q in o.values()))
