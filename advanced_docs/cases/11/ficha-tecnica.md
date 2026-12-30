# Caso 11 — IoT y mensajería — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Incremental**.

Los buses llevan sensores de temperatura que emiten sin parar. El dato es pequeño pero constante, la red es mala y el dispositivo no puede guardar mucho. Aquí entra la cola: desacopla a quien produce de quien consume.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/11.svg](../../diagrams/11.svg) |
| Presentación | [`materiales/ppt/11-iot.pptx`](../../../materiales/ppt/11-iot.pptx) |
| Guía para novatos | [`materiales/pdf/11-iot.pdf`](../../../materiales/pdf/11-iot.pdf) |
| Simulación interactiva | [`materiales/simulaciones/11-iot.html`](../../../materiales/simulaciones/11-iot.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Por qué una cola desacopla productor y consumidor, y qué problema resuelve eso.
- Qué es una posición de lectura y por qué permite reanudar sin perder mensajes.
- Diferencia entre MQTT, AMQP y un registro particionado como Kafka.
- Telemetría: series de tiempo, frecuencia de muestreo y agregación en el borde.
- Por qué el dispositivo no debe hablar directamente con el almacén analítico.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Productor** | Genera lecturas sintéticas de temperatura por dispositivo y las encola. |
| **Cola durable** | Tabla SQLite con posición monótona: sobrevive a la caída del proceso. |
| **Consumidor** | Lee en orden de posición y confirma al final del lote. |
| **Raw** | Los mensajes consumidos se conservan como captura. |
| **Silver** | Lecturas validadas con dispositivo, instante y temperatura. |
| **Gold** | Temperatura media por dispositivo. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| SQLite como cola durable | Persistencia y orden con la biblioteca estándar. |
| JSONL | Formato de los mensajes capturados. |
| PyArrow | Contrato de la telemetría. |

### Hardware y dimensionamiento

Aquí sí importa: un dispositivo de borde tiene memoria y batería limitadas. La frecuencia de muestreo, el tamaño del mensaje y si se agrega antes de enviar deciden la autonomía y el coste de datos móviles.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| MQTT (Mosquitto, EMQX) | Protocolo ligero pensado para redes intermitentes y dispositivos pequeños. |
| Apache Kafka, Pulsar, Redpanda | Registro particionado con retención, cuando hay muchos consumidores. |
| AWS IoT Core, Azure IoT Hub, Cloud IoT | Gestión de dispositivos, identidad y certificados a escala. |
| InfluxDB, TimescaleDB | Almacenes especializados en series de tiempo. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 11 --profile demo
```

Produce y consume 6 mensajes.

**Mayor volumen**

```bash
uv run python -m advanced_lab 11 --profile real
```

400 mensajes, posición final 399.

**Probar MQTT real**

```bash
uv run --with 'paho-mqtt>=2.2.0' python optional/real_connectors.py mqtt runs/real/bronze/11/records.jsonl
```

Requiere un broker propio en red aislada.

## 5. Problemas conocidos y cómo se abordan

### El dispositivo pierde la red

**Por qué ocurre.** Sin conexión, las lecturas se pierden si no hay memoria intermedia local.

**Cómo se aborda.** Memoria intermedia en el dispositivo con política de descarte explícita; decidir qué se pierde antes de que se pierda.

### La posición se confirma antes de procesar

**Por qué ocurre.** Un fallo posterior deja mensajes consumidos pero no publicados.

**Cómo se aborda.** Confirmar después de publicar; se duplica, y el duplicado sí se puede deduplicar.

### Un pico desborda al consumidor

**Por qué ocurre.** Mil dispositivos emiten a la vez y el retraso crece hasta agotar la retención.

**Cómo se aborda.** Escalar por retraso, aplicar contrapresión y alertar sobre el retraso, no sobre la tasa.

### El reloj del dispositivo va mal

**Por qué ocurre.** La marca temporal viene del futuro o del pasado y rompe las ventanas.

**Cómo se aborda.** Registrar tiempo de dispositivo y de recepción, y usar el segundo como salvaguarda.

### Cada dispositivo manda a máxima frecuencia

**Por qué ocurre.** El coste de red y almacenamiento crece sin que mejore la decisión.

**Cómo se aborda.** Agregar en el borde y enviar por excepción: no todo dato merece viajar.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Computación en el borde | Filtrar y agregar en el dispositivo reduce coste y latencia. | Maduro. |
| Sparkplug B sobre MQTT | Semántica de estado y descubrimiento para telemetría industrial. | En adopción en entornos industriales. |
| OPC UA sobre MQTT | Interoperabilidad industrial con modelo de información tipado. | En adopción. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | IoT Core con reglas, Kinesis o MSK, S3 vía Firehose, Timestream para series. |
| Azure | IoT Hub, Event Hubs, ADLS Gen2, Data Explorer para series. |
| Google Cloud | Pub/Sub, Dataflow, Cloud Storage, Bigtable para series. |

### Pasos de migración

1. Dar identidad por dispositivo con certificados y rotación, no una credencial compartida.
2. Sustituir la cola SQLite por un transporte con particiones y grupos de consumo.
3. Decidir la retención según cuánto se quiere poder rehacer.
4. Agregar en el borde lo que no aporte valor en crudo.

### Qué vigilar

- Una credencial compartida entre miles de dispositivos es imposible de revocar selectivamente.
- La factura de datos móviles suele superar a la de cómputo: el tamaño del mensaje importa.
- Actualizar el firmware de la flota es un proyecto en sí mismo; el formato del mensaje debe ser compatible hacia atrás.

## 8. Qué está simulado

La mensajería es **una cola SQLite local**. No hay broker, ni particiones, ni grupos de consumo, ni rebalanceo, ni replicación, ni entrega garantizada entre nodos. El conector MQTT opcional sí usa un broker real, pero no se ha ejecutado aquí.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 11 --profile demo
```

Resultado esperado:

- 6 mensajes en Bronze
- 6 en Silver
- posición final 5
- transporte: cola SQLite durable (local)

Simulación paso a paso en el navegador: [`materiales/simulaciones/11-iot.html`](../../../materiales/simulaciones/11-iot.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
