# Caso 15 — Orquestación y recuperación — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Gobierno**.

Un proceso de varias etapas falla en la segunda. ¿Se repite todo? ¿Se queda a medias? ¿Alguien se entera? Orquestar es declarar las dependencias y decidir, antes de que falle, qué pasa cuando falle.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/15.svg](../../diagrams/15.svg) |
| Presentación | [`materiales/ppt/15-orquestacion.pptx`](../../../materiales/ppt/15-orquestacion.pptx) |
| Guía para novatos | [`materiales/pdf/15-orquestacion.pdf`](../../../materiales/pdf/15-orquestacion.pdf) |
| Simulación interactiva | [`materiales/simulaciones/15-orquestacion.html`](../../../materiales/simulaciones/15-orquestacion.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Qué es un grafo dirigido acíclico de tareas y por qué se declara la dependencia, no el orden.
- Reintento con espera creciente: qué errores conviene reintentar y cuáles no.
- Diferencia entre tarea idempotente y tarea que no se puede repetir.
- Recarga histórica: rehacer un periodo pasado sin romper lo ya publicado.
- Por qué el estado de la ejecución tiene que sobrevivir a la caída del proceso.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Grafo** | Tres etapas encadenadas: extraer → validar → publicar. |
| **Fallo inyectado** | La etapa de validación falla la primera vez con un error transitorio deliberado. |
| **Reintento** | Se reintenta la etapa fallida y se registra el intento; el resto no se repite. |
| **Preparación** | Los resultados intermedios se dejan en JSON de preparación, no en el destino final. |
| **Publicación** | Sólo al final se publica el total, de forma que un fallo intermedio no deja producto a medias. |
| **Registro** | Se guarda el estado de cada etapa y el número de reintentos. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| Python con control de excepciones | Grafo y reintentos explícitos, sin dependencias. |
| JSON | Preparación intermedia y registro de ejecución. |
| PyArrow | Contrato del producto publicado. |

### Hardware y dimensionamiento

El orquestador casi no consume; lo que consume es lo que lanza. El riesgo real es de concurrencia: dos ejecuciones solapadas del mismo trabajo sobre el mismo destino.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Apache Airflow | El estándar más extendido; programación, reintentos y recarga histórica. |
| Dagster | Orientado a activos de datos, con tipado y linaje de primera clase. |
| Prefect, Argo Workflows | Alternativas ligeras o nativas de Kubernetes. |
| dbt Cloud, Step Functions, Data Factory | Orquestación gestionada integrada con el resto de la plataforma. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 15 --profile demo
```

Ejecuta el grafo con el fallo inyectado.

**Ver el registro**

```bash
cat runs/demo/gold/15-orchestrated-sales.json
```

Producto final y estado.

**Ver los estados**

```bash
ls runs/demo/orchestration/
```

Registro por etapa, con reintentos.

## 5. Problemas conocidos y cómo se abordan

### Se reintenta una tarea no idempotente

**Por qué ocurre.** El reintento duplica inserciones o vuelve a cobrar algo.

**Cómo se aborda.** Hacer idempotente cada tarea (clave lógica, combinación en vez de inserción) antes de permitir reintentos.

### Se reintenta un error permanente

**Por qué ocurre.** Un fallo de esquema se reintenta cinco veces con espera creciente y sólo retrasa la alerta.

**Cómo se aborda.** Distinguir error transitorio de permanente y fallar rápido en el segundo.

### El estado vive en memoria

**Por qué ocurre.** El proceso cae y nadie sabe qué etapas se completaron.

**Cómo se aborda.** Persistir el estado fuera del proceso; es lo que aporta un orquestador real frente a este caso.

### Dos ejecuciones se solapan

**Por qué ocurre.** El trabajo de hoy empieza antes de que acabe el de ayer y ambos escriben en el mismo destino.

**Cómo se aborda.** Exclusión mutua por conjunto de datos y límite de concurrencia por trabajo.

### La recarga histórica pisa lo bueno

**Por qué ocurre.** Rehacer un mes sobrescribe particiones correctas con datos parciales.

**Cómo se aborda.** Recarga por partición, idempotente, y publicación atómica al final.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Orquestación orientada a activos | Se declara el activo de datos que debe existir, no la tarea que hay que correr. | Maduro en Dagster; influyendo en todo el sector. |
| Ejecución dirigida por eventos | El trabajo arranca cuando llega el dato, no cuando marca el reloj. | En adopción. |
| Contratos de datos en la canalización | El incumplimiento del contrato detiene el grafo antes de publicar. | En adopción. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | Managed Workflows for Apache Airflow o Step Functions, con CloudWatch para alertas. |
| Azure | Data Factory o Databricks Workflows, con Monitor para alertas. |
| Google Cloud | Cloud Composer o Workflows, con Cloud Monitoring. |

### Pasos de migración

1. Trasladar el grafo a un orquestador con estado persistido y programación.
2. Declarar reintentos y tiempos límite por tarea, no de forma global.
3. Definir alertas sobre el retraso del producto, no sólo sobre el fallo de la tarea.
4. Habilitar recarga histórica por partición desde el primer día.

### Qué vigilar

- Un orquestador gestionado también se cae: el proceso debe poder reanudarse a mano.
- Los secretos de las tareas van al gestor de secretos, nunca a las variables del grafo.
- Demasiadas alertas equivalen a ninguna: alertar sobre el incumplimiento del contrato de servicio.

## 8. Qué está simulado

La orquestación es **en proceso**. No hay programador, ni estado persistido, ni aislamiento entre tareas, ni recarga histórica, ni alertas. Si el proceso muere, no queda nada que reanudar.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 15 --profile demo
```

Resultado esperado:

- 4 registros procesados
- 1 reintento registrado
- estado final: success

Simulación paso a paso en el navegador: [`materiales/simulaciones/15-orquestacion.html`](../../../materiales/simulaciones/15-orquestacion.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
