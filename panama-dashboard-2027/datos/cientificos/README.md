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

## Alcance territorial

Cada fila describe las parcelas candidatas que el maestro asigna al territorio, no la finca ni su límite legal. Los bosques y demás usos del suelo se registran aparte, en los círculos de la Tarea 7.

Cada tabla está una sola vez en GitHub. `metadatos.json` trae las unidades de cada columna. Ninguna es una medición certificada en terreno.

## Historial del aviso

Esta sección es histórica. No describe la situación actual de ninguna cooperativa.

- **Cambio:** el 1 de enero de 2027 se reemplazó el aviso y se retiró la clasificación «en revisión».
- **Motivo:** la distancia, la altitud y las parcelas compartidas ya están declaradas en el maestro y no demuestran un error.
- **Aviso anterior:** «Cada fila describe las parcelas que el maestro asigna al territorio, no un límite confirmado de la cooperativa. En los territorios en revisión hay señales de que esas parcelas no corresponden a su finca: no use sus filas como dato de la cooperativa.»
- **Cooperativas que tenían esa clasificación:** SV-02, SV-04, SV-05, SV-06, SV-07, SV-08, SV-10, SV-17, SV-18, SV-20, SV-21, SV-23, SV-25.
- **Registro completo:** `DeltaX-MRV, panama-dashboard-2027/consumo/alcance_territorial.json`, campo `rectificacion`.
