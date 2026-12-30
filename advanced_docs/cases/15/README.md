# Caso 15 — Orquestación y recuperación

![Esquema de flujo](../../diagrams/15.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/15-orquestacion.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/15-orquestacion.pdf) · [simulación interactiva](../../../materiales/simulaciones/15-orquestacion.html)

## Problema y alcance
Pedidos Silver; proceso de agregación en varias etapas.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Pedidos Silver; proceso de agregación en varias etapas.
2. **Adquisición:** DAG local extract→validate→publish; error transitorio inyectado, retry y registro de ejecución.
3. **Raw / Bronze / Silver:** Staging JSON, validación de clave y monto, publicación de total y log de estados.
4. **Gold y consumo:** Producto orquestado conciliable; registro auditado de retry.
5. **Verificación de resultados:** DEMO y REAL: 3 tareas, un fallo transitorio, una reejecución; datos de pedidos según perfil.
6. **Recuperación y prueba negativa:** Forzar error no transitorio; garantizar que publicar no ocurre si la dependencia falla.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 15 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 15 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO y REAL: 3 tareas, un fallo transitorio, una reejecución; datos de pedidos según perfil.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Airflow, Dagster, Prefect, Argo Workflows, dbt orchestration; implementar scheduler, alertas y backfill.

## Conceptos y terminología
DAG, task, dependency, retry, backoff, backfill, scheduler, run ID, checkpoint.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
