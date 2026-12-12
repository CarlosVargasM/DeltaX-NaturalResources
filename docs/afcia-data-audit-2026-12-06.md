# AFCIA — fase 2: adquisición y control temporal
2026-12-06
- WFP HDC CHIRPS3 RNL: https://source.coop/wfp/chirps-rnl-daily ; COG diario 0.05°, 1981-presente, nodata -9999, CC BY 4.0, DOI 10.15780/G2JQ0P. Catálogo https://data.source.coop/wfp/chirps-rnl-daily/collection.geoparquet. Preliminar cada pentada con latencia; final mensual aproximadamente tercera semana siguiente. La variante RNL distribuye el total pentadal mediante ERA5. No representa medición local.
- WFP CHIRPS dekadal https://source.coop/wfp/chirps-dekad ; pronóstico https://source.coop/wfp/chirps-dekad-forecast ; no mezclar acumulados diarios y dekadales ni pronósticos con histórico.
- IGRAC GGMN https://un-igrac.org/data/dataset/global-groundwater-monitoring-network-ggmn-time-series/ ; descarga https://ggis.un-igrac.org/groundwater/record/download ; cobertura por país pendiente de conteo.
- Perú IDEP https://www.geoidep.gob.pe/catalogo-nacional-de-servicios-web/servicio-de-descarga-wfs confirma capa Pozos ANA WMS/WFS. No se obtuvo descarga.
- El Salvador OPAMSS confirma capa 5 multipunto y capa 6 punto; conteo de entidades no equivale a número de pozos. Solicitudes returnCountOnly fallaron en sesión web y entorno local sin DNS externo. No asignar cero.
- República Dominicana Yaque del Sur https://yaquedelsur.ign.gob.do/ ofrece mapas de lluvia efectiva, IDPR, recarga potencial y dos proyecciones 2055; no inventario nacional.
- rainfall_wfp.py permite muestreo puntual en píxel nativo y agregación mensual con control de fechas; el adaptador recibe coordenadas desde el registro interno de finca, no una carga solicitada al usuario. Para acceso remoto instalar rasterio y pyproj. La media ponderada por área y enlace automático al registro de fincas siguen pendientes.
- Pruebas sintéticas: python -m unittest -v. Acceso remoto y publicación de resultados reales todavía no validados.
