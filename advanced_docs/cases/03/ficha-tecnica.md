# Caso 03 — SQL y captura de cambios (CDC) — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Incremental**.

Las tarjetas viven en una base relacional que cambia a cada rato. Copiar la tabla entera cada noche no escala y pierde el historial. CDC lee solo lo que cambió —altas, modificaciones y bajas— y avanza un punto de control.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/03.svg](../../diagrams/03.svg) |
| Presentación | [`materiales/ppt/03-cdc.pptx`](../../../materiales/ppt/03-cdc.pptx) |
| Guía para novatos | [`materiales/pdf/03-cdc.pdf`](../../../materiales/pdf/03-cdc.pdf) |
| Simulación interactiva | [`materiales/simulaciones/03-cdc.html`](../../../materiales/simulaciones/03-cdc.html) |
| Código | [`lake_lab/pipeline.py`](../../../lake_lab/pipeline.py) |

## 1. Qué contiene este caso

- Por qué una carga completa periódica pierde información y no escala.
- Qué es un punto de control y por qué se avanza después de publicar, nunca antes.
- Cómo se reconstruye el estado actual a partir de una secuencia de cambios.
- Por qué un DELETE debe viajar como evento y no como ausencia de fila.
- Diferencia entre CDC por registro de transacciones y CDC por disparadores.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Origen simulado** | Se crea una base SQLite con una tabla `cards` y disparadores que escriben cada I/U/D en una tabla-diario con número de secuencia. |
| **Extracción** | Se leen los cambios con secuencia mayor que el punto de control guardado. |
| **Raw** | La extracción se conserva como JSON: es el historial durable, aunque la tabla de origen se compacte. |
| **Bronze** | Un registro por cambio, con su operación y su secuencia. |
| **Silver** | Se reconstruye la instantánea aplicando los cambios en orden y quedándose con el último por clave; los DELETE eliminan la fila. |
| **Control** | Sólo cuando Silver está publicado se avanza el punto de control a la secuencia máxima. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| SQLite con disparadores | Simular la captura de cambios sin instalar un motor mayor. |
| `sqlite3` de la biblioteca estándar | Transacciones y consultas reales. |
| JSON | Formato durable del diario extraído. |
| PyArrow | Instantánea reconstruida en Parquet. |

### Hardware y dimensionamiento

Despreciable en local. En producción el CDC por registro de transacciones apenas carga la base de origen; el CDC por disparadores sí: cada escritura paga una escritura extra, y eso hay que medirlo antes de activarlo.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Debezium | Estándar de facto para CDC por log sobre PostgreSQL, MySQL, SQL Server y Oracle. |
| CDC nativo de SQL Server, replicación lógica de PostgreSQL, binlog de MySQL | Cuando basta el mecanismo del propio motor. |
| AWS DMS, Azure Data Factory, Datastream | CDC gestionado si no se quiere operar Kafka Connect. |
| Kafka + Kafka Connect | Transporte de los cambios con retención y varios consumidores. |

## 4. Puesta en marcha

**Primera ejecución**

```bash
uv run python -m lake_lab cdc --output lake_incremental
```

Extrae los 5 cambios y deja el punto de control en 5.

**Segunda ejecución**

```bash
uv run python -m lake_lab cdc --output lake_incremental
```

Extrae 0 cambios: así se comprueba la idempotencia.

**Extracción parcial**

```bash
uv run python -m lake_lab cdc --cdc-limit 2 --output lake_incremental
```

Simula un lote cortado a la mitad.

**Ver el control**

```bash
cat lake_incremental/control/cdc_checkpoint.json
```

La secuencia confirmada.

## 5. Problemas conocidos y cómo se abordan

### El punto de control se avanza antes de publicar

**Por qué ocurre.** Si el proceso cae entre avanzar el control y escribir Silver, esos cambios se pierden para siempre.

**Cómo se aborda.** Avanzar el control sólo tras confirmar la publicación; es la regla que implementa este caso.

### Los disparadores cargan la base de origen

**Por qué ocurre.** Cada escritura paga otra escritura en la tabla-diario y la latencia del sistema operativo sube.

**Cómo se aborda.** Preferir CDC por registro de transacciones; si no hay más remedio, medir el impacto y acotar las tablas.

### Se pierde un DELETE

**Por qué ocurre.** Si sólo se consultan filas existentes, la baja es invisible y el destino conserva un registro fantasma.

**Cómo se aborda.** Capturar la operación como evento explícito, con marca de borrado.

### Dos cambios comparten el mismo instante

**Por qué ocurre.** Ordenar por fecha de modificación mezcla el orden real y la reconstrucción queda mal.

**Cómo se aborda.** Ordenar por número de secuencia monótono, no por tiempo; el caso 10 desarrolla el cursor compuesto.

### El esquema de origen cambia

**Por qué ocurre.** Una columna nueva o renombrada rompe la interpretación del diario en marcha.

**Cómo se aborda.** Versionar el contrato y tratar la evolución como un despliegue coordinado, no como un accidente.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| CDC como producto de datos | Los cambios se publican con contrato y contrato de servicio, no como un volcado interno. | En adopción. |
| Debezium Server y motor embebido | CDC sin un clúster completo de Kafka Connect. | Maduro para despliegues pequeños. |
| Formatos de tabla con *merge on read* | Aplicar altas y bajas al lago sin reescribir la partición entera. | Maduro en Hudi e Iceberg; cambia la economía del CDC sobre un lago. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | DMS o Debezium sobre MSK, S3 para el diario, Glue para reconstruir la instantánea. |
| Azure | Data Factory con CDC o Debezium sobre Event Hubs, ADLS Gen2, Synapse. |
| Google Cloud | Datastream hacia Cloud Storage o BigQuery, Dataflow para la reconstrucción. |

### Pasos de migración

1. Habilitar replicación lógica en el motor de origen y crear un usuario de réplica con privilegios mínimos.
2. Publicar los cambios en un tema con retención suficiente para rehacer un lote.
3. Guardar el punto de control fuera del proceso, con el mismo orden de confirmación.
4. Reconstruir la instantánea con una operación de combinación sobre un formato de tabla transaccional.

### Qué vigilar

- La replicación lógica retiene segmentos de registro: un consumidor parado puede llenar el disco del servidor de origen.
- La instantánea inicial de una tabla grande es la parte cara y delicada de todo el proyecto.
- El orden sólo está garantizado dentro de una partición: si se reparte por clave, hay que elegir bien la clave.

## 8. Qué está simulado

El CDC es **simulado con disparadores**. Un Debezium real lee el registro de transacciones sin tocar la tabla de origen, no pierde cambios si el disparador falla y no añade coste de escritura. La diferencia es sustancial y se declara.

## 9. DEMO funcional

```bash
uv run python -m lake_lab cdc
```

Resultado esperado:

- 5 cambios extraídos
- 2 tarjetas vigentes en Silver
- punto de control en 5
- 1 modificación y 1 baja aplicadas

Simulación paso a paso en el navegador: [`materiales/simulaciones/03-cdc.html`](../../../materiales/simulaciones/03-cdc.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
