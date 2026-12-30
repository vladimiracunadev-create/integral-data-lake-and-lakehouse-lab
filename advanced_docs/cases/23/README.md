# Caso 23 — Caso integrador

![Esquema de flujo](../../diagrams/23.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/23-integrador.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/23-integrador.pdf) · [simulación interactiva](../../../materiales/simulaciones/23-integrador.html)

## Problema y alcance
Datos de recaudación, recorridos, incidentes, catálogos y paradas.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Datos de recaudación, recorridos, incidentes, catálogos y paradas.
2. **Adquisición:** Orquestar dependencias; integrar KPIs y conteos por route_id ya agregados.
3. **Raw / Bronze / Silver:** Conservar hechos/granos independientes, aplicar unión sin multiplicar; comprobar ingresos contra Gold inicial.
4. **Gold y consumo:** Control Tower CSV por ruta; reconciliación y lectura ejecutiva.
5. **Verificación de resultados:** DEMO: 2 rutas $2350; REAL: 5 rutas $232500.
6. **Recuperación y prueba negativa:** Inyectar un join incorrecto y verificar que la reconciliación detecta sobreconteo; añadir nueva fuente con contrato.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 23 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 23 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 2 rutas $2350; REAL: 5 rutas $232500.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Arquitectura medallion distribuida, herramientas a elección guiadas por requisitos, consumo BI y datos operacionales.

## Conceptos y terminología
Data product, control tower, semantic layer, reconciliation, medallion, lakehouse, interoperability.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
