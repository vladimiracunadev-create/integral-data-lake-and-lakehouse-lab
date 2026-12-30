# Caso 04 — Eventos y flujo continuo — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Incremental**.

Los validadores de los buses emiten un evento por cada abordaje. Los eventos llegan desordenados, a veces repetidos y a veces muy tarde. Este caso enseña a distinguir cuándo ocurrió algo de cuándo nos enteramos.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/04.svg](../../diagrams/04.svg) |
| Presentación | [`materiales/ppt/04-stream.pptx`](../../../materiales/ppt/04-stream.pptx) |
| Guía para novatos | [`materiales/pdf/04-stream.pdf`](../../../materiales/pdf/04-stream.pdf) |
| Simulación interactiva | [`materiales/simulaciones/04-stream.html`](../../../materiales/simulaciones/04-stream.html) |
| Código | [`lake_lab/pipeline.py`](../../../lake_lab/pipeline.py) |

## 1. Qué contiene este caso

- Diferencia entre tiempo de evento y tiempo de proceso, y por qué confundirlos falsea los informes.
- Qué es una marca de agua y cómo decide qué se considera tardío.
- Por qué un evento tardío se aparta pero no se tira.
- Deduplicación por identificador de evento cuando el transporte entrega al menos una vez.
- Por qué una ventana cerrada demasiado pronto subestima siempre.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Captura** | El archivo JSONL se conserva íntegro en Raw: es el registro de llegada. |
| **Bronze** | Un registro por línea, con su posición en el archivo como procedencia. |
| **Deduplicación** | Se descarta el evento cuyo `event_id` ya se vio en este lote. |
| **Marca de agua** | Se calcula el máximo tiempo de evento observado; lo que llega por debajo del umbral se considera tardío. |
| **Silver** | Los eventos válidos y puntuales van a Parquet; los tardíos a `late/stream/records.jsonl`, aparte y contados. |
| **Gold** | Conteo de abordajes aceptados por ruta y día: un abordaje no es un pago. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| JSONL | Un evento por línea: formato que admite lectura incremental y corte por líneas. |
| `datetime` con zona UTC | Comparar instantes sin ambigüedad de zona. |
| PyArrow | Contrato y Parquet para la salida puntual. |

### Hardware y dimensionamiento

En local, nada. En producción un flujo continuo se dimensiona por eventos por segundo y por retención: guardar siete días de un flujo de 10.000 ev/s son decenas de terabytes, y eso decide la arquitectura mucho antes que la CPU.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Apache Kafka, Pulsar, Redpanda | Transporte duradero con particiones, grupos de consumo y retención. |
| Amazon Kinesis, Azure Event Hubs, Pub/Sub | El mismo papel, gestionado por el proveedor. |
| Apache Flink, Spark Structured Streaming | Ventanas, marcas de agua y estado distribuido de verdad. |
| RabbitMQ, NATS | Cuando el patrón es mensajería y no reproducción de un registro. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m lake_lab stream
```

Procesa el archivo de eventos completo.

**Ver los tardíos**

```bash
cat lake/late/stream/records.jsonl
```

El evento separado por la marca de agua.

**Ver los rechazados**

```bash
cat lake/quarantine/stream/records.jsonl
```

Duplicado y evento inválido.

**Repetir**

```bash
uv run python -m lake_lab stream
```

Mismo resultado: la reproducción es idempotente.

## 5. Problemas conocidos y cómo se abordan

### Se agrupa por tiempo de proceso

**Por qué ocurre.** El informe diario cambia según la hora a la que se ejecute el trabajo, y nadie entiende por qué.

**Cómo se aborda.** Agrupar siempre por tiempo de evento y declarar la zona de negocio antes de agrupar.

### La ventana se cierra demasiado pronto

**Por qué ocurre.** Los eventos que llegan después quedan fuera y el total siempre queda corto.

**Cómo se aborda.** Marca de agua con margen explícito y un camino de reproceso para lo tardío.

### El transporte entrega dos veces

**Por qué ocurre.** Casi todos los sistemas garantizan *al menos una vez*, no *exactamente una vez*.

**Cómo se aborda.** Deduplicar por identificador de evento en el destino; la idempotencia es responsabilidad del consumidor.

### Se pierde el orden entre particiones

**Por qué ocurre.** El orden sólo está garantizado dentro de una partición; repartir por ronda lo destruye.

**Cómo se aborda.** Particionar por la clave cuyo orden importa, asumiendo el desequilibrio que eso provoque.

### Un pico satura al consumidor

**Por qué ocurre.** El productor acelera y el consumidor acumula retraso hasta agotar la retención.

**Cómo se aborda.** Contrapresión, escalado por retraso y alerta sobre el retraso, no sobre la tasa.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Apache Iceberg y Delta como destino de flujo | Permiten ingestión continua y consulta transaccional sobre la misma tabla. | Maduro y en rápida adopción. |
| Redpanda | Compatible con el protocolo de Kafka, sin JVM ni ZooKeeper, con menor latencia de cola. | Maduro. |
| Arquitectura Kappa | Un único camino de flujo, sin la duplicación de lógica de la arquitectura Lambda. | Consolidada donde las herramientas de flujo son fiables. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | Kinesis Data Streams o MSK, Firehose hacia S3, Flink gestionado para las ventanas. |
| Azure | Event Hubs, Stream Analytics o Databricks, ADLS Gen2 como destino. |
| Google Cloud | Pub/Sub, Dataflow con marcas de agua nativas, BigQuery para la consulta. |

### Pasos de migración

1. Sustituir la lectura del archivo por un consumidor con grupo y confirmación de posición.
2. Llevar la marca de agua al motor de flujo en lugar de calcularla a mano.
3. Escribir Silver en un formato de tabla transaccional para que la consulta no vea escrituras a medias.
4. Definir el camino de reproceso de lo tardío antes de poner el flujo en producción.

### Qué vigilar

- La retención es una decisión de coste y de recuperación: define cuánto se puede rehacer.
- Confirmar la posición antes de publicar provoca pérdida silenciosa; confirmar después provoca duplicados, que sí se pueden deduplicar.
- El reloj de los productores no está sincronizado: el tiempo de evento puede venir del futuro.

## 8. Qué está simulado

El flujo es **una reproducción secuencial de un archivo**, no un transporte distribuido. No hay particiones, ni grupos de consumo, ni rebalanceo, ni retención, ni entrega garantizada entre nodos.

## 9. DEMO funcional

```bash
uv run python -m lake_lab stream
```

Resultado esperado:

- 6 eventos en Bronze
- 3 válidos en Silver
- 1 tardío separado
- 2 rechazados

Simulación paso a paso en el navegador: [`materiales/simulaciones/04-stream.html`](../../../materiales/simulaciones/04-stream.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
