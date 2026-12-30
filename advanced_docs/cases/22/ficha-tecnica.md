# Caso 22 — Logs y observabilidad — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Gobierno**.

La propia plataforma de datos genera datos: registros de solicitudes, latencias y errores. Tratarlos como un caso más permite saber si el sistema funciona antes de que lo diga el usuario.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/22.svg](../../diagrams/22.svg) |
| Presentación | [`materiales/ppt/22-observabilidad.pptx`](../../../materiales/ppt/22-observabilidad.pptx) |
| Guía para novatos | [`materiales/pdf/22-observabilidad.pdf`](../../../materiales/pdf/22-observabilidad.pdf) |
| Simulación interactiva | [`materiales/simulaciones/22-observabilidad.html`](../../../materiales/simulaciones/22-observabilidad.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Registros, métricas y trazas: qué aporta cada señal y por qué no se sustituyen.
- Indicador, objetivo y acuerdo de nivel de servicio: la diferencia entre medir y comprometerse.
- Percentil 95 por rango más cercano: por qué la media esconde el problema.
- Identificador de correlación: seguir una solicitud a través de varios servicios.
- Por qué se alerta sobre el síntoma del usuario y no sobre la causa técnica.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Captura** | El archivo JSONL de registros se conserva íntegro en Raw. |
| **Interpretación** | Se extraen evento, código de estado y latencia de cada línea. |
| **Silver** | Tabla de eventos validada con su contrato. |
| **Indicadores** | Tasa de error y percentil 95 de latencia calculado por rango más cercano, sin interpolar. |
| **Gold** | Indicadores de nivel de servicio: solicitudes, errores y latencia. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| JSONL | Formato de registro estructurado, una entrada por línea. |
| Cálculo de percentiles propio | Percentil 95 por rango más cercano, explícito y reproducible. |
| PyArrow | Contrato de los eventos. |

### Hardware y dimensionamiento

Los registros suelen ser el conjunto más voluminoso de una plataforma: fácilmente más que los datos de negocio. El muestreo y la retención son decisiones de coste que hay que tomar pronto.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| OpenTelemetry | Estándar para instrumentar registros, métricas y trazas de una sola vez. |
| Prometheus y Grafana | Métricas y visualización; el par más extendido. |
| Loki, Elasticsearch, OpenSearch | Almacenamiento e indexación de registros. |
| Datadog, New Relic, Honeycomb | Observabilidad gestionada con correlación entre señales. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 22 --profile demo
```

Procesa los registros y calcula indicadores.

**Mayor volumen**

```bash
uv run python -m advanced_lab 22 --profile real
```

240 eventos, 35 errores, p95 de 95 ms.

**Ver los indicadores**

```bash
cat runs/demo/gold/22-sli.json
```

Solicitudes, errores y p95.

## 5. Problemas conocidos y cómo se abordan

### Se vigila la media de latencia

**Por qué ocurre.** La media sale estupenda mientras el 5 % de usuarios sufre esperas de segundos.

**Cómo se aborda.** Percentiles (p95, p99), que es lo que calcula este caso; la media casi nunca sirve.

### Los registros no están estructurados

**Por qué ocurre.** Texto libre que obliga a expresiones regulares frágiles y rompe el análisis al cambiar un mensaje.

**Cómo se aborda.** Registro estructurado con campos fijos desde el primer día.

### No hay identificador de correlación

**Por qué ocurre.** Una solicitud atraviesa cinco servicios y no hay forma de seguirla.

**Cómo se aborda.** Propagar un identificador de traza por todo el recorrido.

### Se alerta sobre la causa, no sobre el síntoma

**Por qué ocurre.** Cien alertas de CPU y ninguna que diga que el usuario no puede pagar.

**Cómo se aborda.** Alertar sobre el incumplimiento del objetivo de servicio y usar lo demás para diagnosticar.

### Se guarda todo para siempre

**Por qué ocurre.** El coste de los registros supera al del dato de negocio sin que nadie lo note.

**Cómo se aborda.** Muestreo, niveles de retención y agregación de lo antiguo a métricas.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| OpenTelemetry como estándar único | Una instrumentación para las tres señales, sin atarse a un proveedor. | Maduro y ya dominante. |
| Trazas con muestreo por cola | Guardar las trazas interesantes (lentas o con error) en vez de un porcentaje al azar. | Maduro. |
| Observabilidad de datos | Vigilar frescura, volumen y distribución de las tablas, no sólo la salud de los servicios. | En rápida adopción. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | CloudWatch con registros y métricas, X-Ray para trazas, OpenSearch para búsqueda. |
| Azure | Monitor, Application Insights, Log Analytics. |
| Google Cloud | Cloud Logging, Cloud Monitoring, Cloud Trace. |

### Pasos de migración

1. Instrumentar con OpenTelemetry en lugar de escribir registros a mano.
2. Definir los objetivos de servicio del producto de datos y alertar sobre ellos.
3. Separar retención: registros poco tiempo, métricas agregadas mucho tiempo.
4. Correlacionar la salud de los trabajos con la frescura de las tablas.

### Qué vigilar

- Los registros pueden contener datos personales: se clasifican y se retienen como cualquier otro dato.
- La facturación por volumen ingerido hace que un registro de depuración olvidado sea caro.
- Si falla el propio sistema de observabilidad, nadie se entera: conviene una señal mínima independiente.

## 8. Qué está simulado

Los registros son **un archivo sintético**; no hay instrumentación en vivo, ni métricas en tiempo real, ni trazas distribuidas, ni alertas. Prometheus y Grafana se citan como referencia, no están instalados.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 22 --profile demo
```

Resultado esperado:

- 8 eventos en DEMO (240 en REAL)
- 2 errores en DEMO (35 en REAL)
- p95 de 27 ms en DEMO (95 ms en REAL)

Simulación paso a paso en el navegador: [`materiales/simulaciones/22-observabilidad.html`](../../../materiales/simulaciones/22-observabilidad.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
