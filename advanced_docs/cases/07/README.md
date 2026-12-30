# Caso 07 — ERP / CRM

![Esquema de flujo](../../diagrams/07.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/07-erp-crm.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/07-erp-crm.pdf) · [simulación interactiva](../../../materiales/simulaciones/07-erp-crm.html)

## Problema y alcance
ERP con pedidos relacionales + CRM con clientes JSON anidado.

## Recorrido de comienzo a fin
1. **Origen y contrato:** ERP con pedidos relacionales + CRM con clientes JSON anidado.
2. **Adquisición:** SELECT SQLite real y exportación CRM; captura independiente por fuente.
3. **Raw / Bronze / Silver:** Raw de las dos extracciones; Bronze con metadatos; Silver integra pedido con segmento usando clave cliente.
4. **Gold y consumo:** Ingresos por segmento, no exposición de cliente en Gold.
5. **Verificación de resultados:** DEMO: 6 pedidos; REAL: 360 pedidos, ambos con dos sistemas.
6. **Recuperación y prueba negativa:** Quitar cliente del CRM y decidir cuarentena o miembro desconocido; reconciliar el total.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 07 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 07 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 6 pedidos; REAL: 360 pedidos, ambos con dos sistemas.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Adaptador PostgreSQL opcional, conectores SaaS autorizados: Salesforce, Odoo, SAP, Dynamics; no provistos.

## Conceptos y terminología
ERP, CRM, SaaS, master data, crosswalk, nested documents, MDM, surrogate key.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
