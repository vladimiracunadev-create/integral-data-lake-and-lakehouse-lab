# Caso 03 — SQL y CDC

![Esquema de flujo](../../diagrams/03.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/03-cdc.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/03-cdc.pdf) · [simulación interactiva](../../../materiales/simulaciones/03-cdc.html)

## Problema y alcance
Tarjetas en base relacional SQLite con registro de cambios por triggers.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Tarjetas en base relacional SQLite con registro de cambios por triggers.
2. **Adquisición:** Leer cambios seq mayor que checkpoint; aplicar I/U/D y avanzar tras publicación.
3. **Raw / Bronze / Silver:** Conservar extracción JSON; reconstruir snapshot a partir de eventos ordenados y deduplicados por secuencia.
4. **Gold y consumo:** Estado actual de tarjetas, historial durable en Raw.
5. **Verificación de resultados:** DEMO: 5 cambios, 2 tarjetas; REAL: 100 tarjetas adicionales mediante DB real SQLite.
6. **Recuperación y prueba negativa:** Interrumpir antes del checkpoint, repetir extracción; investigar snapshot inicial y borrado.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 03 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 03 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 5 cambios, 2 tarjetas; REAL: 100 tarjetas adicionales mediante DB real SQLite.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
PostgreSQL/Debezium/Kafka: optional/cdc-source.sql y plantilla de conexión.

## Conceptos y terminología
CDC, WAL, binlog, LSN, offset, snapshot, tombstone, upsert, delete.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
