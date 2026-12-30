# Caso 13 — Lakehouse y versiones de tabla — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Almacenamiento**.

Negocio detecta que una corrección cambia los totales de ayer. ¿Se sobrescribe y se pierde lo anterior, o se publica una versión nueva y se conserva la anterior? Esta es la pregunta que responde un formato de tabla.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/13.svg](../../diagrams/13.svg) |
| Presentación | [`materiales/ppt/13-lakehouse.pptx`](../../../materiales/ppt/13-lakehouse.pptx) |
| Guía para novatos | [`materiales/pdf/13-lakehouse.pdf`](../../../materiales/pdf/13-lakehouse.pdf) |
| Simulación interactiva | [`materiales/simulaciones/13-lakehouse.html`](../../../materiales/simulaciones/13-lakehouse.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Qué añade un formato de tabla sobre un montón de archivos Parquet.
- Qué es una instantánea y en qué consiste la consulta histórica.
- Publicación atómica mediante puntero: los lectores no ven escrituras a medias.
- Por qué ACID multi-escritor es un problema distinto y mucho más difícil.
- Mantenimiento: compactación, limpieza de versiones y coste del historial.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Versión 0** | Se publica el Parquet inicial de pedidos y se registra su hash. |
| **Corrección** | Se aplica el cambio de negocio y se escribe la versión 1 como archivo nuevo, sin tocar el anterior. |
| **Puntero** | Un archivo de puntero indica cuál es la versión vigente; cambiarlo es la publicación. |
| **Historial** | Se conserva el manifiesto de versiones con hash y número de filas. |
| **Comparación** | Se calculan las diferencias de totales entre v0 y v1. |
| **Gold** | Historial de instantáneas y diferencias. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| Parquet | Cada versión es un conjunto inmutable de archivos. |
| Puntero en archivo JSON | Publicación atómica dentro del supuesto de un único escritor. |
| `hashlib` | Identidad verificable de cada versión. |

### Hardware y dimensionamiento

El historial cuesta espacio: conservar N versiones de una tabla multiplica el almacenamiento. La política de retención es una decisión económica, no técnica.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Delta Lake | ACID, consulta histórica y evolución de esquema; el ecosistema de Databricks. |
| Apache Iceberg | Formato abierto con evolución de partición y amplio soporte de motores. |
| Apache Hudi | Fuerte en cargas con muchas actualizaciones y *merge on read*. |
| Catálogos: Unity, Polaris, Nessie, Glue | Quien arbitra las confirmaciones entre varios escritores. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 13 --profile demo
```

Publica v0 y v1 con su puntero.

**Ver el historial**

```bash
cat runs/demo/gold/13-versions.json
```

Versiones, hashes y diferencias.

**Probar Delta real**

```bash
uv run --with deltalake python optional/real_connectors.py delta runs/real/silver/07/part.parquet
```

Confirmación y consulta histórica reales; requiere instalación, no ejecutado aquí.

## 5. Problemas conocidos y cómo se abordan

### Se sobrescribe la tabla

**Por qué ocurre.** La corrección pisa el dato anterior y ya no se puede reconstruir el informe de ayer ni explicar por qué cambió.

**Cómo se aborda.** Versionar: escribir archivos nuevos y mover el puntero; nunca sobrescribir en sitio.

### Un lector ve la tabla a medias

**Por qué ocurre.** La escritura directa deja archivos visibles antes de terminar y una consulta devuelve datos incompletos.

**Cómo se aborda.** Publicación atómica por puntero o confirmación transaccional del formato de tabla.

### Dos escritores a la vez

**Por qué ocurre.** Sin árbitro, el segundo pisa al primero y se pierden confirmaciones.

**Cómo se aborda.** Catálogo con control de concurrencia optimista. **Este caso no lo resuelve: asume un único escritor.**

### El historial crece sin control

**Por qué ocurre.** Guardar todas las versiones multiplica la factura.

**Cómo se aborda.** Retención declarada y limpieza periódica, sabiendo que eso limita hasta dónde se puede volver atrás.

### La consulta histórica se usa como copia de seguridad

**Por qué ocurre.** No lo es: la limpieza borra las versiones antiguas.

**Cómo se aborda.** Copias de seguridad aparte, con su propia política y su prueba de restauración.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Apache Iceberg v3 | Vectores de borrado y actualizaciones más eficientes sobre el lago. | En adopción. |
| Delta UniForm e interoperabilidad de formatos | Una tabla legible como Delta, Iceberg y Hudi a la vez. | En adopción; reduce el riesgo de quedar atado a un formato. |
| Catálogos abiertos (Polaris, Nessie) | Control de confirmaciones y ramas sobre el lago, estilo control de versiones. | En adopción. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | S3 con Iceberg en Glue Catalog, Athena y EMR como motores. |
| Azure | ADLS Gen2 con Delta en Unity Catalog, Databricks o Fabric. |
| Google Cloud | Cloud Storage con Iceberg en BigLake, BigQuery como motor. |

### Pasos de migración

1. Sustituir el puntero propio por el registro de confirmaciones del formato de tabla.
2. Registrar la tabla en un catálogo que arbitre la concurrencia.
3. Definir retención de instantáneas y programar la limpieza.
4. Programar compactación para que el historial no degrade la lectura.

### Qué vigilar

- La limpieza rompe la consulta histórica más allá de la retención: hay que anunciarlo a los consumidores.
- La concurrencia optimista hace fallar confirmaciones bajo contención: el escritor debe reintentar.
- Migrar de un formato a otro es un proyecto, no un cambio de configuración.

## 8. Qué está simulado

El lakehouse es **un puntero de versión en un archivo, con un único escritor**. No hay ACID multi-escritor, ni resolución de conflictos, ni aislamiento de instantánea real, ni compactación coordinada. Es la simulación que más se diferencia de su equivalente real.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 13 --profile demo
```

Resultado esperado:

- 2 versiones publicadas
- versión vigente: 1
- alcance transaccional: puntero en un archivo, un escritor

Simulación paso a paso en el navegador: [`materiales/simulaciones/13-lakehouse.html`](../../../materiales/simulaciones/13-lakehouse.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
