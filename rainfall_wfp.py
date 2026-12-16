"""WFP CHIRPS3 RNL daily adapter and coverage-aware aggregation."""
from datetime import date, timedelta
from calendar import monthrange
from math import isfinite

BASE = "https://data.source.coop/wfp/chirps-rnl-daily/v3.0"
SOURCE = "WFP HDC / UCSB CHIRPS3 RNL"
DOI = "10.15780/G2JQ0P"

def asset_url(day):
    return f"{BASE}/{day:%Y/%m/%d}/chirps-v3.0.rnl.{day:%Y.%m.%d}.tif"

STATIC_ROOT="https://raw.githubusercontent.com/CarlosVargasM/DeltaX-EarthEngine/shared-satellite-archive/data/"
def sample_day(day,lon,lat):
    """Read the exact WFP/UCSB product from centrally published data, never a provider."""
    import json
    from urllib.request import urlopen
    if not -180<=lon<180 or not -60<lat<60:raise ValueError("coordinates outside product coverage")
    out={"date":day.isoformat(),"rain_mm":None,"source":SOURCE,"doi":DOI,"resolution_deg":0.05,
         "asset_url":asset_url(day),"status":"unavailable","location_method":"native_pixel_point",
         "release_status":"not_verified","archive_source":"DeltaX-EarthEngine"}
    def read(name):
        url=STATIC_ROOT+name
        with urlopen(url) as response:
            if response.geturl()!=url:raise ValueError("Unexpected archive redirect")
            return json.load(response)
    try:
        manifest=read("availability.json")
        if manifest.get("source")!="DeltaX-EarthEngine":raise ValueError("Unexpected archive source")
        entry=manifest.get("chirps3_rnl",{})
        # Only a centrally published exact-product response for this point/date is eligible.
        import hashlib
        key=hashlib.sha256(json.dumps([day.isoformat(),float(lon),float(lat)],separators=(",",":")).encode()).hexdigest()
        if entry.get("status")!="available" or key not in entry.get("point_queries",[]):
            out["error"]=entry.get("reason","Exact CHIRPS3 RNL point not archived");return out
        result=read("chirps3-rnl/"+key+".json")
        if result.get("archive_source")!="DeltaX-EarthEngine" or result.get("source")!=SOURCE or result.get("date")!=day.isoformat() or result.get("lon")!=lon or result.get("lat")!=lat:
            raise ValueError("Unexpected source provenance")
        out.update(result)
    except Exception as exc:out["error"]=str(exc)
    return out

def monthly_summary(year, month, records, as_of):
    """One value per day. Incomplete month never reported as monthly total."""
    n=monthrange(year,month)[1]
    first=date(year,month,1)
    last=date(year,month,n)
    eligible=max(0,min(n,(as_of-first).days+1))
    seen={}
    for row in records:
        d=date.fromisoformat(row["date"])
        if d.year!=year or d.month!=month or d>as_of:
            continue
        if d in seen:
            raise ValueError("duplicate daily date; select release first")
        v=row.get("rain_mm")
        seen[d]=float(v) if isinstance(v,(int,float)) and isfinite(v) and v>=0 else None
    valid=[v for v in seen.values() if v is not None]
    complete=as_of>=last and len(valid)==n
    return {"month":f"{year:04d}-{month:02d}","expected_days":n,
            "elapsed_days":eligible,"valid_days":len(valid),
            "missing_elapsed_days":eligible-len(valid),
            "coverage_elapsed":len(valid)/eligible if eligible else None,
            "partial_sum_mm":sum(valid) if valid else None,
            "monthly_total_mm":sum(valid) if complete else None,
            "status":"complete" if complete else "incomplete"}

def sample_month(year,month,lon,lat,as_of):
    first=date(year,month,1)
    days=monthrange(year,month)[1]
    rows=[sample_day(first+timedelta(days=i),lon,lat) for i in range(days)
          if first+timedelta(days=i)<=as_of]
    return {"records":rows,"summary":monthly_summary(year,month,rows,as_of)}
