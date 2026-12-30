# Caso 06 — Integración SQL y capa Gold — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Explotación**.

Cinco fuentes ya validadas tienen que convertirse en una tabla que alguien pueda leer y creer. Aquí está el error más caro de todo el oficio: unir tablas de grano distinto y multiplicar los hechos sin darse cuenta.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/06.svg](../../diagrams/06.svg) |
| Presentación | [`materiales/ppt/06-integracion-sql.pptx`](../../../materiales/ppt/06-integracion-sql.pptx) |
| Guía para novatos | [`materiales/pdf/06-integracion-sql.pdf`](../../../materiales/pdf/06-integracion-sql.pdf) |
| Simulación interactiva | [`materiales/simulaciones/06-integracion-sql.html`](../../../materiales/simulaciones/06-integracion-sql.html) |
| Código | [`lake_lab/pipeline.py`](../../../lake_lab/pipeline.py) |

## 1. Qué contiene este caso

- Qué es el grano de una tabla y por qué se declara antes de escribir la consulta.
- Por qué unir dos tablas de hechos multiplica filas y falsea los totales.
- Preagregar cada hecho a su grano común antes de unir.
- Cómo se trata un hecho que referencia una dimensión ya no vigente.
- Qué es reconciliar y por qué un producto Gold sin reconciliación no es fiable.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Carga** | Los cinco Parquet Silver se cargan a SQLite como tablas separadas; no se mezclan antes de tiempo. |
| **Preagregación** | Cada hecho —pagos, abordajes, observaciones— se agrega por su cuenta al grano día/ruta. |
| **Unión** | Sólo entonces se unen los agregados entre sí y con la dimensión de rutas. |
| **Integridad referencial** | Un pago cuya tarjeta ya no está vigente se cuenta igual: el hecho histórico no se borra, se reporta aparte. |
| **Gold** | La vista `daily_route_metrics` y su exportación CSV. |
| **Reconciliación** | La suma de ingresos de Gold se compara con la suma de los pagos aceptados en Silver. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| SQLite | Motor analítico suficiente para el volumen del laboratorio. |
| SQL (`sql/gold.sql`) | La lógica de negocio vive en SQL legible, no escondida en código. |
| PyArrow | Puente entre Parquet y el motor. |

### Hardware y dimensionamiento

SQLite rinde bien hasta algunos GB en un solo nodo. A partir de ahí el cuello es el disco y la falta de ejecución en paralelo: ahí entran DuckDB, un almacén columnar o un motor distribuido.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| dbt | Modelar Gold como transformaciones versionadas, documentadas y probadas. |
| DuckDB | La misma analítica en un nodo, con ejecución vectorizada y lectura directa de Parquet. |
| BigQuery, Snowflake, Redshift, Synapse | Cuando el volumen o la concurrencia superan un nodo. |
| Apache Spark | Transformación distribuida sobre el lago. |

## 4. Puesta en marcha

**Ejecutar todo**

```bash
uv run python -m lake_lab all
```

Los seis casos en orden; Gold necesita los anteriores.

**Consultar Gold**

```bash
uv run python -c "import sqlite3; c=sqlite3.connect('lake/gold/analytics.sqlite'); print(c.execute('SELECT * FROM daily_route_metrics').fetchall())"
```

La tabla final.

**Ver el CSV**

```bash
cat lake/gold/daily_route_metrics.csv
```

La exportación para quien no usa SQL.

**Leer la consulta**

```bash
cat sql/gold.sql
```

La regla de negocio, legible.

## 5. Problemas conocidos y cómo se abordan

### Se unen dos tablas de hechos directamente

**Por qué ocurre.** Un día con 2 pagos y 3 abordajes produce 6 filas y duplica los ingresos. Es el error más frecuente y más caro del oficio.

**Cómo se aborda.** Preagregar cada hecho a su grano antes de unir; es exactamente lo que hace este caso.

### Un hecho apunta a una dimensión caducada

**Por qué ocurre.** El pago existe pero su tarjeta ya se dio de baja.

**Cómo se aborda.** No borrar el hecho: contarlo y reportar la excepción (`payments_without_current_card`).

### La zona horaria se aplica después de agrupar

**Por qué ocurre.** Se agrupa en UTC y se rotula en hora local: los días quedan corridos y nadie lo nota hasta el cierre de mes.

**Cómo se aborda.** Convertir a la zona de negocio antes de agrupar y declararlo en el contrato del producto.

### Un día sin hechos desaparece

**Por qué ocurre.** La unión interna elimina las rutas sin actividad y el informe parece tener huecos.

**Cómo se aborda.** Decidir explícitamente si se muestran ceros o se omiten, y documentarlo.

### Nadie reconcilia

**Por qué ocurre.** Gold publica un total que no cuadra con Silver y la confianza se pierde de golpe.

**Cómo se aborda.** Comparar siempre el producto contra su origen y publicar el resultado de esa comparación.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Capa semántica | El grano y las métricas se definen una vez y todos los consumidores heredan la misma definición. | En rápida adopción. |
| Productos de datos con contrato | Gold deja de ser una tabla y pasa a ser un producto con responsable, contrato de servicio y versión. | En adopción. |
| Tablas materializadas incrementales | Recalcular sólo las particiones afectadas en lugar de toda la tabla. | Maduro en dbt y en los formatos de tabla. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | Athena o Redshift sobre S3, dbt para el modelado, QuickSight para el consumo. |
| Azure | Synapse o Fabric, dbt, Power BI. |
| Google Cloud | BigQuery, dbt, Looker. |

### Pasos de migración

1. Trasladar `sql/gold.sql` a modelos dbt con sus pruebas de unicidad y de no nulos.
2. Declarar el grano y las claves en la documentación del modelo, no en un comentario.
3. Materializar incrementalmente por partición de fecha.
4. Publicar la reconciliación como una prueba que falla el despliegue si no cuadra.

### Qué vigilar

- En un almacén por consumo, una consulta mal escrita cuesta dinero de verdad.
- La capa semántica debe ser única: dos definiciones de «ingreso» destruyen la confianza.
- Los permisos a nivel de fila se diseñan junto con el modelo, no después.

## 8. Qué está simulado

Nada: Parquet, SQL y SQLite son reales. Lo que no hay es ejecución distribuida ni concurrencia de varios escritores.

## 9. DEMO funcional

```bash
uv run python -m lake_lab gold
```

Resultado esperado:

- R01: 2 pagos, $1.600, ocupación media 25
- R02: 1 pago, $750, ocupación media 12
- 1 pago sin tarjeta vigente, reportado aparte

Simulación paso a paso en el navegador: [`materiales/simulaciones/06-integracion-sql.html`](../../../materiales/simulaciones/06-integracion-sql.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
