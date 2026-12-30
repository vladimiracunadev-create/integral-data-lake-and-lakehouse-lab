# Caso 04 — Eventos

![Esquema de flujo](../../diagrams/04.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/04-stream.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/04-stream.pdf) · [simulación interactiva](../../../materiales/simulaciones/04-stream.html)

## Problema y alcance
Eventos JSONL de validadores de bus.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Eventos JSONL de validadores de bus.
2. **Adquisición:** Leer orden de llegada; detectar duplicados y filtrar eventos tardíos según watermark.
3. **Raw / Bronze / Silver:** Raw JSONL; Bronze registros y posición; Silver Parquet válido, late y cuarentena aparte.
4. **Gold y consumo:** Conteo de abordajes aceptados; no confundir con pagos.
5. **Verificación de resultados:** DEMO: 6 eventos, 3 aceptados, 1 tardío; REAL: 252 eventos, 250 aceptados, 1 tardío.
6. **Recuperación y prueba negativa:** Variar tolerancia 5 minutos, reordenar eventos, repetir identificadores.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 04 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 04 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 6 eventos, 3 aceptados, 1 tardío; REAL: 252 eventos, 250 aceptados, 1 tardío.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Broker Kafka/Pulsar, Flink o Spark Streaming; comparar caso 11 y conector opcional Kafka.

## Conceptos y terminología
Streaming, event time, processing time, watermark, late arrival, offset, at-least-once.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
