"""Independent ordinal water-level/model-flow comparison inspired by CW4Floods.
No upstream code or images, no inference of discharge from water-level class.
"""
from datetime import date,timedelta
from math import isfinite
import json


def compare_direction(rows):
    days=[date.fromisoformat(r["date"]) for r in rows]
    if days!=sorted(set(days)) or (days and (days[-1]-days[0]).days>=90):
        raise ValueError("unique ordered days, maximum 90 calendar days")
    def valid(r):
        c,f=r.get("ordinal_class"),r.get("model_flow_m3_s")
        return (type(c) is int and 0<=c<=5 and type(f) in (int,float)
                and isfinite(f) and f>=0)
    res={"adjacent_pairs":0,"agree":0,"disagree":0,"ties":0,"unavailable":0}
    for i in range(1,len(rows)):
        a,b=rows[i-1:i+1]
        res["adjacent_pairs"]+=1
        if days[i]-days[i-1]!=timedelta(days=1) or not (valid(a) and valid(b)):
            res["unavailable"]+=1
            continue
        dc=b["ordinal_class"]-a["ordinal_class"]
        df=b["model_flow_m3_s"]-a["model_flow_m3_s"]
        if dc==0 or df==0:
            res["ties"]+=1
        elif dc*df>0:
            res["agree"]+=1
        else:
            res["disagree"]+=1
    n=res["agree"]+res["disagree"]
    res["evaluable_non_tied"]=n
    res["direction_agreement"]=res["agree"]/n if n else None
    res["no_absolute_flow_inferred"]=True
    return res


def run():
    vals=[(2,10),(3,12),(2,11),(2,14),(3,13),(None,None),(4,20),(3,15)]
    rows=[{"date":f"2026-12-{i:02d}","ordinal_class":c,"model_flow_m3_s":f}
          for i,(c,f) in enumerate(vals,1)]
    result=compare_direction(rows)
    assert result["agree"]==3 and result["disagree"]==1 and result["ties"]==1
    assert result["unavailable"]==2 and result["direction_agreement"]==.75
    assert compare_direction([])["direction_agreement"] is None
    assert compare_direction([rows[0],rows[2]])["unavailable"]==1
    assert compare_direction([rows[0],{**rows[1],"model_flow_m3_s":-1}])["unavailable"]==1
    return {"input":"synthetic","operational":False,"kind":"independent ordinal direction diagnostic",
            "result":result}
if __name__=="__main__":
    print(json.dumps(run(),indent=2,allow_nan=False))
