"""Agua que el suelo puede guardar para las plantas, lista para irrigation_budget() de water_core.py.
  python agua_suelo.py SV-05 60        milímetros hasta 60 cm de raíz
Capacidad de campo: OpenLandMap. Punto de marchitez: ecuación de Saxton y Rawls (2006) con arena, arcilla y materia orgánica. Es una estimación de mapas mundiales, no un análisis de suelo."""
import csv,gzip,hashlib,io,json,os,sys
from urllib.request import urlopen
# Una sola copia de cada tabla, en su repositorio responsable. El catálogo de DeltaX-MRV dice dónde está y cuál es su SHA-256.
CATALOGO=os.environ.get('DELTAX_CATALOGO','https://raw.githubusercontent.com/CarlosVargasM/DeltaX-MRV/main/panama-dashboard-2027/consumo/catalogo.json')
def _baja(u):
    with urlopen(u,timeout=120) as r: return r.read()
def tabla(nombre,territorio=None):
    a=next((x for x in json.loads(_baja(CATALOGO))['archivos'] if x.get('tabla')==nombre),None)
    if a is None: raise KeyError(f'{nombre} no está en el catálogo')
    b=_baja(a['url'])
    if hashlib.sha256(b).hexdigest()!=a['sha256']: raise ValueError('SHA-256 distinto: '+a['url'])
    if a['ruta'].endswith('.gz'): b=gzip.decompress(b)
    return [{k:v or None for k,v in r.items()} for r in csv.DictReader(io.StringIO(b.decode())) if territorio in(None,r['territorio'])]
LIM={'0-5':(0,5),'5-15':(5,15),'15-30':(15,30),'30-60':(30,60),'60-100':(60,100),'100-200':(100,200)}
def marchitez_pct(arena,arcilla,carbono_g_kg):
    S,C,M=arena/100,arcilla/100,min(carbono_g_kg/10*1.724,8); t=-.024*S+.487*C+.006*M+.005*S*M-.013*C*M+.068*S*C+.031; return 100*(t+.14*t-.02)
def disponible_mm(territorio,raiz_cm=60):
    d={}
    for r in tabla('openlandmap_perfil',territorio): d.setdefault(r['profundidad_cm'],{})[r['variable']]=float(r['media'])
    if not d: raise SystemExit(f'{territorio}: sin perfil de suelo')
    return round(sum(max(0,min(raiz_cm,b)-a)*10*max(0,v['fc']-marchitez_pct(v['sand'],v['clay'],v['soc']))/100 for k,v in d.items() for a,b in[LIM[k]]),1)
if __name__=='__main__':
    if len(sys.argv) not in(2,3): raise SystemExit(__doc__)
    print(json.dumps(dict(territorio=sys.argv[1],raiz_cm=float(sys.argv[2]) if len(sys.argv)>2 else 60,agua_disponible_mm=disponible_mm(sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else 60),tipo='estimación')))
