# Verified results — 2026-12-06
- OPAMSS ArcGIS layer 5 (excavated wells): 93 features, multipoint.
- OPAMSS ArcGIS layer 6 (drilled wells): 244 features, point.
- Sum: 337 features, not a national inventory or a deduplicated count of wells. Source audit: https://github.com/CarlosVargasM/DeltaX-Water/actions/runs/47678747882 (audit exit 0).
- Nine synthetic unit tests passed: https://github.com/CarlosVargasM/DeltaX-Water/actions/runs/47678747837. No claim of hydrological calibration.
- DeltaX-Climate README identifies monthly series as synthetic, so they must not be used as real historical observations.
- New live_inventory.py extracts all OPAMSS feature geometries and audits completeness; only aggregate statistics are exported, no raw locations or names. Peru ANA, CENEPRED (historical) and SERNANP services queried separately; no combined count. WFP CHIRPS3 regional smoke test is not a pilot measurement. Live run https://github.com/CarlosVargasM/DeltaX-Water/actions/runs/47680080578 is not yet verified.
- PILOT-10HA geometry is defined by MRV SQL 026. Do not substitute the 119.60 ha original area or ask the user for a new file. Private artifact recovery and access are still required; do not copy exact geometry into a public repository.
- Dominican Republic: official atlas covers Yaque del Sur; national count not verified. https://yaquedelsur.ign.gob.do/ ; https://www.sgn.gob.do/transparencia/index.php/portal-t/datos-abiertos.
