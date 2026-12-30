# Caso 10 — Extracción SQL incremental — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Incremental**.

Una base operativa de activos crece cada día. Releerla entera es caro y lento; releerla «desde la última fecha» pierde filas en silencio cuando varias comparten el mismo instante. La solución es un cursor compuesto.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/10.svg](../../diagrams/10.svg) |
| Presentación | [`materiales/ppt/10-sql-incremental.pptx`](../../../materiales/ppt/10-sql-incremental.pptx) |
| Guía para novatos | [`materiales/pdf/10-sql-incremental.pdf`](../../../materiales/pdf/10-sql-incremental.pdf) |
| Simulación interactiva | [`materiales/simulaciones/10-sql-incremental.html`](../../../materiales/simulaciones/10-sql-incremental.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Por qué un cursor por fecha sola pierde filas y no se nota hasta mucho después.
- Cursor compuesto `(updated_at, id)`: orden total y reanudación exacta.
- Paginación con tamaño de lote y confirmación del cursor al final.
- Diferencia entre extracción incremental y captura de cambios.
- Por qué el cursor se guarda fuera del proceso.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Consulta** | `SELECT` paginado con condición sobre `(updated_at, id)` mayor que el cursor guardado, ordenado por esa misma pareja. |
| **Raw** | Cada lote de consulta se conserva con su posición. |
| **Bronze** | Un registro por fila, con el número de lote y la posición dentro del lote. |
| **Silver** | Instantánea de activos validada contra contrato. |
| **Control** | El cursor se guarda sólo al terminar la publicación, igual que en el caso 03. |
| **Gold** | Conteo de activos por estado. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| SQLite | Base operativa de origen, con consultas reales. |
| SQL con cursor compuesto | Orden total y reanudación sin pérdidas. |
| JSON de control | Persistencia del cursor entre ejecuciones. |
| PyArrow | Contrato e instantánea en Parquet. |

### Hardware y dimensionamiento

El coste real es el índice: sin un índice sobre `(updated_at, id)` la consulta escanea la tabla entera en cada lote y el incremental sale más caro que la carga completa.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Airbyte, Fivetran en modo incremental | Cursor gestionado por el conector. |
| dbt snapshots | Materializar el historial de cambios como dimensión lenta. |
| Debezium | Cuando hace falta capturar bajas, que el cursor por fecha nunca ve. |
| Réplica de lectura | Para no cargar la base de producción con la extracción. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 10 --profile demo
```

Extrae 6 filas y guarda el cursor.

**Mayor volumen**

```bash
uv run python -m advanced_lab 10 --profile real
```

180 filas; cursor final visible en la salida.

**Ver el cursor**

```bash
cat runs/demo/control/10-cursor.json 2>/dev/null || ls runs/demo/control/
```

La pareja (fecha, id) confirmada.

## 5. Problemas conocidos y cómo se abordan

### Dos filas comparten el mismo instante

**Por qué ocurre.** Con cursor por fecha sola, `WHERE updated_at > X` salta las filas restantes de ese instante. Se pierden sin error.

**Cómo se aborda.** Cursor compuesto `(updated_at, id)` y comparación lexicográfica; es justo lo que implementa este caso.

### El incremental no ve las bajas

**Por qué ocurre.** Una fila borrada deja de aparecer en la consulta y el destino conserva un fantasma.

**Cómo se aborda.** Borrado lógico con marca en origen, o pasar a CDC por registro de transacciones.

### El reloj del origen se mueve

**Por qué ocurre.** Un ajuste de hora o una zona distinta hace que el cursor salte hacia atrás o hacia delante.

**Cómo se aborda.** Usar una columna monótona generada por la base, no la hora del cliente.

### Sin índice, el incremental es más caro

**Por qué ocurre.** Cada lote escanea la tabla completa.

**Cómo se aborda.** Índice sobre la pareja del cursor, verificado con el plan de ejecución.

### El cursor se guarda antes de publicar

**Por qué ocurre.** Un fallo entre ambos deja un hueco permanente.

**Cómo se aborda.** Guardar el cursor al final, asumiendo repetir el lote si hay caída.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Tablas de cambios nativas | Varios motores exponen ya el historial de cambios como una tabla consultable. | Maduro en Snowflake y Databricks. |
| Captura incremental sobre formatos de tabla | Iceberg y Delta permiten leer sólo las instantáneas nuevas. | Maduro. |
| dbt incremental con `merge` | Combinar lotes sin reescribir la tabla destino. | Maduro. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | Glue con marcadores de trabajo, S3 para los lotes, Athena para consultar. |
| Azure | Data Factory con marca de agua, ADLS Gen2, Synapse. |
| Google Cloud | Dataflow o Data Fusion, Cloud Storage, BigQuery. |

### Pasos de migración

1. Crear el índice del cursor en el origen antes de nada.
2. Externalizar el cursor a un almacén de estado del orquestador.
3. Leer de una réplica para no afectar a la operación.
4. Combinar los lotes en la tabla destino con una operación `merge`.

### Qué vigilar

- El marcador de trabajo gestionado es cómodo pero opaco: hay que saber reiniciarlo.
- Una recarga histórica compite con el incremental por los recursos del origen.
- Si el origen no tiene columna fiable de modificación, el incremental no es viable: hay que ir a CDC.

## 8. Qué está simulado

Nada en el mecanismo: la consulta, la paginación y el cursor son reales. El origen es SQLite en lugar de una base operativa de producción.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 10 --profile demo
```

Resultado esperado:

- 6 filas extraídas
- 6 en Silver
- cursor final (2026-12-02T00:00:00Z, A005)

Simulación paso a paso en el navegador: [`materiales/simulaciones/10-sql-incremental.html`](../../../materiales/simulaciones/10-sql-incremental.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
