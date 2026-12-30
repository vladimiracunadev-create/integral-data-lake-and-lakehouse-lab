# Caso 06 — Integración SQL

![Esquema de flujo](../../diagrams/06.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/06-integracion-sql.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/06-integracion-sql.pdf) · [simulación interactiva](../../../materiales/simulaciones/06-integracion-sql.html)

## Problema y alcance
Cinco fuentes Silver del laboratorio inicial.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Cinco fuentes Silver del laboratorio inicial.
2. **Adquisición:** Cargar Parquet a SQLite y aplicar SQL analítico; preagregar cada hecho al grano día/ruta.
3. **Raw / Bronze / Silver:** Conservar fuentes y contratos; Silver mantiene pagos, eventos, observaciones, tarjetas y rutas separados.
4. **Gold y consumo:** Vista daily_route_metrics y CSV.
5. **Verificación de resultados:** DEMO: $2350 CLP conciliados; REAL: $232500 CLP conciliados sobre 300 pagos.
6. **Recuperación y prueba negativa:** Unir hechos directamente y comparar el sobreconteo; revisar referencias faltantes.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 06 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 06 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: $2350 CLP conciliados; REAL: $232500 CLP conciliados sobre 300 pagos.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
DW o SQL de Lakehouse; DuckDB, Trino, Power BI, Spark SQL.

## Conceptos y terminología
Grain, fact, dimension, join, aggregate, KPI, ELT, reconciliation.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
