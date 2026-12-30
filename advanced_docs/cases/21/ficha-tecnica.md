# Caso 21 — Serving y reverse ETL — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Explotación**.

Los indicadores ya calculados tienen que volver a los sistemas operacionales donde se usan: el CRM, una API, un panel. Devolver el dato al origen es la última milla, y es donde una escritura repetida puede hacer daño de verdad.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/21.svg](../../diagrams/21.svg) |
| Presentación | [`materiales/ppt/21-serving.pptx`](../../../materiales/ppt/21-serving.pptx) |
| Guía para novatos | [`materiales/pdf/21-serving.pdf`](../../../materiales/pdf/21-serving.pdf) |
| Simulación interactiva | [`materiales/simulaciones/21-serving.html`](../../../materiales/simulaciones/21-serving.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Qué es reverse ETL y por qué el dato analítico vuelve al sistema operacional.
- Idempotencia en la escritura: por qué se usa inserción-o-actualización y no inserción.
- Servir un producto de datos por HTTP con contrato explícito.
- Control de exposición: qué se publica, a quién y con qué garantía.
- Por qué escribir en un sistema operacional es más delicado que leerlo.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Producto** | Los indicadores por ruta se publican como JSON con su contrato. |
| **Servicio HTTP** | Se levanta un servidor local real en `127.0.0.1` que sirve el producto. |
| **Reverse ETL** | Se escribe en un CRM SQLite de laboratorio mediante inserción-o-actualización por `route_id`. |
| **Idempotencia** | Repetir la escritura deja el mismo número de filas: la clave manda. |
| **Comprobación** | Se cuentan las filas escritas y se comparan con el producto. |
| **Gold** | Producto JSON servido y tabla operacional actualizada. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| `http.server` | Servicio HTTP real del producto. |
| SQLite con `INSERT … ON CONFLICT` | Escritura idempotente por clave. |
| JSON | Formato del producto con su contrato. |

### Hardware y dimensionamiento

El servicio se dimensiona por concurrencia y latencia, no por volumen. El reverse ETL, por los límites de la API de destino: muchos CRM admiten unas pocas llamadas por segundo, y eso marca el ritmo.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| FastAPI tras un proxy inverso | Servir productos de datos con contrato y validación. |
| API Gateway, APIM, Cloud Endpoints | Exposición gestionada con autenticación y límite de tasa. |
| Hightouch, Census | Reverse ETL como servicio hacia CRM y herramientas de negocio. |
| Compartición de datos (Snowflake, Delta Sharing) | Compartir sin copiar, cuando el consumidor está en la misma plataforma. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 21 --profile demo
```

Sirve el producto y escribe en el CRM.

**Mayor volumen**

```bash
uv run python -m advanced_lab 21 --profile real
```

5 filas escritas por clave.

**Ver el producto**

```bash
cat runs/demo/gold/21-data-product.json
```

El JSON servido.

**Ver el destino**

```bash
ls runs/demo/serving/
```

La tabla operacional resultante.

## 5. Problemas conocidos y cómo se abordan

### La escritura no es idempotente

**Por qué ocurre.** Un reintento duplica contactos o registros en el CRM, y limpiarlo es un trabajo manual costoso.

**Cómo se aborda.** Inserción-o-actualización por clave de negocio; es lo que implementa este caso.

### Se satura la API del destino

**Por qué ocurre.** El volcado masivo supera el límite de tasa y el destino empieza a rechazar.

**Cómo se aborda.** Lotes, límite de tasa en origen y escritura sólo de lo que cambió.

### Se sobrescribe un dato que el usuario editó

**Por qué ocurre.** El analítico pisa un campo que alguien corrigió a mano en el CRM.

**Cómo se aborda.** Declarar qué campos son autoritativos del lado analítico y no tocar el resto.

### El producto cambia de forma sin avisar

**Por qué ocurre.** Se renombra un campo y el consumidor se rompe en producción.

**Cómo se aborda.** Contrato versionado y periodo de compatibilidad antes de retirar la versión anterior.

### Se expone de más

**Por qué ocurre.** El producto incluye campos que ese consumidor no debería ver.

**Cómo se aborda.** Vista por consumidor y revisión de exposición, no una única tabla para todos.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Delta Sharing y compartición sin copia | El consumidor lee la tabla sin que se duplique el dato. | Maduro dentro de plataformas compatibles. |
| Productos de datos con contrato y contrato de servicio | El producto declara frescura, disponibilidad y responsable. | En adopción. |
| CDC de salida desde el lago | Publicar sólo los cambios hacia el operacional en lugar de volcar todo. | En adopción; reduce drásticamente el coste de la última milla. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | API Gateway con Lambda, DynamoDB como capa de servicio, AppFlow hacia el CRM. |
| Azure | API Management con Functions, Cosmos DB, Data Factory hacia Dynamics. |
| Google Cloud | Cloud Run, Firestore, conectores hacia el destino operacional. |

### Pasos de migración

1. Publicar el producto tras una pasarela con autenticación y límite de tasa.
2. Versionar el contrato y anunciar la retirada con antelación.
3. Escribir sólo los registros que cambiaron, no el conjunto entero.
4. Registrar cada escritura para poder auditar y revertir.

### Qué vigilar

- Escribir en un sistema operacional puede disparar automatismos de negocio: avisos, correos, flujos de trabajo.
- Una reversión no es trivial: conviene poder deshacer un volcado antes de hacerlo.
- El contrato de servicio del producto obliga a vigilar su frescura, no sólo su corrección.

## 8. Qué está simulado

El HTTP y la escritura idempotente son **reales** en local. El «CRM» es una base SQLite: no hay API de terceros, ni límite de tasa, ni automatismos de negocio, que es justo lo que hace delicada la última milla.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 21 --profile demo
```

Resultado esperado:

- 2 filas escritas en DEMO (5 en REAL)
- servicio HTTP local activo
- repetir la ejecución no duplica filas

Simulación paso a paso en el navegador: [`materiales/simulaciones/21-serving.html`](../../../materiales/simulaciones/21-serving.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
