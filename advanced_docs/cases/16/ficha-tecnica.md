# Caso 16 — Data Warehouse y BI — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Explotación**.

El dato ya está limpio, pero una tabla no es un informe. Aquí se modela en estrella —hechos y dimensiones—, se declara el grano del hecho y se deja listo lo que una herramienta de BI puede importar sin reinterpretar nada.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/16.svg](../../diagrams/16.svg) |
| Presentación | [`materiales/ppt/16-dwh-bi.pptx`](../../../materiales/ppt/16-dwh-bi.pptx) |
| Guía para novatos | [`materiales/pdf/16-dwh-bi.pdf`](../../../materiales/pdf/16-dwh-bi.pdf) |
| Simulación interactiva | [`materiales/simulaciones/16-dwh-bi.html`](../../../materiales/simulaciones/16-dwh-bi.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Esquema en estrella: tabla de hechos, dimensiones y por qué se desnormaliza a propósito.
- El grano del hecho: una fila por pago, y qué implica eso al agregar.
- Dimensiones lentamente cambiantes: tipo 1 frente a tipo 2.
- Dimensión de fecha: por qué se construye y no se calcula al vuelo.
- Modelo semántico: una definición de métrica para todos los consumidores.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Carga** | Los pagos y la dimensión de rutas se cargan desde Parquet a SQLite. |
| **Modelo** | `fact_payment` con grano de un pago, más `dim_route` y `dim_date`. |
| **Validación** | Se comprueba que cada hecho tenga su dimensión y que el grano se respete. |
| **Indicadores** | Consultas SQL agregadas que materializan los indicadores. |
| **Exportación** | CSV de hechos y dimensiones con la forma que Power BI importa directamente. |
| **Gold** | Base SQLite, archivos de importación e indicadores. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| SQLite | Almacén analítico del laboratorio. |
| SQL | Modelado y cálculo de indicadores. |
| CSV | Formato de importación para la herramienta de BI. |
| PyArrow | Lectura de Silver. |

### Hardware y dimensionamiento

Un almacén se dimensiona por concurrencia y por volumen explorado, no por el tamaño de la tabla: cien analistas haciendo consultas abiertas pesan más que un lote nocturno enorme.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Snowflake, BigQuery, Redshift, Synapse, Fabric | Almacén en la nube con separación de cómputo y almacenamiento. |
| Power BI, Tableau, Looker, Metabase | Capa de visualización y modelo semántico. |
| dbt | Modelado en estrella versionado y probado. |
| DuckDB | La misma estrella en un nodo cuando el volumen lo permite. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 16 --profile demo
```

Construye la estrella y los indicadores.

**Mayor volumen**

```bash
uv run python -m advanced_lab 16 --profile real
```

300 hechos, $232.500 CLP.

**Ver los indicadores**

```bash
cat runs/demo/gold/16-kpis.csv
```

Los indicadores calculados.

**Importar en Power BI**

```bash
runs/demo/gold/16-powerbi-fact.csv y 16-powerbi-dim-route.csv
```

Importar ambos y relacionar por route_id.

## 5. Problemas conocidos y cómo se abordan

### Se mezcla el grano en la tabla de hechos

**Por qué ocurre.** Filas de pago y filas de resumen diario en la misma tabla: toda suma queda mal.

**Cómo se aborda.** Una tabla de hechos, un grano, declarado en la documentación del modelo.

### La dimensión se actualiza en sitio

**Por qué ocurre.** Se corrige el nombre de una ruta y los informes históricos cambian retroactivamente.

**Cómo se aborda.** Decidir tipo 1 o tipo 2 por atributo. **Este caso implementa tipo 1 y lo declara.**

### Un hecho se queda sin dimensión

**Por qué ocurre.** Una ruta nueva aún no está en la dimensión y el hecho desaparece de la unión interna.

**Cómo se aborda.** Miembro desconocido en la dimensión y recuento de huérfanos como indicador de calidad.

### Cada informe define la métrica a su manera

**Por qué ocurre.** «Ingreso» significa tres cosas distintas en tres paneles y la dirección deja de creer en ninguno.

**Cómo se aborda.** Modelo semántico único; la métrica se define una vez.

### El panel consulta el detalle en vivo

**Por qué ocurre.** Cada filtro lanza una consulta cara sobre millones de filas.

**Cómo se aborda.** Agregados materializados al grano de consulta y actualización programada.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Capa semántica independiente del BI | Las métricas se definen una vez y las consumen Power BI, notebooks y APIs por igual. | En rápida adopción. |
| Almacén directamente sobre el lago | Consultar Iceberg o Delta sin cargar previamente al almacén. | Maduro. |
| Análisis en lenguaje natural | Preguntas en lenguaje corriente sobre el modelo semántico. | Emergente; sólo fiable si el modelo semántico es sólido. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | Redshift o Athena, QuickSight, dbt para el modelado. |
| Azure | Synapse o Fabric, Power BI con modo directo, dbt. |
| Google Cloud | BigQuery, Looker con su capa semántica, dbt. |

### Pasos de migración

1. Trasladar el modelo en estrella a dbt con pruebas de unicidad y de relación.
2. Materializar incrementalmente la tabla de hechos por partición de fecha.
3. Publicar las métricas en la capa semántica, no en cada informe.
4. Configurar seguridad por fila antes de dar acceso.

### Qué vigilar

- En un almacén por consumo, un panel con actualización automática puede costar mucho dinero.
- La importación duplica el dato en la herramienta de BI: hay que gobernar también esa copia.
- La seguridad por fila se diseña con el modelo; añadirla después obliga a rehacerlo.

## 8. Qué está simulado

El almacén es **SQLite** y el BI es **un CSV listo para importar**. No hay modelo semántico, ni actualización programada, ni seguridad por fila, ni concurrencia de usuarios. Power BI no está instalado ni se ha ejecutado.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 16 --profile demo
```

Resultado esperado:

- 3 filas de hechos en DEMO (300 en REAL)
- $2.350 CLP en DEMO ($232.500 en REAL)
- archivos de importación para Power BI generados

Simulación paso a paso en el navegador: [`materiales/simulaciones/16-dwh-bi.html`](../../../materiales/simulaciones/16-dwh-bi.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
