# Code for Earth: control diario de caudales
Código DeltaX independiente inspirado por TriHydrA 2026, no el modelo original. No sustituye FAO-56, USGS ni estimaciones hídricas existentes. Señala valores negativos, faltantes, cambios abruptos y contexto de lluvia del mismo día; no diagnostica eventos. No imputa ni certifica el caudal. Máximo 90 días.

`python -m unittest test_streamflow_qc -v`

`python streamflow_qc.py input.json` con lista JSON de registros diarios: date, flow_m3_s, rain_mm opcional. [Evaluación histórica central](https://github.com/CarlosVargasM/DeltaX-ClimateIntelligence/blob/main/docs/code-for-earth-2019-2026.md).

## Motor original opcional
[TriHydrA 0.5.2](https://github.com/tara-nnum/TriHydrA/tree/5742ea09bdc457c51930a01e674a2cfec7be9382), Apache-2.0, estado bajo validación. `python -m pip install -r requirements-trihydra.txt` y `python trihydra_adapter.py input.json --station-id ID`. Ejecuta Layer 1 con series diarias numéricas (hasta 90 días); no infiere un diagnóstico. No se activa Layer 2 ni Layer 3 porque necesitan hidrología de referencia/red de estaciones. No se altera el motor hídrico actual.

**Ejecución original verificada:** [CI 50645688492](https://github.com/CarlosVargasM/DeltaX-NaturalResources/actions/runs/50645688492), 45 días sintéticos, 44 no faltantes, 1 día faltante y 1 caudal negativo identificados por Layer 1; 7 de 9 comprobaciones evaluables (77,78% de evidencia); clasificación del motor: Minor concerns. No son mediciones territoriales.
