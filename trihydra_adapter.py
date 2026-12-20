"""Optional, upstream TriHydrA 0.5.2 Layer 1 for numerical daily flow.
Pinned upstream commit: 5742ea09bdc457c51930a01e674a2cfec7be9382 (Apache-2.0).
Only quality screening; Layer 2/3 need longer reference series and network context.
"""
import argparse
import json
import math
from datetime import date
from importlib.metadata import version

def prepare_daily(rows):
    if not rows: raise ValueError("no observations")
    observations={}
    for row in rows:
        d=date.fromisoformat(row["date"])
        if d in observations: raise ValueError("duplicate dates")
        q=row.get("flow_m3_s")
        if q is not None and (type(q) not in (float,int) or not math.isfinite(q)):
            raise ValueError("non-numeric flow; use null for missing")
        observations[d]=q
    if (max(observations)-min(observations)).days >= 90:
        raise ValueError("maximum 90 calendar days")
    return observations

def run(rows, station_id):
    if not isinstance(station_id,str) or not station_id.strip(): raise ValueError("station ID required")
    observations=prepare_daily(rows)
    if version("trihydra")!="0.5.2":raise RuntimeError("TriHydrA version not validated")
    import pandas as pd
    from trihydra import run_trihydra
    series=pd.Series({pd.Timestamp(d):q for d,q in observations.items()},dtype=float).sort_index()
    # Keep negative readings for detection by upstream QC; no imputation.
    series=series.reindex(pd.date_range(series.index.min(),series.index.max(),freq="D"))
    result=run_trihydra(series,station_id=station_id,unit="m3/s",config={"run":{"layers":{"run_layer1":True,"run_layer2":False,"run_layer3":False,"run_comparison":False}}})
    return {"station_id":station_id,"method":"TriHydrA upstream 0.5.2 / Layer 1","days":len(series),
            "nonmissing":int(series.notna().sum()),"summary":json.loads(result.summary.to_json(orient="records")),"status":"screening_not_diagnosis"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("--station-id",required=True)
    a=p.parse_args()
    with open(a.input,encoding="utf-8") as f:rows=json.load(f)
    print(json.dumps(run(rows,a.station_id),indent=2,allow_nan=False))
if __name__=="__main__":main()
