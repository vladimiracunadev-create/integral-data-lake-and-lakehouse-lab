# Caso 02 — API REST

![Esquema de flujo](../../diagrams/02.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/02-api.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/02-api.pdf) · [simulación interactiva](../../../materiales/simulaciones/02-api.html)

## Problema y alcance
API de ocupación con páginas JSON.

## Recorrido de comienzo a fin
1. **Origen y contrato:** API de ocupación con páginas JSON.
2. **Adquisición:** Pull HTTP GET, cursor next, control de ciclo y timeout.
3. **Raw / Bronze / Silver:** Conservar respuesta por página; interpretar items; validar observation_id y tipo.
4. **Gold y consumo:** Media de ocupación por ruta/día.
5. **Verificación de resultados:** DEMO: fixtures de 2 páginas; REAL: servidor HTTP local, 10 páginas y 200 observaciones.
6. **Recuperación y prueba negativa:** Simular página duplicada, expiración de cursor, 429 y 5xx.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 02 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 02 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: fixtures de 2 páginas; REAL: servidor HTTP local, 10 páginas y 200 observaciones.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Proveedor API con OAuth2, API key, retries, rate limit, cursor durable; usar API autorizada.

## Conceptos y terminología
HTTP, REST, JSON, paginación, poll, retry, backoff, rate limit, idempotency key.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
