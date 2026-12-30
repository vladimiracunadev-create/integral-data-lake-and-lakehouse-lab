# Caso 18 — Documentos no estructurados — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **No tabular**.

Los manuales de mantenimiento y los partes de operación son PDF y texto. No tienen filas ni columnas, pero contienen información valiosa. El reto es extraerla sin perder de dónde salió cada párrafo.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/18.svg](../../diagrams/18.svg) |
| Presentación | [`materiales/ppt/18-documentos.pptx`](../../../materiales/ppt/18-documentos.pptx) |
| Guía para novatos | [`materiales/pdf/18-documentos.pdf`](../../../materiales/pdf/18-documentos.pdf) |
| Simulación interactiva | [`materiales/simulaciones/18-documentos.html`](../../../materiales/simulaciones/18-documentos.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Qué significa que un dato sea no estructurado y por qué la procedencia importa más aún.
- PDF con capa de texto frente a PDF escaneado: por qué uno se lee y el otro necesita OCR.
- Extracción por página y conservación de la ubicación exacta.
- Por qué el tipo declarado de un archivo no basta y hay que comprobar el contenido.
- Troceado: por qué se corta un documento y cómo afecta a la recuperación posterior.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Captura** | Los bytes de cada documento se conservan íntegros en Raw con su hash. |
| **Extracción** | pypdf recorre el PDF página a página; el texto plano se lee como UTF-8. |
| **Bronze** | Un registro por página, con identificador de documento, número de página y ruta original. |
| **Silver** | Texto, página y procedencia validados contra contrato. |
| **Límite declarado** | Si el PDF no tiene capa de texto, la salida lo indica: `"ocr": "not performed"`. |
| **Gold** | Inventario de documentos y páginas, que alimenta el caso 19. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| pypdf | Extracción de texto por página de PDF reales. |
| Lectura UTF-8 | Documentos de texto plano. |
| `hashlib` | Identidad del documento. |
| PyArrow | Contrato del corpus. |

### Hardware y dimensionamiento

La extracción de texto es intensiva en CPU y el OCR mucho más: un escaneo de 300 páginas puede tardar minutos y pedir GPU si se usan modelos modernos. Ese es el factor que decide la arquitectura.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Tesseract | OCR de código abierto para documentos escaneados. |
| AWS Textract, Azure Document Intelligence, Google Document AI | OCR gestionado con comprensión de formularios y tablas. |
| Apache Tika | Extracción unificada de decenas de formatos ofimáticos. |
| Unstructured.io, Docling | Troceado con conciencia de la estructura del documento. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 18 --profile demo
```

Lee los PDF y el texto.

**Mayor volumen**

```bash
uv run python -m advanced_lab 18 --profile real
```

3 documentos, 6 páginas.

**Ver el inventario**

```bash
cat runs/demo/gold/18-document-inventory.json
```

Documentos, páginas y el aviso de OCR.

## 5. Problemas conocidos y cómo se abordan

### El PDF es un escaneo

**Por qué ocurre.** No tiene capa de texto; la extracción devuelve vacío sin error y el documento entra «procesado» pero inútil.

**Cómo se aborda.** Detectar el texto vacío, marcarlo y encaminarlo a OCR. **Este laboratorio no hace OCR y lo declara en su salida.**

### Se pierde la ubicación

**Por qué ocurre.** Se extrae todo el texto en una cadena y luego no se puede citar de dónde salió una afirmación.

**Cómo se aborda.** Conservar documento, página y posición desde Bronze: sin eso no hay atribución posible en el caso 19.

### La extensión miente

**Por qué ocurre.** Un `.pdf` que en realidad es una imagen, o un `.txt` en Latin-1.

**Cómo se aborda.** Comprobar el contenido real del archivo, no su nombre, y declarar la codificación.

### El troceado parte una frase por la mitad

**Por qué ocurre.** Un corte por número de caracteres rompe el sentido y la recuperación empeora.

**Cómo se aborda.** Trocear por estructura (párrafo, sección) con solapamiento, no por longitud fija.

### Los documentos contienen datos personales

**Por qué ocurre.** Un parte de operación puede llevar nombres, matrículas o direcciones.

**Cómo se aborda.** Clasificar y detectar datos sensibles antes de indexar; el caso 14 cubre el mecanismo.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Modelos de comprensión de documentos | Entienden tablas, formularios y disposición, no sólo texto corrido. | Maduro en servicios gestionados. |
| Troceado con conciencia de estructura | Mejora notablemente la recuperación frente al corte por longitud. | En rápida adopción. |
| Modelos multimodales | Interpretan la página como imagen y texto a la vez, sin OCR previo. | Emergente; caro pero muy prometedor para documentos difíciles. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | S3 para los binarios, Textract para OCR, OpenSearch para el índice. |
| Azure | Blob Storage, Document Intelligence, AI Search. |
| Google Cloud | Cloud Storage, Document AI, Vertex AI Search. |

### Pasos de migración

1. Guardar el binario original y tratarlo siempre como la fuente de verdad.
2. Encaminar a OCR lo que no tenga capa de texto, en lugar de dejarlo vacío.
3. Conservar documento, página y posición en cada fragmento extraído.
4. Clasificar datos sensibles antes de indexar el contenido.

### Qué vigilar

- El OCR se factura por página: un corpus histórico grande es una partida de coste a planificar.
- Los documentos suelen ser lo más sensible de una organización: el control de acceso es prioritario.
- La calidad del OCR condiciona todo lo que venga después; conviene medirla con un conjunto de referencia.

## 8. Qué está simulado

**No hay OCR.** Los PDF del laboratorio tienen capa de texto y pypdf los lee de verdad; un escaneo quedaría vacío y el propio caso lo declara.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 18 --profile demo
```

Resultado esperado:

- 2 documentos en DEMO (3 en REAL)
- 3 páginas extraídas
- aviso explícito: OCR no realizado

Simulación paso a paso en el navegador: [`materiales/simulaciones/18-documentos.html`](../../../materiales/simulaciones/18-documentos.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
