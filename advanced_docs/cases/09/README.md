# Caso 09 — API y webhook

![Esquema de flujo](../../diagrams/09.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/09-webhook.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/09-webhook.pdf) · [simulación interactiva](../../../materiales/simulaciones/09-webhook.html)

## Problema y alcance
Alertas operacionales recibidas por webhook y respuestas GraphQL/OData/SOAP.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Alertas operacionales recibidas por webhook y respuestas GraphQL/OData/SOAP.
2. **Adquisición:** Servidor HTTP real loopback: POST firmado HMAC; además parsear tres fixtures de respuesta.
3. **Raw / Bronze / Silver:** Conservar bytes aceptados; Bronze evento con procedencia; Silver ID único y tipo de alerta.
4. **Gold y consumo:** Conteo de alertas y fuente de incidentes para capstone.
5. **Verificación de resultados:** DEMO: 3 POST; REAL: 48 POST; tres formatos de respuesta adicionales por instancia.
6. **Recuperación y prueba negativa:** Prueba firma incorrecta (403), mismo evento repetido y respuesta sin campo obligatorio; endurecer validación antes de uso externo.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 09 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 09 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 3 POST; REAL: 48 POST; tres formatos de respuesta adicionales por instancia.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Adaptar cliente GraphQL/OData/SOAP real a contrato de proveedor autorizado. TLS, autenticación, replay protection y rate limiting.

## Conceptos y terminología
Webhook, push, pull, REST, GraphQL, OData, SOAP, HMAC, HTTP status.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
