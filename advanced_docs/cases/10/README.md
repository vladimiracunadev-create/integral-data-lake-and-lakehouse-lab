# Caso 10 — SQL incremental

![Esquema de flujo](../../diagrams/10.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/10-sql-incremental.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/10-sql-incremental.pdf) · [simulación interactiva](../../../materiales/simulaciones/10-sql-incremental.html)

## Problema y alcance
Base SQLite operativa de activos con fechas que comparten timestamp.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Base SQLite operativa de activos con fechas que comparten timestamp.
2. **Adquisición:** SELECT paginado mediante cursor compuesto (updated_at,id), en lugar de fecha sola.
3. **Raw / Bronze / Silver:** Conservar lotes de consulta; Bronze posición; Silver snapshot; guardar cursor de control al terminar.
4. **Gold y consumo:** Conteo de activos por estado.
5. **Verificación de resultados:** DEMO: 6 activos; REAL: 180 activos; cursor compuesto evita omisiones por empates en un recorrido.
6. **Recuperación y prueba negativa:** Modificar fecha hacia atrás o borrar fila: explicar por qué cursor de timestamp no basta; esta implementación reconstruye desde cero.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 10 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 10 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 6 activos; REAL: 180 activos; cursor compuesto evita omisiones por empates en un recorrido.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Motor SQL Server/PostgreSQL/MySQL; poner checkpoint durable entre ejecuciones y CDC para deletes.

## Conceptos y terminología
High-water mark, composite cursor, keyset pagination, incremental extraction, delete capture.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
