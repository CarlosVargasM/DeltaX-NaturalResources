"""Live SoilGrids WCS numeric check at a public exploratory point in Panama."""
import json
import urllib.request,urllib.parse
from rasterio.io import MemoryFile
from rasterio.warp import transform
from datetime import datetime,timezone
DEPTHS=["0-5","5-15","15-30","30-60","60-100","100-200"]
lon,lat=-80.0,8.6
rows=[]
for depth in DEPTHS:
    layer="cec_"+depth+"cm_mean"
    params=[("map","/map/cec.map"),("SERVICE","WCS"),("VERSION","2.0.1"),("REQUEST","GetCoverage"),("COVERAGEID",layer),("FORMAT","image/tiff"),("SUBSET",f"long({lon-.005},{lon+.005})"),("SUBSET",f"lat({lat-.005},{lat+.005})"),("SUBSETTINGCRS","http://www.opengis.net/def/crs/EPSG/0/4326"),("OUTPUTCRS","http://www.opengis.net/def/crs/EPSG/0/4326")]
    url="https://maps.isric.org/mapserv?"+urllib.parse.urlencode(params)
    with urllib.request.urlopen(url,timeout=60) as r:
        data=r.read(5_000_001)
    if len(data)>5_000_000:raise ValueError("Unexpected large response")
    with MemoryFile(data) as m,m.open() as ds:
        x,y=transform("EPSG:4326",ds.crs,[lon],[lat])
        v=next(ds.sample([(x[0],y[0])],masked=True))[0]
        if getattr(v,"mask",False) or float(v)<0:raise ValueError("No valid CTC at point")
        rows.append({"depth_cm":depth,"raw":float(v),"ctc_cmol_kg":float(v)/10,"url":url})
out={"source":"ISRIC SoilGrids WCS","location":"Public exploratory point Panama","coordinates":[lon,lat],"retrieved_at":datetime.now(timezone.utc).isoformat(),"rows":rows}
with open("cec-live.json","w") as f:json.dump(out,f,indent=2,allow_nan=False)
print(json.dumps(out,indent=2))
