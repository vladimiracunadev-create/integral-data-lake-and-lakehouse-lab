# 🎓 Materiales didácticos

Para cada uno de los **23 casos** hay cuatro materiales, generados desde una única
fuente de verdad —[`scripts/contenido.py`](../scripts/contenido.py)— y por tanto siempre
coherentes entre sí.

| Material | Qué es | Para quién |
|---|---|---|
| 📋 **Ficha técnica** | Contenido, implementación, tecnologías, puesta en marcha, problemas, tecnologías nuevas y migración a la nube | Quien ya programa y quiere el detalle |
| 📊 **Presentación** | 13 diapositivas con la misma estructura, listas para clase o exposición | Quien enseña o presenta |
| 📕 **Guía PDF** | 7 páginas que explican desde cero, sin dar nada por sabido | Quien empieza |
| 🧪 **Simulación** | Página interactiva: cada registro recorre Raw → Bronze → Silver → cuarentena → Gold, paso a paso | Quien quiere verlo antes de ejecutarlo |

> Las cuatro piezas se regeneran; **no se editan a mano**. Para cambiar su contenido se
> edita `scripts/contenido.py` y se ejecuta `scripts/build_all.py`.

## Las simulaciones

Cada simulación es **un archivo HTML autocontenido**: se abre con doble clic, sin
servidor, sin instalación y sin conexión. Muestra qué le ocurre a cada registro y por
qué, con los mismos conteos que produce la ejecución real.

→ **[Abrir el índice de simulaciones](simulaciones/index.html)**

## Catálogo

| Nº | Caso | Familia | Presentación | Guía | Simulación |
|---|---|---|---|---|---|
| 01 | [Archivo CSV](../advanced_docs/cases/01/ficha-tecnica.md) | Adquisición | [PPT](ppt/01-csv.pptx) | [PDF](pdf/01-csv.pdf) | [Simulación](simulaciones/01-csv.html) |
| 02 | [API REST paginada](../advanced_docs/cases/02/ficha-tecnica.md) | Adquisición | [PPT](ppt/02-api.pptx) | [PDF](pdf/02-api.pdf) | [Simulación](simulaciones/02-api.html) |
| 03 | [SQL y captura de cambios (CDC)](../advanced_docs/cases/03/ficha-tecnica.md) | Incremental | [PPT](ppt/03-cdc.pptx) | [PDF](pdf/03-cdc.pdf) | [Simulación](simulaciones/03-cdc.html) |
| 04 | [Eventos y flujo continuo](../advanced_docs/cases/04/ficha-tecnica.md) | Incremental | [PPT](ppt/04-stream.pptx) | [PDF](pdf/04-stream.pdf) | [Simulación](simulaciones/04-stream.html) |
| 05 | [Excel y evolución de esquema](../advanced_docs/cases/05/ficha-tecnica.md) | Almacenamiento | [PPT](ppt/05-excel.pptx) | [PDF](pdf/05-excel.pdf) | [Simulación](simulaciones/05-excel.html) |
| 06 | [Integración SQL y capa Gold](../advanced_docs/cases/06/ficha-tecnica.md) | Explotación | [PPT](ppt/06-integracion-sql.pptx) | [PDF](pdf/06-integracion-sql.pdf) | [Simulación](simulaciones/06-integracion-sql.html) |
| 07 | [ERP y CRM](../advanced_docs/cases/07/ficha-tecnica.md) | Adquisición | [PPT](ppt/07-erp-crm.pptx) | [PDF](pdf/07-erp-crm.pdf) | [Simulación](simulaciones/07-erp-crm.html) |
| 08 | [Formatos y archivos comprimidos](../advanced_docs/cases/08/ficha-tecnica.md) | Adquisición | [PPT](ppt/08-formatos.pptx) | [PDF](pdf/08-formatos.pdf) | [Simulación](simulaciones/08-formatos.html) |
| 09 | [API con webhook firmado](../advanced_docs/cases/09/ficha-tecnica.md) | Adquisición | [PPT](ppt/09-webhook.pptx) | [PDF](pdf/09-webhook.pdf) | [Simulación](simulaciones/09-webhook.html) |
| 10 | [Extracción SQL incremental](../advanced_docs/cases/10/ficha-tecnica.md) | Incremental | [PPT](ppt/10-sql-incremental.pptx) | [PDF](pdf/10-sql-incremental.pdf) | [Simulación](simulaciones/10-sql-incremental.html) |
| 11 | [IoT y mensajería](../advanced_docs/cases/11/ficha-tecnica.md) | Incremental | [PPT](ppt/11-iot.pptx) | [PDF](pdf/11-iot.pdf) | [Simulación](simulaciones/11-iot.html) |
| 12 | [Object storage, particiones y compactación](../advanced_docs/cases/12/ficha-tecnica.md) | Almacenamiento | [PPT](ppt/12-object-storage.pptx) | [PDF](pdf/12-object-storage.pdf) | [Simulación](simulaciones/12-object-storage.html) |
| 13 | [Lakehouse y versiones de tabla](../advanced_docs/cases/13/ficha-tecnica.md) | Almacenamiento | [PPT](ppt/13-lakehouse.pptx) | [PDF](pdf/13-lakehouse.pdf) | [Simulación](simulaciones/13-lakehouse.html) |
| 14 | [Gobierno, seguridad y calidad](../advanced_docs/cases/14/ficha-tecnica.md) | Gobierno | [PPT](ppt/14-gobierno.pptx) | [PDF](pdf/14-gobierno.pdf) | [Simulación](simulaciones/14-gobierno.html) |
| 15 | [Orquestación y recuperación](../advanced_docs/cases/15/ficha-tecnica.md) | Gobierno | [PPT](ppt/15-orquestacion.pptx) | [PDF](pdf/15-orquestacion.pdf) | [Simulación](simulaciones/15-orquestacion.html) |
| 16 | [Data Warehouse y BI](../advanced_docs/cases/16/ficha-tecnica.md) | Explotación | [PPT](ppt/16-dwh-bi.pptx) | [PDF](pdf/16-dwh-bi.pdf) | [Simulación](simulaciones/16-dwh-bi.html) |
| 17 | [Machine learning sobre datos del lago](../advanced_docs/cases/17/ficha-tecnica.md) | Explotación | [PPT](ppt/17-ml.pptx) | [PDF](pdf/17-ml.pdf) | [Simulación](simulaciones/17-ml.html) |
| 18 | [Documentos no estructurados](../advanced_docs/cases/18/ficha-tecnica.md) | No tabular | [PPT](ppt/18-documentos.pptx) | [PDF](pdf/18-documentos.pdf) | [Simulación](simulaciones/18-documentos.html) |
| 19 | [Recuperación y RAG](../advanced_docs/cases/19/ficha-tecnica.md) | No tabular | [PPT](ppt/19-rag.pptx) | [PDF](pdf/19-rag.pdf) | [Simulación](simulaciones/19-rag.html) |
| 20 | [Geodatos](../advanced_docs/cases/20/ficha-tecnica.md) | No tabular | [PPT](ppt/20-geodatos.pptx) | [PDF](pdf/20-geodatos.pdf) | [Simulación](simulaciones/20-geodatos.html) |
| 21 | [Serving y reverse ETL](../advanced_docs/cases/21/ficha-tecnica.md) | Explotación | [PPT](ppt/21-serving.pptx) | [PDF](pdf/21-serving.pdf) | [Simulación](simulaciones/21-serving.html) |
| 22 | [Logs y observabilidad](../advanced_docs/cases/22/ficha-tecnica.md) | Gobierno | [PPT](ppt/22-observabilidad.pptx) | [PDF](pdf/22-observabilidad.pdf) | [Simulación](simulaciones/22-observabilidad.html) |
| 23 | [Caso integrador: torre de control](../advanced_docs/cases/23/ficha-tecnica.md) | Integración | [PPT](ppt/23-integrador.pptx) | [PDF](pdf/23-integrador.pdf) | [Simulación](simulaciones/23-integrador.html) |

## Regenerar

```bash
uv run --with python-pptx --with reportlab python scripts/build_all.py
```

Las fichas y las simulaciones no necesitan dependencias externas; la presentación
requiere `python-pptx` y la guía PDF `reportlab`.

## Qué no cubren estos materiales

Explican el recorrido, las tecnologías y los problemas, y la simulación ilustra el
mecanismo. **No sustituyen a la ejecución**: el laboratorio real escribe archivos en
disco, y es ahí donde se comprueban los conteos. Tampoco describen un sistema en
producción: cada ficha declara explícitamente qué queda simulado, y el
[estado honesto](../docs/ESTADO.md) lo recoge mecanismo por mecanismo.

---

Contenido bajo [CC BY-NC-SA 4.0](../LICENSE-CONTENT.md) · generadores bajo [MIT](../LICENSE).
