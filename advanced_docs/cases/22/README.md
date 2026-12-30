# Caso 22 — Logs y observabilidad

![Esquema de flujo](../../diagrams/22.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/22-observabilidad.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/22-observabilidad.pdf) · [simulación interactiva](../../../materiales/simulaciones/22-observabilidad.html)

## Problema y alcance
Logs JSONL simulados de solicitudes.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Logs JSONL simulados de solicitudes.
2. **Adquisición:** Parsear eventos, status y latencia; calcular error rate y p95 nearest rank.
3. **Raw / Bronze / Silver:** Conservar captura log, Bronze, tabla Silver de eventos.
4. **Gold y consumo:** Indicadores SLI de solicitudes, errores y latencia.
5. **Verificación de resultados:** DEMO: 8 solicitudes; REAL: 240 solicitudes y 35 errores.
6. **Recuperación y prueba negativa:** Agregar latencia extrema, discutir p95 vs media, diseñar SLO y alertas accionables.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 22 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 22 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 8 solicitudes; REAL: 240 solicitudes y 35 errores.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Prometheus, Grafana, OpenTelemetry, Loki, Elasticsearch/OpenSearch; métricas y logs en vivo no instalados.

## Conceptos y terminología
Log, metric, trace, SLI, SLO, SLA, p95, observability, anomaly, correlation ID.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
