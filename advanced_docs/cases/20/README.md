# Caso 20 — Geodatos

![Esquema de flujo](../../diagrams/20.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/20-geodatos.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/20-geodatos.pdf) · [simulación interactiva](../../../materiales/simulaciones/20-geodatos.html)

## Problema y alcance
Puntos de paradas GeoJSON sintéticos.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Puntos de paradas GeoJSON sintéticos.
2. **Adquisición:** Leer FeatureCollection, Point, propiedades y orden lon/lat; comprobar rangos.
3. **Raw / Bronze / Silver:** Original GeoJSON; Bronze features; Silver lon/lat y route_id.
4. **Gold y consumo:** Paradas por ruta; insumo capstone.
5. **Verificación de resultados:** DEMO: 4 puntos; REAL: 100 puntos.
6. **Recuperación y prueba negativa:** Invertir coordenadas, revisar CRS y datum; definir transformaciones y tolerancias geográficas.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 20 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 20 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 4 puntos; REAL: 100 puntos.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
PostGIS, GeoParquet, GeoPandas, raster, shapefile y OGC WFS/WMS; aquí puntos GeoJSON.

## Conceptos y terminología
GeoJSON, geometry, geometry type, CRS, WGS84, spatial index, vector/raster.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
