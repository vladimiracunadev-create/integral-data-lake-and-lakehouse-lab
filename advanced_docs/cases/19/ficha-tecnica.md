# Caso 19 — Recuperación y RAG — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **No tabular**.

Alguien pregunta en lenguaje corriente y el sistema debe encontrar los párrafos pertinentes del corpus y responder citando la fuente. La parte difícil no es generar la respuesta: es recuperar bien y poder demostrar de dónde salió.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/19.svg](../../diagrams/19.svg) |
| Presentación | [`materiales/ppt/19-rag.pptx`](../../../materiales/ppt/19-rag.pptx) |
| Guía para novatos | [`materiales/pdf/19-rag.pdf`](../../../materiales/pdf/19-rag.pdf) |
| Simulación interactiva | [`materiales/simulaciones/19-rag.html`](../../../materiales/simulaciones/19-rag.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Qué es la generación aumentada por recuperación y qué problema resuelve.
- Vectorización por frecuencia de términos y similitud coseno: el mecanismo base.
- Diferencia entre búsqueda léxica (BM25) y búsqueda semántica con embeddings.
- Por qué la atribución de la fuente es obligatoria y no un adorno.
- Alucinación: por qué ocurre y por qué recuperar bien la reduce pero no la elimina.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Corpus** | Se parte de los documentos tipados del caso 18, con su página y procedencia. |
| **Vectorización** | Se tokeniza y se construye el vector de frecuencias de términos de cada fragmento. |
| **Recuperación** | Se ordena por similitud coseno con la consulta y se seleccionan las tres mejores evidencias. |
| **Respuesta** | Respuesta extractiva: se devuelven los fragmentos recuperados, no texto inventado. |
| **Trazabilidad** | Se guarda la consulta, los documentos identificados y su puntuación. |
| **Generación opcional** | El conector de Ollama permitiría redactar con un modelo local; **no se ha ejecutado aquí**. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| Tokenización y frecuencias propias | Mecanismo transparente, sin dependencias. |
| Similitud coseno | Ordenación por pertinencia. |
| JSON | Consulta, evidencias y puntuaciones. |

### Hardware y dimensionamiento

La frecuencia de términos corre en cualquier equipo. Los embeddings modernos piden GPU para indexar grandes volúmenes, y una base vectorial con millones de vectores necesita memoria abundante.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| pgvector, Qdrant, Milvus, Chroma, Weaviate | Bases de datos vectoriales con índices aproximados. |
| OpenSearch y Elasticsearch | Búsqueda híbrida: léxica y vectorial combinadas. |
| Modelos de embeddings | Representación semántica muy superior a la frecuencia de términos. |
| Ollama, vLLM | Servicio de modelos de lenguaje propio cuando el dato no puede salir. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 19 --profile demo
```

Recupera las tres evidencias.

**Ver el resultado**

```bash
cat runs/demo/gold/19-retrieval.json
```

Consulta, evidencias y puntuaciones.

**Generación con Ollama**

```bash
uv run python optional/real_connectors.py ollama runs/real/gold/19-retrieval.json
```

Requiere Ollama en local; no ejecutado aquí.

## 5. Problemas conocidos y cómo se abordan

### La respuesta no cita la fuente

**Por qué ocurre.** El usuario no puede verificarla y el sistema deja de ser auditable.

**Cómo se aborda.** Devolver siempre documento, página y fragmento; es lo que permite la procedencia del caso 18.

### La frecuencia de términos no capta sinónimos

**Por qué ocurre.** Preguntar por «avería» no encuentra el párrafo que dice «falla».

**Cómo se aborda.** Embeddings semánticos o búsqueda híbrida. **Este caso usa frecuencia de términos y lo declara.**

### Se recupera mal y el modelo rellena

**Por qué ocurre.** Con evidencias malas, un modelo generativo inventa con total aplomo.

**Cómo se aborda.** Medir la recuperación antes de añadir generación, y negarse a responder sin evidencia suficiente.

### El troceado rompe el contexto

**Por qué ocurre.** El fragmento recuperado no contiene la frase que da sentido a la respuesta.

**Cómo se aborda.** Trocear por estructura con solapamiento y devolver contexto alrededor del fragmento.

### El índice se queda obsoleto

**Por qué ocurre.** El documento cambia y el índice sigue devolviendo la versión antigua.

**Cómo se aborda.** Reindexar al cambiar el origen y versionar el índice junto con el corpus.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Búsqueda híbrida con reordenación | Combinar léxica y semántica y reordenar con un modelo mejora mucho la precisión. | Maduro. |
| RAG con grafos | Usar relaciones entre entidades para responder preguntas que un fragmento suelto no resuelve. | Emergente. |
| Marcos de evaluación de RAG | Medir fidelidad, pertinencia y atribución en lugar de confiar en la impresión. | En rápida adopción; imprescindible antes de producción. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | Bedrock Knowledge Bases, OpenSearch Serverless, S3 para el corpus. |
| Azure | AI Search con vectorial, Azure OpenAI, Blob Storage. |
| Google Cloud | Vertex AI Search, Cloud Storage, embeddings gestionados. |

### Pasos de migración

1. Sustituir la frecuencia de términos por embeddings y una base vectorial.
2. Añadir búsqueda híbrida y una fase de reordenación.
3. Conservar la atribución de extremo a extremo, desde el fragmento hasta la respuesta.
4. Montar un conjunto de evaluación antes de exponer el sistema a usuarios.

### Qué vigilar

- Enviar documentos a un modelo gestionado es sacar datos de la organización: hay que revisarlo legalmente.
- El coste crece con el número de fragmentos enviados en cada consulta.
- Los permisos del usuario deben aplicarse a la recuperación: nadie debe recuperar lo que no puede leer.

## 8. Qué está simulado

La recuperación es **por frecuencia de términos con similitud coseno**, no por embeddings semánticos; no hay base vectorial ni índice aproximado. La generación con modelo de lenguaje es opcional y **no se ha ejecutado**.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 19 --profile demo
```

Resultado esperado:

- 3 evidencias recuperadas
- método: coseno sobre frecuencia de términos
- cada evidencia con su documento y página

Simulación paso a paso en el navegador: [`materiales/simulaciones/19-rag.html`](../../../materiales/simulaciones/19-rag.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
