# Caso 21 — Serving y reverse ETL

![Esquema de flujo](../../diagrams/21.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/21-serving.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/21-serving.pdf) · [simulación interactiva](../../../materiales/simulaciones/21-serving.html)

## Problema y alcance
KPIs Gold de rutas.

## Recorrido de comienzo a fin
1. **Origen y contrato:** KPIs Gold de rutas.
2. **Adquisición:** Reverse ETL: UPSERT idempotente en CRM SQLite de laboratorio; lectura HTTP local del producto JSON.
3. **Raw / Bronze / Silver:** Guardar salida original, destino keyed por route_id, comprobar filas.
4. **Gold y consumo:** Producto JSON de servicio y tabla operacional.
5. **Verificación de resultados:** DEMO: 2 rutas; REAL: 5 rutas; escribir el mismo producto no duplica claves.
6. **Recuperación y prueba negativa:** Reejecutar, comparar destino, diseñar tombstones para rutas desaparecidas; no despliega API pública.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 21 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 21 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 2 rutas; REAL: 5 rutas; escribir el mismo producto no duplica claves.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
API Gateway, FastAPI, reverse ETL SaaS, data sharing, contratos y control de exposición.

## Conceptos y terminología
Data serving, reverse ETL, data product, idempotency, API, contract, CDC outbound.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
