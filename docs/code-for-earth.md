# Code for Earth: control diario de caudales
Código DeltaX independiente inspirado por TriHydrA 2026, no el modelo original. No sustituye FAO-56, USGS ni estimaciones hídricas existentes. Señala valores negativos, faltantes, cambios abruptos y contexto de lluvia del mismo día; no diagnostica eventos. No imputa ni certifica el caudal. Máximo 90 días.

`python -m unittest test_streamflow_qc -v`

`python streamflow_qc.py input.json` con lista JSON de registros diarios: date, flow_m3_s, rain_mm opcional. [Evaluación histórica central](https://github.com/CarlosVargasM/DeltaX-ClimateIntelligence/blob/main/docs/code-for-earth-2019-2026.md).
