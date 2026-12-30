# Caso 13 — Lakehouse y versiones

![Esquema de flujo](../../diagrams/13.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/13-lakehouse.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/13-lakehouse.pdf) · [simulación interactiva](../../../materiales/simulaciones/13-lakehouse.html)

## Problema y alcance
Pedidos Silver del ERP y corrección de negocio.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Pedidos Silver del ERP y corrección de negocio.
2. **Adquisición:** Crear v0/v1 de Parquet y publicar puntero de versión; comparar totales.
3. **Raw / Bronze / Silver:** Versiones localmente preservadas y manifiesto de hashes; no hay transacción multi-escritor.
4. **Gold y consumo:** Historial de snapshots y diferencias de totales.
5. **Verificación de resultados:** DEMO/REAL: dos versiones; v1 contiene una corrección adicional de $2500.
6. **Recuperación y prueba negativa:** Comparar v0/v1 y simular falla antes de publicar puntero; no confundir con ACID distribuido.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 13 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 13 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO/REAL: dos versiones; v1 contiene una corrección adicional de $2500.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Conector Delta Lake (delta-rs): commit append y time travel reales, opcional; Iceberg/Hudi como alternativas.

## Conceptos y terminología
Lakehouse, table format, ACID, snapshot, manifest, time travel, schema evolution, VACUUM.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
