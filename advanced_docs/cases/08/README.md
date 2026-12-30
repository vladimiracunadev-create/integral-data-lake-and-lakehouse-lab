# Caso 08 — Formatos y archivos

![Esquema de flujo](../../diagrams/08.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/08-formatos.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/08-formatos.pdf) · [simulación interactiva](../../../materiales/simulaciones/08-formatos.html)

## Problema y alcance
Socios entregan XML, TSV en ZIP y texto ancho fijo comprimido GZIP.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Socios entregan XML, TSV en ZIP y texto ancho fijo comprimido GZIP.
2. **Adquisición:** Leer archivos comprimidos, parsear contenido; no extraer rutas arbitrarias del ZIP.
3. **Raw / Bronze / Silver:** Raw recibe bytes; Bronze registra tres variantes; Silver normaliza ID y severidad, reconcilia duplicados idénticos.
4. **Gold y consumo:** Conteo de incidentes por severidad.
5. **Verificación de resultados:** DEMO: 4 incidentes; REAL: 100 incidentes desde 300 representaciones.
6. **Recuperación y prueba negativa:** Introduce ID repetido con distinta severidad: conflicto, no borrar evidencia.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 08 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 08 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 4 incidentes; REAL: 100 incidentes desde 300 representaciones.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Opcional formatos Avro y ORC; SFTP, formatos Protobuf, Parquet, schema registry; límite de tamaño y compresión.

## Conceptos y terminología
XML, TSV, fixed-width, ZIP, GZIP, Avro, ORC, Protobuf, MIME, compression.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
