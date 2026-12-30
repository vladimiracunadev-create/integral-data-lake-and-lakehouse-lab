# Caso 12 — Object storage, particiones y compactación

![Esquema de flujo](../../diagrams/12.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/12-object-storage.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/12-object-storage.pdf) · [simulación interactiva](../../../materiales/simulaciones/12-object-storage.html)

## Problema y alcance
Telemetría Silver Parquet del caso 11.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Telemetría Silver Parquet del caso 11.
2. **Adquisición:** Diseñar claves de objeto por fecha y publicar archivo Parquet comprimido ZSTD.
3. **Raw / Bronze / Silver:** Registrar manifest con clave, tamaño, SHA-256, registros por partición.
4. **Gold y consumo:** Manifest de inventario y reconciliación de filas.
5. **Verificación de resultados:** DEMO: pocas filas; REAL: 400 filas repartidas por fechas; compresión real Arrow.
6. **Recuperación y prueba negativa:** Eliminar una partición en copia de trabajo; detectar discrepancia comparando manifest.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 12 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 12 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: pocas filas; REAL: 400 filas repartidas por fechas; compresión real Arrow.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
S3/MinIO opcional, Azure Blob, GCS; almacenamiento de objetos real requiere cuenta/endpoint.

## Conceptos y terminología
Object store, bucket, object key, partition pruning, small files, compaction, columnar, ZSTD.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
