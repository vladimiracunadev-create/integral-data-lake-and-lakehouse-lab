# Caso 14 — Gobierno, seguridad y calidad

![Esquema de flujo](../../diagrams/14.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/14-gobierno.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/14-gobierno.pdf) · [simulación interactiva](../../../materiales/simulaciones/14-gobierno.html)

## Problema y alcance
Pagos Silver; identificadores de tarjetas ficticias.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Pagos Silver; identificadores de tarjetas ficticias.
2. **Adquisición:** Leer contrato y huella upstream, pseudonimizar con HMAC y evaluar política de roles local.
3. **Raw / Bronze / Silver:** Producir catálogo, linaje, reglas unique/nonnegative y evidencia de acceso simulado.
4. **Gold y consumo:** Reporte de calidad y tabla pseudonimizada.
5. **Verificación de resultados:** DEMO: 3 pagos; REAL: 300 pagos; mismas reglas y tokens.
6. **Recuperación y prueba negativa:** Intentar acceso no permitido en política simulada; aclarar que no aplica ACL de sistema ni anonimiza de forma irreversible.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 14 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 14 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 3 pagos; REAL: 300 pagos; mismas reglas y tokens.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
OpenLineage/Marquez, OpenMetadata, DataHub, Purview, Glue Catalog, Great Expectations/Soda, IAM/KMS.

## Conceptos y terminología
Data governance, catalog, metadata, lineage, RBAC, ABAC, PII, HMAC, data masking, DQ, SLA.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
