# Caso 18 — Documentos no estructurados

![Esquema de flujo](../../diagrams/18.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/18-documentos.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/18-documentos.pdf) · [simulación interactiva](../../../materiales/simulaciones/18-documentos.html)

## Problema y alcance
PDF de mantenimiento/operación y archivo de texto.

## Recorrido de comienzo a fin
1. **Origen y contrato:** PDF de mantenimiento/operación y archivo de texto.
2. **Adquisición:** Conservar bytes; extracción PDF por página con pypdf y lectura texto UTF-8.
3. **Raw / Bronze / Silver:** Bronze conserva identidades y ubicación; Silver texto, página y ruta original.
4. **Gold y consumo:** Inventario de documentos y páginas para RAG.
5. **Verificación de resultados:** DEMO: 2 documentos; REAL: 3 documentos, 6 páginas/unidades de texto.
6. **Recuperación y prueba negativa:** Probar PDF escaneado en una copia; no confundir extracción vacía con documento inexistente.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 18 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 18 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 2 documentos; REAL: 3 documentos, 6 páginas/unidades de texto.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
OCR Tesseract, Textract, Document Intelligence; almacenamiento binario, MIME y controles de privacidad; no OCR implementado.

## Conceptos y terminología
Unstructured, OCR, extraction, MIME, document ID, chunk, provenance.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
