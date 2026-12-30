# Caso 19 — Recuperación RAG

![Esquema de flujo](../../diagrams/19.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/19-rag.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/19-rag.pdf) · [simulación interactiva](../../../materiales/simulaciones/19-rag.html)

## Problema y alcance
Documentos tipados de caso 18.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Documentos tipados de caso 18.
2. **Adquisición:** Tokenizar, vectorizar frecuencias, ranking coseno y seleccionar tres evidencias.
3. **Raw / Bronze / Silver:** Guardar consulta, documentos identificados y puntajes; mantener página y procedencia.
4. **Gold y consumo:** Respuesta extractiva y evidencias; generación LLM opcional Ollama.
5. **Verificación de resultados:** DEMO: corpus de 2 documentos; REAL: corpus de 3 documentos, recuperación ejecutable.
6. **Recuperación y prueba negativa:** Probar consulta sin soporte; exigir abstención y validar referencias, proteger contra instrucciones dentro de documentos.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 19 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 19 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: corpus de 2 documentos; REAL: corpus de 3 documentos, recuperación ejecutable.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Ollama opcional (LLM local); embeddings, pgvector, Qdrant, Milvus, Chroma; evaluar recuperación y atribución.

## Conceptos y terminología
RAG, retrieval, embeddings, vector search, cosine, top-k, BM25, hallucination, citation.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
