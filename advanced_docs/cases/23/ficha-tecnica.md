# Caso 23 — Caso integrador: torre de control — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Integración**.

Todo lo anterior converge en un único producto por ruta: ingresos, incidentes, paradas y actividad. Es la prueba de fuego, porque obliga a unir hechos de granos distintos sin multiplicarlos y a cuadrar el total con el origen.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/23.svg](../../diagrams/23.svg) |
| Presentación | [`materiales/ppt/23-integrador.pptx`](../../../materiales/ppt/23-integrador.pptx) |
| Guía para novatos | [`materiales/pdf/23-integrador.pdf`](../../../materiales/pdf/23-integrador.pdf) |
| Simulación interactiva | [`materiales/simulaciones/23-integrador.html`](../../../materiales/simulaciones/23-integrador.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Cómo se componen productos de datos que vienen de casos independientes.
- Por qué cada hecho se preagrega a su grano antes de unirse con los demás.
- Reconciliación de extremo a extremo: el total de la torre contra el Gold inicial.
- Dependencias entre casos y qué significa que el orden de ejecución importe.
- Qué es una torre de control y qué debe poder responder de un vistazo.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Dependencias** | El CLI resuelve qué casos deben ejecutarse antes; la torre no inventa dato, consume productos ya publicados. |
| **Integración** | Se unen por `route_id` indicadores ya agregados: ingresos, incidentes, paradas y actividad. |
| **Grano** | Cada fuente llega ya al grano de ruta: la unión no multiplica filas. |
| **Reconciliación** | Los ingresos de la torre se comparan con el Gold de recaudación; la diferencia debe ser cero. |
| **Producto** | `23-control-tower.csv`, una fila por ruta, legible por dirección. |
| **Evidencia** | `23-reconciliation.json` publica el resultado de la comprobación. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| PyArrow y SQLite | Lectura de los productos y agregación final. |
| CSV | Formato del producto ejecutivo. |
| JSON | Evidencia de reconciliación. |

### Hardware y dimensionamiento

Despreciable en el laboratorio. En producción, lo que se dimensiona es la ventana: la torre debe estar lista antes de que alguien la mire, y eso es un compromiso de frescura, no de potencia.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Arquitectura medallion distribuida | Las mismas capas sobre almacenamiento de objetos y motores distribuidos. |
| dbt con pruebas de reconciliación | La comprobación de cuadre como prueba que bloquea el despliegue. |
| Capa semántica y BI | Consumo gobernado con una sola definición de cada métrica. |
| Malla de datos | Cuando cada dominio publica su producto y la torre los compone. |

## 4. Puesta en marcha

**Ejecutar todo**

```bash
uv run python -m advanced_lab all --profile demo
```

Los 23 casos en orden.

**Instancia de mayor volumen**

```bash
uv run python -m advanced_lab all --profile real
```

300 pagos, $232.500 CLP, 5 rutas.

**Ver la torre**

```bash
column -s, -t runs/real/gold/23-control-tower.csv | head
```

Una fila por ruta.

**Ver la reconciliación**

```bash
cat runs/demo/gold/23-reconciliation.json
```

La evidencia del cuadre.

## 5. Problemas conocidos y cómo se abordan

### Se unen productos de distinto grano

**Por qué ocurre.** Un producto por ruta y otro por ruta y día: la unión multiplica y los ingresos se inflan.

**Cómo se aborda.** Llevar cada fuente al grano de ruta antes de unir, y declararlo.

### No se reconcilia con el origen

**Por qué ocurre.** La torre publica un total que no cuadra con recaudación y la dirección pierde la confianza de golpe.

**Cómo se aborda.** Comparar siempre contra el Gold inicial y publicar la evidencia junto al producto.

### Una dependencia se ejecuta tarde

**Por qué ocurre.** La torre se construye con el producto de ayer de uno de los casos y nadie lo nota.

**Cómo se aborda.** Comprobar la frescura de cada insumo y fallar si alguno está obsoleto.

### Una ruta sin actividad desaparece

**Por qué ocurre.** La unión interna la elimina y la dirección cree que no existe.

**Cómo se aborda.** Partir del catálogo de rutas con unión externa y mostrar ceros explícitos.

### La torre crece sin control

**Por qué ocurre.** Cada petición añade una columna hasta que nadie sabe qué mira.

**Cómo se aborda.** Pocas métricas, bien definidas, con su responsable y su definición única.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Contratos entre productos de datos | Cada caso publica su contrato y la torre falla pronto si alguno lo incumple. | En adopción. |
| Observabilidad de datos sobre la composición | Vigilar frescura y volumen de cada insumo, no sólo el resultado final. | En rápida adopción. |
| Malla de datos con gobierno federado | Dominios autónomos que publican productos componibles. | En adopción; exige madurez organizativa más que tecnológica. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | S3 con Iceberg, Athena o EMR, dbt, QuickSight para la torre. |
| Azure | ADLS con Delta, Fabric o Databricks, dbt, Power BI. |
| Google Cloud | Cloud Storage con Iceberg, BigQuery, dbt, Looker. |

### Pasos de migración

1. Publicar cada caso como producto con contrato, responsable y frescura declarada.
2. Componer la torre a partir de contratos, no de rutas de archivos.
3. Convertir la reconciliación en una prueba que bloquea la publicación.
4. Exponer la torre en la capa semántica con una única definición de cada métrica.

### Qué vigilar

- Un producto compuesto hereda la peor frescura y la peor calidad de sus insumos.
- La dependencia entre dominios necesita acuerdos de servicio explícitos, no buena voluntad.
- El coste se multiplica al recalcular toda la cadena: conviene materializar por partes.

## 8. Qué está simulado

La composición y la reconciliación son **reales**. Lo simulado es lo que heredan los casos de origen: CDC por disparadores, cola SQLite, lakehouse con puntero, IAM evaluado en memoria.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab all --profile demo
```

Resultado esperado:

- DEMO: 3 pagos, $2.350 CLP, 2 rutas
- REAL: 300 pagos, $232.500 CLP, 5 rutas, 140 filas Gold
- reconciliación: cuadra

Simulación paso a paso en el navegador: [`materiales/simulaciones/23-integrador.html`](../../../materiales/simulaciones/23-integrador.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
