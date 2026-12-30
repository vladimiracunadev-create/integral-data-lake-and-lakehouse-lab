# Caso 01 — Archivo CSV

![Esquema de flujo](../../diagrams/01.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/01-csv.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/01-csv.pdf) · [simulación interactiva](../../../materiales/simulaciones/01-csv.html)

## Problema y alcance
Datos de pagos CSV exportados por recaudación.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Datos de pagos CSV exportados por recaudación.
2. **Adquisición:** Batch de archivo completo: leer bytes, checksum SHA-256, parser CSV.
3. **Raw / Bronze / Silver:** Conservar CSV; Bronze incluye fila y origen; validar payment_id, timestamp UTC y monto; convertir a Parquet.
4. **Gold y consumo:** Reconciliar monto, filas aceptadas y rechazadas; consulta SQL.
5. **Verificación de resultados:** DEMO: 5 filas, 3 válidas; REAL: 302 filas, 300 válidas.
6. **Recuperación y prueba negativa:** Repetir entrega, cambiar separador o introducir monto inválido.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 01 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 01 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 5 filas, 3 válidas; REAL: 302 filas, 300 válidas.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
SFTP/FTPS, carga S3/MinIO o transferencia gestionada; publicar archivo cerrado, no uno todavía en escritura.

## Conceptos y terminología
Batch, archivo incremental, codificación, delimitador, data contract, idempotencia.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
