# Cómo leer estos datos

El lector y el catálogo de los ocho repositorios están una sola vez, en [DeltaX-MRV](https://github.com/CarlosVargasM/DeltaX-MRV/tree/main/panama-dashboard-2027/consumo). `leer.py` descarga cada archivo, comprueba su SHA-256 y lo entrega en el formato de cada motor.

| Archivo | Quién lo lee |
|---|---|
| `datos/caudal.json`, `datos/rio_tramos.json` | `streamflow_qc.py` y `trihydra_adapter.py`, con `leer.py rio` |
