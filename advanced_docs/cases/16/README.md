# Caso 16 — Data Warehouse y BI

![Esquema de flujo](../../diagrams/16.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/16-dwh-bi.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/16-dwh-bi.pdf) · [simulación interactiva](../../../materiales/simulaciones/16-dwh-bi.html)

## Problema y alcance
Pagos y dimensión de rutas desde Parquet.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Pagos y dimensión de rutas desde Parquet.
2. **Adquisición:** Cargar SQLite con esquema estrella; hechos por pago, dim_route y dim_date; consultas agregadas.
3. **Raw / Bronze / Silver:** Validar granularidad y relación dimensión→hecho; dimensión actual, no SCD2 implementado.
4. **Gold y consumo:** Base SQLite, archivos de importación Power BI y KPI SQL.
5. **Verificación de resultados:** DEMO: 3 pagos $2350; REAL: 300 pagos $232500.
6. **Recuperación y prueba negativa:** Comprobar cardinalidad y miembro desconocido; diseñar SCD2 con rangos de vigencia no superpuestos.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 16 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 16 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 3 pagos $2350; REAL: 300 pagos $232500.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Power BI Desktop: importar CSV y crear DAX; DuckDB/PostgreSQL opcionales; BigQuery, Snowflake, Redshift, Synapse.

## Conceptos y terminología
Data Warehouse, data mart, star/snowflake schema, dimension, fact, SCD1/SCD2, semantic model, DAX.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
