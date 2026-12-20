"""Independent DeltaX screening inspired by Code for Earth TriHydrA (2026).
Daily numerical streamflow QC; flags are not a hydrological diagnosis.
"""
import argparse
import json
import math
from datetime import date, timedelta

def finite(x):
    return type(x) in (int, float) and math.isfinite(x)

def audit_daily(rows, jump_ratio=5.0, low_rain_mm=1.0):
    if not finite(jump_ratio) or jump_ratio <= 1 or not finite(low_rain_mm) or low_rain_mm < 0:
        raise ValueError("invalid screening thresholds")
    data = {}
    for r in rows:
        d = date.fromisoformat(r["date"])
        if d in data: raise ValueError("duplicate observation date")
        data[d] = r
    if not data: return []
    if (max(data)-min(data)).days >= 90: raise ValueError("maximum 90 days")
    result = []
    prev = None
    d = min(data)
    while d <= max(data):
        r = data.get(d,{})
        q, rain = r.get("flow_m3_s"),r.get("rain_mm")
        flags=[]
        valid = finite(q) and q >= 0
        if q is None: flags.append("missing_flow")
        elif not finite(q): flags.append("invalid_flow")
        elif q < 0: flags.append("negative_flow")
        if valid and prev is not None:
            high, low = max(q,prev), min(q,prev)
            if high > 0 and (low == 0 or high/low >= jump_ratio):
                flags.append("abrupt_change")
                if q > prev:
                    flags.append("rain_context_missing" if not finite(rain) or rain < 0 else
                        "rise_low_same_day_rain" if rain <= low_rain_mm else "rise_with_same_day_rain")
        result.append({"date":d.isoformat(),"flow_m3_s":q if valid else None,
            "rain_mm":rain if finite(rain) and rain >= 0 else None,"flags":flags,
            "assessment":"review" if flags else "no_rule_triggered"})
        prev=q if valid else None
        d+=timedelta(days=1)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",help="JSON list of daily observations, with date, flow_m3_s, optional rain_mm")
    a=p.parse_args()
    with open(a.input,encoding="utf-8") as f: rows=json.load(f)
    print(json.dumps({"method":"DeltaX preliminary QC, not TriHydrA upstream","results":audit_daily(rows)},allow_nan=False,indent=2))

if __name__=="__main__": main()
