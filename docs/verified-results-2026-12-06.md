# Verified results — 2026-12-06
- OPAMSS ArcGIS layer 5 (excavated wells): 93 features, multipoint.
- OPAMSS ArcGIS layer 6 (drilled wells): 244 features, point.
- Sum: 337 features, not a national inventory or a deduplicated count of wells. Source audit: https://github.com/CarlosVargasM/DeltaX-Water/actions/runs/47678747882 (audit exit 0).
- Nine synthetic unit tests passed: https://github.com/CarlosVargasM/DeltaX-Water/actions/runs/47678747837. No claim of hydrological calibration.
- DeltaX-Climate README identifies monthly series as synthetic, so they must not be used as real historical observations.
- New live_inventory.py extracts all OPAMSS feature geometries and audits completeness; only aggregate statistics are exported, no raw locations or names. Peru ANA, CENEPRED (historical) and SERNANP services queried separately; no combined count. WFP CHIRPS3 regional smoke test is not a pilot measurement. Live run https://github.com/CarlosVargasM/DeltaX-Water/actions/runs/47680080578 is not yet verified.
- Territorial geometry is read from the DeltaX-MRV masters; do not ask the user for files.
- Dominican Republic: official atlas covers Yaque del Sur; national count not verified. https://yaquedelsur.ign.gob.do/ ; https://www.sgn.gob.do/transparencia/index.php/portal-t/datos-abiertos.
