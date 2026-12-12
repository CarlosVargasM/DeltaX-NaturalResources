"""DeltaX-Water: preliminary hydrological calculation and inventory audit."""
import argparse
import json
import math
from urllib.parse import urlencode
from urllib.request import urlopen

SOURCES = {
    "SV_OPAMSS_EXCAVATED": "https://geovisor.opamss.org.sv/server/rest/services/Aguas_Subterraneas_din%C3%A1mico/MapServer/5",
    "SV_OPAMSS_DRILLED": "https://geovisor.opamss.org.sv/server/rest/services/Aguas_Subterraneas_din%C3%A1mico/MapServer/6",
}

def nonnegative(name, value):
    if not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"{name}: expected finite nonnegative number")
    return value

def irrigation_budget(area_ha, eto_mm, kc, effective_rain_mm,
                      soil_water_contribution_mm=0, efficiency=1,
                      verified_supply_m3=None):
    """Period-level screening; not a daily soil-water simulation.
    Supply must be independently verified and legally/physically accessible.
    None means unknown, never zero.
    """
    for name, value in locals().copy().items():
        if name != "verified_supply_m3" or value is not None:
            nonnegative(name, value)
    if area_ha <= 0 or not 0 < efficiency <= 1:
        raise ValueError("positive area and efficiency in (0,1] required")
    etc = eto_mm * kc
    net_mm = max(0, etc - effective_rain_mm - soil_water_contribution_mm)
    gross = net_mm * area_ha * 10 / efficiency
    return {
        "crop_et_mm": etc,
        "net_irrigation_mm": net_mm,
        "gross_irrigation_m3": gross,
        "verified_supply_m3": verified_supply_m3,
        "unmet_m3": None if verified_supply_m3 is None else max(0, gross-verified_supply_m3),
        "supply_status": "unknown" if verified_supply_m3 is None else "provided",
        "method": "FAO-56 screening; inputs must be period-matched"
    }

def wtf_recharge_mm(specific_yield, corrected_rise_m, *, unconfined, recharge_attribution_verified):
    """USGS WTF screening; requires rise corrected for recession and pumping effects."""
    nonnegative("specific_yield", specific_yield)
    nonnegative("corrected_rise_m", corrected_rise_m)
    if specific_yield > 1:
        raise ValueError("specific yield must be <= 1")
    if not unconfined or not recharge_attribution_verified:
        return None
    return 1000 * specific_yield * corrected_rise_m

def read_json(url, params):
    with urlopen(url + "?" + urlencode(params), timeout=20) as response:
        data = json.load(response)
    if "error" in data:
        raise RuntimeError(str(data["error"]))
    return data

def audit_arcgis(layer_url):
    """Count features (not necessarily unique wells); do not infer missing attributes."""
    meta = read_json(layer_url, {"f": "json"})
    count = read_json(layer_url + "/query", {"f":"json","where":"1=1","returnCountOnly":"true"})
    return {"status":"retrieved", "feature_count":count["count"],
            "geometry_type":meta.get("geometryType"),
            "fields":[f["name"] for f in meta.get("fields", [])],
            "url":layer_url}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["audit"])
    parser.parse_args()
    results = {}
    for key, url in SOURCES.items():
        try:
            results[key] = audit_arcgis(url)
        except Exception as exc:
            results[key] = {"status":"unavailable", "feature_count":None, "url":url, "error":str(exc)}
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return int(any(r["status"] != "retrieved" for r in results.values()))

if __name__ == "__main__":
    raise SystemExit(main())
