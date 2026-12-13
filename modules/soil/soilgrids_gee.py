"""SoilGrids 2.0 point sampling, remote Earth Engine computations only."""
import argparse
import json
import math
import os
from datetime import datetime, timezone

PROPERTIES = {
    "phh2o": (10, "pH"),
    "soc": (10, "g/kg"),
    "bdod": (100, "kg/dm3"),
    "sand": (10, "%"),
    "silt": (10, "%"),
    "clay": (10, "%"),
    "cec": (10, "cmol(c)/kg"),
}
DEPTHS = ("0-5", "5-15", "15-30", "30-60", "60-100", "100-200")
COUNTRIES = ("El Salvador", "República Dominicana", "Perú", "Panamá")

def validate(country, lon, lat):
    if country not in COUNTRIES or not all(math.isfinite(x) for x in (lon,lat)) or not -180 <= lon <= 180 or not -90 <= lat <= 90:
        raise ValueError("País o coordenadas inválidos")

def normalize(property_name, raw):
    factor, unit = PROPERTIES[property_name]
    if raw is None:
        return None
    if not isinstance(raw, (int, float)) or not math.isfinite(raw) or raw < 0:
        raise ValueError("Valor SoilGrids inválido")
    value = raw / factor
    if (unit == "%" and value > 100) or (unit == "pH" and value > 14):
        raise ValueError("Valor fuera de rango")
    return value

def sample(ee, country, lon, lat):
    validate(country, lon, lat)
    point = ee.Geometry.Point([lon, lat])
    rows = []
    for name, (_, unit) in PROPERTIES.items():
        asset = "projects/soilgrids-isric/" + name + "_mean"
        image = ee.Image(asset)
        bands = image.bandNames().getInfo()
        if len(bands) != 6:
            raise ValueError("Esquema de bandas inesperado: " + asset)
        expected = [name + "_" + d + "cm_mean" for d in DEPTHS]
        if set(bands) != set(expected):
            raise ValueError("Verificar nombres de bandas antes de asignar profundidades: " + str(bands))
        data = image.reduceRegion(reducer=ee.Reducer.first(), geometry=point,
                                  crs=image.select(bands[0]).projection(), maxPixels=100).getInfo()
        for depth, band in zip(DEPTHS, expected):
            rows.append({"property":name,"depth_cm":depth,"value":normalize(name,data.get(band)),
                         "unit":unit,"asset":asset,"band":band})
    return {"country_reference":country,"longitude":lon,"latitude":lat,"source":"ISRIC SoilGrids 2.0",
            "license":"CC BY 4.0","resolution_m":250,"nature":"modelled grid mean, not field measurement",
            "retrieved_at":datetime.now(timezone.utc).isoformat(),"records":rows}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--country",required=True,choices=COUNTRIES)
    p.add_argument("--lon",required=True,type=float);p.add_argument("--lat",required=True,type=float)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    validate(args.country,args.lon,args.lat)
    import ee
    import google.auth
    from google.auth.transport.requests import Request
    project=os.environ.get("GEE_PROJECT_ID")
    if not project: raise ValueError("Configurar el proyecto GEE autorizado existente")
    credentials,_=google.auth.default(scopes=["https://www.googleapis.com/auth/earthengine","https://www.googleapis.com/auth/cloud-platform"])
    credentials.refresh(Request())
    ee.Initialize(credentials=credentials,project=project)
    report=sample(ee,args.country,args.lon,args.lat)
    with open(args.out,"w",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2,allow_nan=False)

if __name__=="__main__":
    main()
