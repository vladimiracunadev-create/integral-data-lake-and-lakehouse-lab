# Caso 11 — IoT y mensajería

![Esquema de flujo](../../diagrams/11.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/11-iot.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/11-iot.pdf) · [simulación interactiva](../../../materiales/simulaciones/11-iot.html)

## Problema y alcance
Sensores sintéticos de temperatura de buses.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Sensores sintéticos de temperatura de buses.
2. **Adquisición:** Productor y cola durable SQLite; consumidor ordenado por offset, captura de mensajes.
3. **Raw / Bronze / Silver:** Raw captura cola; Bronze posición; Silver event_id/device_id/time/temperatura.
4. **Gold y consumo:** Temperatura media por dispositivo y checkpoint de offset.
5. **Verificación de resultados:** DEMO: 6 mensajes; REAL: 400 mensajes en cola SQLite real (no broker MQTT/Kafka).
6. **Recuperación y prueba negativa:** Reprocesar, duplicar mensajes, discutir QoS y particiones; consumidor local relee cola completa.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 11 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 11 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 6 mensajes; REAL: 400 mensajes en cola SQLite real (no broker MQTT/Kafka).
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Ejecutar los conectores Kafka y MQTT de optional/real_connectors.py en un broker de prueba.

## Conceptos y terminología
IoT, MQTT, broker, topic, partition, consumer group, offset, QoS, telemetry.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
