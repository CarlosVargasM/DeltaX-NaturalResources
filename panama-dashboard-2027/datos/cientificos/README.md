# Tablas científicas

**`openlandmap_perfil.csv`** Suelo a 250 metros en seis profundidades.

- Tipo: mapa global. 1008 filas.
- Período: Mapa único, sin fecha.
- Fuente: OpenLandMap; DeltaX-EarthEngine, resultado 17985705025.
- Calidad: Mínimo, máximo y número de píxeles; no hay análisis de suelo que lo confirme.
- Licencia: CC BY-SA 4.0.
- Actualización: Cuando OpenLandMap publique versión.

## Cómo se usan

`consumo/agua_suelo.py` da los milímetros de agua del suelo para `irrigation_budget()` de `water_core.py`.

Cada tabla está una sola vez en GitHub. `metadatos.json` trae las unidades de cada columna. Ninguna es una medición certificada en terreno.
