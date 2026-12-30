# Caso 07 — ERP y CRM — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Adquisición**.

Los pedidos están en el ERP, relacionales y normalizados; los clientes en el CRM, en JSON anidado. Integrarlos obliga a resolver identidad entre sistemas y a decidir qué dato personal no debe llegar nunca a la capa de consumo.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/07.svg](../../diagrams/07.svg) |
| Presentación | [`materiales/ppt/07-erp-crm.pptx`](../../../materiales/ppt/07-erp-crm.pptx) |
| Guía para novatos | [`materiales/pdf/07-erp-crm.pdf`](../../../materiales/pdf/07-erp-crm.pdf) |
| Simulación interactiva | [`materiales/simulaciones/07-erp-crm.html`](../../../materiales/simulaciones/07-erp-crm.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Cómo se captura cada sistema por separado, con su propio contrato y su propia cadencia.
- Resolución de identidad: unir por clave de cliente cuando cada sistema la escribe distinto.
- Aplanado de JSON anidado sin perder la estructura original.
- Minimización: el segmento viaja a Gold, el cliente no.
- Por qué una integración directa entre sistemas operacionales acaba siendo inmantenible.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **ERP** | `SELECT` real sobre SQLite con los pedidos; la extracción se conserva en Raw. |
| **CRM** | Exportación JSON con clientes anidados, capturada de forma independiente. |
| **Bronze** | Dos conjuntos separados, cada uno con su procedencia: no se mezclan en la captura. |
| **Resolución** | Se unen pedido y cliente por la clave de cliente, ya normalizada. |
| **Silver** | Pedido con su segmento; el identificador de cliente se queda aquí. |
| **Gold** | Ingresos por segmento. Ningún campo que identifique a una persona cruza a Gold. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| SQLite | Simular el ERP relacional con consultas auténticas. |
| `json` | Interpretar el export anidado del CRM. |
| PyArrow | Contrato de la tabla integrada. |

### Hardware y dimensionamiento

Despreciable aquí. En producción el límite lo pone el sistema de origen: una consulta pesada contra el ERP en horario laboral degrada la operación, y ese es el riesgo real a gestionar.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Fivetran, Airbyte, Stitch | Conectores mantenidos para SAP, Salesforce, Dynamics, HubSpot. |
| SAP Datasphere, Salesforce Data Cloud | Extracción nativa del propio proveedor. |
| Debezium sobre la base del ERP | Cuando se necesita incremental y el proveedor no lo ofrece. |
| MDM (gestión de datos maestros) | Cuando la identidad del cliente debe resolverse de forma canónica y gobernada. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 07 --profile demo
```

Captura las dos fuentes e integra.

**Instancia de mayor volumen**

```bash
uv run python -m advanced_lab 07 --profile real
```

366 pedidos, 360 integrados.

**Ver Gold**

```bash
cat runs/demo/gold/07-sales-by-segment.json
```

Ingresos por segmento, sin datos de cliente.

## 5. Problemas conocidos y cómo se abordan

### La extracción tumba el ERP

**Por qué ocurre.** Una consulta sin índice en hora punta bloquea tablas de la operación.

**Cómo se aborda.** Leer de una réplica, acotar la ventana e irse a incremental; nunca escanear la tabla entera en producción.

### La clave de cliente no coincide

**Por qué ocurre.** El ERP guarda `C-001`, el CRM `c001` y un tercero el correo electrónico.

**Cómo se aborda.** Normalizar la clave en Silver con una regla explícita y medir la tasa de coincidencia como indicador de calidad.

### El JSON anidado se aplana a ciegas

**Por qué ocurre.** Una lista de contactos convierte un pedido en cinco filas y multiplica los ingresos.

**Cómo se aborda.** Decidir el grano antes de aplanar y conservar el anidado original en Bronze.

### Llegan datos personales a Gold

**Por qué ocurre.** El aplanado arrastra nombre, correo y teléfono hasta el informe que ve todo el mundo.

**Cómo se aborda.** Minimizar por diseño: a Gold sólo llega el segmento. El caso 14 desarrolla la seudonimización.

### Los dos sistemas se contradicen

**Por qué ocurre.** El ERP dice que el pedido está cerrado y el CRM que sigue abierto.

**Cómo se aborda.** Declarar cuál es la fuente autoritativa por campo, y reportar las discrepancias en lugar de taparlas.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Zero-copy data sharing | Snowflake, Databricks y BigQuery comparten la tabla sin copiarla entre organizaciones. | Maduro dentro de un mismo proveedor. |
| Resolución de identidad probabilística | Casar entidades sin clave común con modelos de similitud. | Maduro, pero exige medir falsos positivos y gobernarlos. |
| Capa de acceso federada | Consultar el origen sin replicarlo, cuando la latencia lo permite. | En adopción; no sustituye a la ingesta para analítica pesada. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | AppFlow o DMS para extraer, S3 para Raw, Glue para integrar, Lake Formation para los permisos. |
| Azure | Data Factory con conectores SAP y Dynamics, ADLS Gen2, Purview para el catálogo. |
| Google Cloud | Datastream o Cloud Data Fusion, Cloud Storage, BigQuery con control por columna. |

### Pasos de migración

1. Sustituir la consulta directa por una réplica de lectura o por CDC.
2. Guardar cada extracción con su marca temporal y su hash.
3. Resolver la identidad en una tabla puente versionada, no en la consulta final.
4. Aplicar enmascarado por columna antes de exponer la tabla integrada.

### Qué vigilar

- Los conectores de SaaS tienen límites de tasa y modelos de licencia que condicionan la frecuencia.
- Los datos de cliente suelen caer bajo normativa de protección de datos: residencia, acceso y borrado dejan de ser opcionales.
- Un conector gestionado esconde la complejidad, pero su fallo sigue siendo tu incidencia.

## 8. Qué está simulado

El ERP y el CRM son **bases y archivos locales** que imitan su estructura; no hay SAP ni Salesforce, ni sus reglas de negocio, ni sus límites de API.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 07 --profile demo
```

Resultado esperado:

- 12 registros en Bronze
- 6 pedidos integrados en Silver
- 2 sistemas de origen
- $7.500 CLP en total

Simulación paso a paso en el navegador: [`materiales/simulaciones/07-erp-crm.html`](../../../materiales/simulaciones/07-erp-crm.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
