"""Live inventory extraction, preserving source separation and avoiding publication of raw locations."""
import json
from collections import Counter
from datetime import datetime, timezone, date
from math import isfinite
from water_core import SOURCES, read_json, audit_arcgis

PE_SERVICES={
    "PE_ANA":"https://geosnirh.ana.gob.pe/server/rest/services/ws_Pozos/MapServer",
    "PE_CENEPRED_HISTORICAL":"https://sig.cenepred.gob.pe/sigrid/rest/services/S02_EE/MapServer",
    "PE_SERNANP":"https://geospatial.sernanp.gob.pe/arcgis_server/rest/services/sernanp_peru/peru_ana_000100/MapServer",
}

def point_pairs(geom):
    if not geom:
        return []
    raw=geom.get("points",[[geom.get("x"),geom.get("y")]])
    return [(float(x),float(y)) for x,y,*_ in raw
            if isinstance(x,(int,float)) and isinstance(y,(int,float))
            and isfinite(x) and isfinite(y) and -180<=x<=180 and -90<=y<=90]

def download_stats(url):
    meta=read_json(url,{"f":"json"})
    audit=audit_arcgis(url)
    ids=read_json(url+"/query",{"f":"json","where":"1=1","returnIdsOnly":"true"})
    object_ids=sorted(set(ids.get("objectIds") or []))
    oid=ids.get("objectIdFieldName") or meta.get("objectIdField")
    if not oid or len(object_ids)!=audit["feature_count"]:
        raise RuntimeError("missing object IDs or inconsistent count")
    max_batch=min(150,meta.get("maxRecordCount") or 150)
    seen=set()
    coords=set()
    total=0
    missing=0
    filled=Counter()
    numeric=Counter()
    safe_fields=[f["name"] for f in meta.get("fields",[]) if f.get("type") in
                 ("esriFieldTypeSmallInteger","esriFieldTypeInteger","esriFieldTypeDouble","esriFieldTypeSingle")]
    for i in range(0,len(object_ids),max_batch):
        batch=object_ids[i:i+max_batch]
        data=read_json(url+"/query",{"f":"json","objectIds":",".join(map(str,batch)),
                       "outFields":"*","returnGeometry":"true","outSR":4326})
        sr=data.get("spatialReference") or {}
        if (sr.get("latestWkid") or sr.get("wkid"))!=4326:
            raise RuntimeError("WGS84 not confirmed")
        for f in data.get("features",[]):
            attrs=f.get("attributes") or {}
            key=attrs.get(oid)
            if key not in batch or key in seen:
                raise RuntimeError("unexpected or duplicate feature id")
            seen.add(key)
            pairs=point_pairs(f.get("geometry"))
            total+=len(pairs)
            missing+=not bool(pairs)
            coords.update(pairs)
            for name,val in attrs.items():
                if val is not None and str(val).strip():
                    filled[name]+=1
                    if name in safe_fields and isinstance(val,(int,float)) and isfinite(val):
                        numeric[name]+=1
    if len(seen)!=len(object_ids):
        raise RuntimeError("incomplete geometry download")
    return dict(audit,status="downloaded",features_downloaded=len(seen),
                point_instances=total,distinct_coordinate_pairs=len(coords),
                records_without_valid_geometry=missing,
                populated_attribute_counts=dict(filled),numeric_attribute_counts=dict(numeric),
                note="Distinct coordinate pairs are not verified unique wells. Raw coordinates not exported.")

def main():
    report={"as_of":datetime.now(timezone.utc).isoformat(),"inventories":{}}
    for key,url in SOURCES.items():
        try: report["inventories"][key]=download_stats(url)
        except Exception as e: report["inventories"][key]={"status":"unavailable","error":str(e),"url":url}
    for key,url in PE_SERVICES.items():
        try:
            meta=read_json(url,{"f":"json"})
            layers=[x for x in meta.get("layers",[]) if "pozo" in x.get("name","").lower() and not x.get("subLayerIds")]
            report["inventories"][key]={"status":"discovered","layers":[]}
            for layer in layers:
                endpoint=url+"/"+str(layer["id"])
                try: item=audit_arcgis(endpoint)
                except Exception as e: item={"status":"unavailable","error":str(e),"url":endpoint}
                report["inventories"][key]["layers"].append(dict(item,name=layer["name"]))
        except Exception as e: report["inventories"][key]={"status":"unavailable","url":url,"error":str(e)}
    from rainfall_wfp import sample_day
    # Explicit regional control point in San Salvador; NOT the San Carlos Dos farm.
    report["rainfall_control"]=sample_day(date(2025,12,1),-89.19,13.69)
    report["rainfall_control"]["scope"]="San Salvador regional control only; not pilot"
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
