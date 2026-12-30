<div align="center">

# 🌊 Integral Data Lake and Lakehouse Lab

![Portada del laboratorio](assets/portada.svg)

## **23 casos · 46 instancias ejecutables · 31 esquemas · 92 materiales · 8 pruebas**

**Laboratorio práctico de ingeniería y arquitectura de datos en español.** Recorre el camino completo de un dato —desde el sistema que lo produce hasta un producto analítico, un modelo o una API— sobre la arquitectura Medallion (Raw, Bronze, Silver, Gold), con calidad, cuarentena, linaje, catálogo y recuperación. Todo se ejecuta en una máquina, sin cloud, sin Docker y sin clúster.

[![CI](https://github.com/vladimiracunadev-create/integral-data-lake-and-lakehouse-lab/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/vladimiracunadev-create/integral-data-lake-and-lakehouse-lab/actions/workflows/ci.yml)
[![Seguridad](https://github.com/vladimiracunadev-create/integral-data-lake-and-lakehouse-lab/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/vladimiracunadev-create/integral-data-lake-and-lakehouse-lab/actions/workflows/security.yml)

[![Versión](https://img.shields.io/badge/versión-0.1.0-0ea5e9?style=for-the-badge)](CHANGELOG.md)
[![Casos](https://img.shields.io/badge/casos-23-13385c?style=for-the-badge)](advanced_docs/INDEX.md)
[![Instancias](https://img.shields.io/badge/instancias-DEMO%20%2B%20REAL-38bdf8?style=for-the-badge)](docs/ESTADO.md)
[![Esquemas](https://img.shields.io/badge/esquemas-31%20SVG-2e8b57?style=for-the-badge)](advanced_docs/diagrams/index.html)
[![Sitio](https://img.shields.io/badge/sitio-23%20casos%20en%20línea-375C99?style=for-the-badge)](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/)
[![Idioma](https://img.shields.io/badge/idioma-español-f59e0b?style=for-the-badge)](README.md)
[![Contenido](https://img.shields.io/badge/contenido-CC%20BY--NC--SA%204.0-7c5cff?style=for-the-badge)](LICENSE-CONTENT.md)
[![Código](https://img.shields.io/badge/código-MIT-3fb950?style=for-the-badge)](LICENSE)

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![Apache Arrow](https://img.shields.io/badge/PyArrow-contratos%20y%20Parquet-1a4b8c?style=flat-square&logo=apachearrow&logoColor=white)](schemas/README.md)
[![Parquet](https://img.shields.io/badge/Parquet-zstd-50ABF1?style=flat-square&logo=apacheparquet&logoColor=white)](advanced_docs/cases/12/README.md)
[![SQLite](https://img.shields.io/badge/SQLite-CDC%20y%20Gold-003B57?style=flat-square&logo=sqlite&logoColor=white)](advanced_docs/cases/03/README.md)
[![uv](https://img.shields.io/badge/uv-entorno-DE5FE9?style=flat-square&logo=uv&logoColor=white)](INSTALL.md)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI-2088FF?style=flat-square&logo=githubactions&logoColor=white)](.github/workflows/ci.yml)

[👋 Empieza aquí](docs/EMPIEZA-AQUI.md) ·
[⚙️ Instalar](INSTALL.md) ·
[🌐 **Sitio del laboratorio**](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/) ·
[🧭 Los 23 casos](#️-los-23-casos) ·
[🖼️ Esquemas](advanced_docs/diagrams/index.html) ·
[🗺️ Tecnologías](advanced_docs/TECNOLOGIAS.md) ·
[🏛️ Arquitecturas](advanced_docs/ARQUITECTURAS.md) ·
[📚 Glosario](advanced_docs/GLOSARIO.md) ·
[✅ Evaluación](advanced_docs/EVALUACION.md) ·
[📊 Estado honesto](docs/ESTADO.md) ·
[❓ FAQ](docs/PREGUNTAS_FRECUENTES.md) ·
[🗺️ Roadmap](ROADMAP.md) ·
[🤝 Contribuir](CONTRIBUTING.md)

</div>

---

> [!IMPORTANT]
> **Versión 0.1.0 (inicial).** Los 23 casos están implementados y se ejecutan de extremo a extremo en sus dos instancias; las 8 pruebas pasan. Lo que **falta**: ejecutar con evidencia los 8 adaptadores de infraestructura externa, ampliar las pruebas negativas y de replay a cada caso avanzado, y medir costo y latencia. Consulta el [estado honesto](docs/ESTADO.md) y el [roadmap](ROADMAP.md).

> [!WARNING]
> **Lo simulado se declara como simulado.** El laboratorio no instala Kafka, Debezium, Delta Lake ni Power BI: simula CDC con *triggers*, la cola con SQLite/JSONL, el lakehouse con un puntero de versión y el IAM con políticas en JSON. Cada simulación se nombra en el código, en la salida y en la documentación. Confundir una cola SQLite con un broker distribuido es justo el error que este material intenta evitar. Todos los datos son sintéticos y el escenario de transporte público es **ficticio**.

## 🎯 Qué es esto

Un laboratorio **ejecutable, trazable y auditable** que responde a una pregunta concreta: *¿cómo llega un dato desde su sistema de origen y su formato original hasta una consulta analítica, y qué ocurre si algo falla por el camino?*

No se estudia memorizando un diagrama. Se estudia ejecutando el recorrido, abriendo los archivos que quedan en disco y comparando los conteos obtenidos con los que habías predicho.

![Esquema maestro del flujo](docs/diagrams/00-overview.svg)

- 📥 **Adquisición multiformato:** archivos delimitados, Excel, API paginada, webhook firmado, CDC, eventos, IoT, documentos PDF, geodatos y logs.
- 🧱 **Capas con responsabilidad explícita:** Raw conserva la captura con su `sha256=`; Bronze, los registros interpretados con procedencia; Silver, lo validado contra contrato; Gold, productos con regla y grano declarados.
- 🧪 **Calidad real:** validación, cuarentena con motivo, eventos tardíos, duplicados, evolución de esquema, *watermark*, checkpoint e idempotencia comprobada.
- 🏛️ **Gobierno:** catálogo, linaje, políticas de acceso simuladas, auditoría y reconciliación.
- 🗄️ **Almacenamiento:** Parquet con compresión `zstd`, particiones, compactación, versiones y snapshots.
- 📈 **Explotación:** Data Warehouse, BI, machine learning con separación temporal, recuperación RAG, serving y reverse ETL.
- 🔌 **Puente a producción:** 8 adaptadores para servicios reales que provisionas tú, con sus límites declarados.

<!-- CASOS:INICIO -->

## 🗂️ Los 23 casos

Cada caso tiene **su propia página**, con el esquema, la simulación corriendo en el navegador, la ficha completa y los enlaces al PDF, la presentación y el código.

> 🌐 **[Abrir el sitio del laboratorio](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/)** — ahí se ve todo sin descargar nada.

### Adquisición

| Nº | Caso | Qué resuelve | Página | Materiales |
|---|---|---|---|---|
| **01** | **Archivo CSV** | Recaudación exporta un archivo delimitado con los pagos del día. Es el caso más común y el que enseña el… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/01-csv.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/01-csv.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/01-csv.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/01-csv.pptx) · [📋 ficha](advanced_docs/cases/01/ficha-tecnica.md) |
| **02** | **API REST paginada** | Un servicio expone la ocupación de los buses en páginas JSON. Aquí el dato no llega: hay que ir a buscarlo,… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/02-api.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/02-api.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/02-api.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/02-api.pptx) · [📋 ficha](advanced_docs/cases/02/ficha-tecnica.md) |
| **07** | **ERP y CRM** | Los pedidos están en el ERP, relacionales y normalizados; los clientes en el CRM, en JSON anidado. Integrarlos… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/07-erp-crm.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/07-erp-crm.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/07-erp-crm.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/07-erp-crm.pptx) · [📋 ficha](advanced_docs/cases/07/ficha-tecnica.md) |
| **08** | **Formatos y archivos comprimidos** | Tres socios entregan lo mismo de tres maneras: XML, TSV dentro de un ZIP y texto de ancho fijo comprimido con… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/08-formatos.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/08-formatos.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/08-formatos.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/08-formatos.pptx) · [📋 ficha](advanced_docs/cases/08/ficha-tecnica.md) |
| **09** | **API con webhook firmado** | En vez de preguntar cada cinco minutos si hay novedades, el proveedor avisa. Eso invierte la responsabilidad:… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/09-webhook.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/09-webhook.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/09-webhook.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/09-webhook.pptx) · [📋 ficha](advanced_docs/cases/09/ficha-tecnica.md) |

### Incremental

| Nº | Caso | Qué resuelve | Página | Materiales |
|---|---|---|---|---|
| **03** | **SQL y captura de cambios (CDC)** | Las tarjetas viven en una base relacional que cambia a cada rato. Copiar la tabla entera cada noche no escala y… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/03-cdc.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/03-cdc.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/03-cdc.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/03-cdc.pptx) · [📋 ficha](advanced_docs/cases/03/ficha-tecnica.md) |
| **04** | **Eventos y flujo continuo** | Los validadores de los buses emiten un evento por cada abordaje. Los eventos llegan desordenados, a veces… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/04-stream.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/04-stream.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/04-stream.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/04-stream.pptx) · [📋 ficha](advanced_docs/cases/04/ficha-tecnica.md) |
| **10** | **Extracción SQL incremental** | Una base operativa de activos crece cada día. Releerla entera es caro y lento; releerla «desde la última fecha»… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/10-sql-incremental.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/10-sql-incremental.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/10-sql-incremental.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/10-sql-incremental.pptx) · [📋 ficha](advanced_docs/cases/10/ficha-tecnica.md) |
| **11** | **IoT y mensajería** | Los buses llevan sensores de temperatura que emiten sin parar. El dato es pequeño pero constante, la red es… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/11-iot.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/11-iot.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/11-iot.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/11-iot.pptx) · [📋 ficha](advanced_docs/cases/11/ficha-tecnica.md) |

### Almacenamiento

| Nº | Caso | Qué resuelve | Página | Materiales |
|---|---|---|---|---|
| **05** | **Excel y evolución de esquema** | El catálogo de rutas vive en una planilla que alguien mantiene a mano, y que ha cambiado de columnas entre… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/05-excel.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/05-excel.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/05-excel.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/05-excel.pptx) · [📋 ficha](advanced_docs/cases/05/ficha-tecnica.md) |
| **12** | **Object storage, particiones y compactación** | La telemetría ya validada hay que guardarla de forma que se pueda consultar sin leerlo todo. Aquí se decide… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/12-object-storage.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/12-object-storage.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/12-object-storage.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/12-object-storage.pptx) · [📋 ficha](advanced_docs/cases/12/ficha-tecnica.md) |
| **13** | **Lakehouse y versiones de tabla** | Negocio detecta que una corrección cambia los totales de ayer. ¿Se sobrescribe y se pierde lo anterior, o se… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/13-lakehouse.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/13-lakehouse.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/13-lakehouse.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/13-lakehouse.pptx) · [📋 ficha](advanced_docs/cases/13/ficha-tecnica.md) |

### Explotación

| Nº | Caso | Qué resuelve | Página | Materiales |
|---|---|---|---|---|
| **06** | **Integración SQL y capa Gold** | Cinco fuentes ya validadas tienen que convertirse en una tabla que alguien pueda leer y creer. Aquí está el… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/06-integracion-sql.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/06-integracion-sql.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/06-integracion-sql.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/06-integracion-sql.pptx) · [📋 ficha](advanced_docs/cases/06/ficha-tecnica.md) |
| **16** | **Data Warehouse y BI** | El dato ya está limpio, pero una tabla no es un informe. Aquí se modela en estrella —hechos y dimensiones—, se… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/16-dwh-bi.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/16-dwh-bi.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/16-dwh-bi.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/16-dwh-bi.pptx) · [📋 ficha](advanced_docs/cases/16/ficha-tecnica.md) |
| **17** | **Machine learning sobre datos del lago** | Con el histórico de demanda se ajusta un modelo y se predicen los días siguientes. Lo importante aquí no es el… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/17-ml.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/17-ml.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/17-ml.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/17-ml.pptx) · [📋 ficha](advanced_docs/cases/17/ficha-tecnica.md) |
| **21** | **Serving y reverse ETL** | Los indicadores ya calculados tienen que volver a los sistemas operacionales donde se usan: el CRM, una API, un… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/21-serving.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/21-serving.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/21-serving.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/21-serving.pptx) · [📋 ficha](advanced_docs/cases/21/ficha-tecnica.md) |

### Gobierno

| Nº | Caso | Qué resuelve | Página | Materiales |
|---|---|---|---|---|
| **14** | **Gobierno, seguridad y calidad** | Los pagos llevan identificadores de tarjeta. ¿Quién puede verlos? ¿De dónde salió esta tabla? ¿Cumple sus… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/14-gobierno.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/14-gobierno.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/14-gobierno.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/14-gobierno.pptx) · [📋 ficha](advanced_docs/cases/14/ficha-tecnica.md) |
| **15** | **Orquestación y recuperación** | Un proceso de varias etapas falla en la segunda. ¿Se repite todo? ¿Se queda a medias? ¿Alguien se entera?… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/15-orquestacion.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/15-orquestacion.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/15-orquestacion.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/15-orquestacion.pptx) · [📋 ficha](advanced_docs/cases/15/ficha-tecnica.md) |
| **22** | **Logs y observabilidad** | La propia plataforma de datos genera datos: registros de solicitudes, latencias y errores. Tratarlos como un… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/22-observabilidad.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/22-observabilidad.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/22-observabilidad.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/22-observabilidad.pptx) · [📋 ficha](advanced_docs/cases/22/ficha-tecnica.md) |

### No tabular

| Nº | Caso | Qué resuelve | Página | Materiales |
|---|---|---|---|---|
| **18** | **Documentos no estructurados** | Los manuales de mantenimiento y los partes de operación son PDF y texto. No tienen filas ni columnas, pero… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/18-documentos.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/18-documentos.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/18-documentos.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/18-documentos.pptx) · [📋 ficha](advanced_docs/cases/18/ficha-tecnica.md) |
| **19** | **Recuperación y RAG** | Alguien pregunta en lenguaje corriente y el sistema debe encontrar los párrafos pertinentes del corpus y… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/19-rag.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/19-rag.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/19-rag.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/19-rag.pptx) · [📋 ficha](advanced_docs/cases/19/ficha-tecnica.md) |
| **20** | **Geodatos** | Las paradas tienen coordenadas. Parece una tabla con dos números más, pero no lo es: el orden de los ejes, el… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/20-geodatos.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/20-geodatos.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/20-geodatos.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/20-geodatos.pptx) · [📋 ficha](advanced_docs/cases/20/ficha-tecnica.md) |

### Integración

| Nº | Caso | Qué resuelve | Página | Materiales |
|---|---|---|---|---|
| **23** | **Caso integrador: torre de control** | Todo lo anterior converge en un único producto por ruta: ingresos, incidentes, paradas y actividad. Es la… | [🌐 Ver caso](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/23-integrador.html) | [🧪 sim](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/23-integrador.html#simulacion) · [📕 pdf](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/pdf/23-integrador.pdf) · [📊 ppt](https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab/casos/ppt/23-integrador.pptx) · [📋 ficha](advanced_docs/cases/23/ficha-tecnica.md) |

### Qué trae cada caso

| Pieza | Qué es | Dónde se ve |
|---|---|---|
| 🖼️ **Esquema** | Diagrama de extremo a extremo, de origen a consumidor, con los controles de cada tramo | en la página del caso |
| 🧪 **Simulación** | Interactiva: cada registro recorre Raw → Bronze → Silver → cuarentena → Gold, paso a paso y con su motivo | en la página del caso |
| 📋 **Ficha técnica** | Contenido, implementación, software y hardware, puesta en marcha, problemas con causa y mitigación, tecnologías nuevas y migración a AWS, Azure y GCP | en la página del caso y en Markdown |
| 📕 **Guía PDF** | 7 páginas que explican desde cero, para quien empieza | PDF |
| 📊 **Presentación** | 13 diapositivas con la misma estructura, para clase | PPTX |
| ▶️ **DEMO y REAL** | Dos instancias ejecutables, con sus conteos verificados | línea de comandos |

<!-- CASOS:FIN -->

## 🚀 Comenzar

```bash
git clone https://github.com/vladimiracunadev-create/integral-data-lake-and-lakehouse-lab.git
cd integral-data-lake-and-lakehouse-lab
uv sync
uv run python -m advanced_lab all --profile demo
```

Abre después `runs/demo/` y recorre `raw/` → `bronze/` → `silver/` → `quarantine/` → `gold/`. Esa secuencia es el laboratorio entero.

```bash
uv run python -m advanced_lab all --profile real          # instancia de mayor volumen
uv run python -m advanced_lab 09 --profile real           # un caso suelto
uv run python -m unittest discover -s tests -v            # 6 pruebas base
uv run python -m unittest discover -s advanced_tests -v   # 2 pruebas del integral
```

Requisitos, alternativas sin `uv` y problemas frecuentes: [INSTALL.md](INSTALL.md).

## 🧩 Cómo está organizado

| Nivel | Qué es | Cantidad |
|---|---|--:|
| 🧪 **Laboratorio** | El recorrido completo | 1 |
| 📦 **Caso** | Un escenario de extremo a extremo, con esquema, código, datos y entregables | 23 |
| 🔀 **Instancia** | DEMO trazable y REAL local funcional, por cada caso | 46 |
| 🖼️ **Esquema** | Diagrama SVG de origen a consumidor, con sus controles | 31 |
| 🎓 **Material didáctico** | Ficha técnica, presentación, guía PDF y simulación, por caso | 92 |
| 📐 **Contrato** | Esquema Arrow ejecutable, con su reflejo legible en JSON | 2 registros |
| 🔌 **Adaptador externo** | Conector a un servicio real que provisiona el estudiante | 8 |
| ✅ **Prueba** | Conteos, contratos, idempotencia y reconciliación | 8 |

### Las tres instancias de cada caso

| Instancia | Qué hace | Estado |
|---|---|---|
| **DEMO** | Pocos registros y pasos visibles; ejecución local y trazable. Sirve para predecir y contar a mano. | ✅ Ejecutada |
| **REAL local** | Mismo recorrido con volumen mayor y autenticidad técnica: persistencia Parquet y SQLite, HTTP real en `127.0.0.1`, lectura real de PDF, ajuste de modelo y productos Gold. | ✅ Ejecutada |
| **REAL externa** | Adaptadores y guías para desplegar sobre servicios reales con tus propias credenciales. | ❌ **No ejecutada aquí** |

El detalle de qué es auténtico y qué está simulado, mecanismo por mecanismo, está en el [estado honesto](docs/ESTADO.md).

## 🗺️ Qué se construye

![Qué se construye: el recorrido de un dato, etapa por etapa](assets/arquitectura.svg)

### Estructura de la salida

```text
runs/
  demo/ o real/
    base/                     Casos 01–06 (laboratorio original)
    sources/                  Sistemas de origen simulados localmente
    raw/{caso}/sha256=...     Capturas originales con procedencia
    bronze/{caso}/records.jsonl
    silver/{caso}/part.parquet
    quarantine/{caso}/records.jsonl
    gold/                     Productos, indicadores y reconciliación
    control/                  Checkpoints y auditoría de procesos
    objects/                  Particiones Parquet
    versions/                 Historial de snapshots (local)
    catalog/                  Metadata y políticas simuladas
    serving/                  Destino reverse ETL local
    audit/                    Conteos y reglas
    run-summary.json
```

## 📚 Ruta de estudio

### Ruta corta — entender el recorrido (casos 01–06)

| Caso | Fuente y representación | Técnica | Problema que debe dominar |
|---|---|---|---|
| [01](docs/01-csv.md) | CSV / archivo delimitado | Batch de archivos | Validación de tipos, duplicados, trazabilidad |
| [02](docs/02-api.md) | API / JSON paginado | Pull y cursor de página | Paginación, límites, reintentos |
| [03](docs/03-cdc.md) | SQLite / tablas relacionales | Incremental por registro de cambios | INSERT, UPDATE, DELETE, checkpoint |
| [04](docs/04-stream.md) | JSONL / eventos | Stream simulado | Tiempo de evento, duplicados, watermark, tardíos |
| [05](docs/05-excel.md) | Excel / libro con hojas | Batch con versiones de esquema | Evolución de esquema, tipos, actualización |
| [06](docs/06-gold.md) | Parquet y SQL / varias fuentes | Integración y consumo | Grano, joins, agregación, calidad de referencia |

Guía completa: [BASE-LAB.md](BASE-LAB.md) · Antes de empezar: [fundamentos](docs/00-fundamentos.md) · Después: [desafíos](docs/07-desafios.md), [soluciones](docs/08-soluciones.md) y [producción](docs/09-produccion.md).

### Ruta completa — arquitectura de datos (casos 01–23)

| Bloque | Casos | Qué añade |
|---|---|---|
| **Adquisición** | [01](advanced_docs/cases/01/README.md) · [02](advanced_docs/cases/02/README.md) · [07](advanced_docs/cases/07/README.md) · [08](advanced_docs/cases/08/README.md) · [09](advanced_docs/cases/09/README.md) | Archivos, API, ERP/CRM, formatos binarios, webhook firmado |
| **Incremental y eventos** | [03](advanced_docs/cases/03/README.md) · [04](advanced_docs/cases/04/README.md) · [10](advanced_docs/cases/10/README.md) · [11](advanced_docs/cases/11/README.md) | CDC, stream, extracción incremental, IoT y mensajería |
| **Almacenamiento** | [05](advanced_docs/cases/05/README.md) · [12](advanced_docs/cases/12/README.md) · [13](advanced_docs/cases/13/README.md) | Evolución de esquema, object storage, particiones, versiones |
| **Gobierno y operación** | [14](advanced_docs/cases/14/README.md) · [15](advanced_docs/cases/15/README.md) · [22](advanced_docs/cases/22/README.md) | Catálogo, calidad, seguridad, orquestación, observabilidad |
| **Explotación** | [06](advanced_docs/cases/06/README.md) · [16](advanced_docs/cases/16/README.md) · [17](advanced_docs/cases/17/README.md) · [21](advanced_docs/cases/21/README.md) | Gold, DWH y BI, machine learning, serving y reverse ETL |
| **Datos no tabulares** | [18](advanced_docs/cases/18/README.md) · [19](advanced_docs/cases/19/README.md) · [20](advanced_docs/cases/20/README.md) | Documentos, recuperación RAG, geodatos |
| **Integración final** | [23](advanced_docs/cases/23/README.md) | Reconciliación de todo el recorrido en una torre de control |

→ **[Índice completo de los 23 casos](advanced_docs/INDEX.md)**, cada uno con esquema, instancia DEMO, instancia REAL y entregables.

### Ruta de infraestructura — servicios reales

Los [8 adaptadores opcionales](optional/README.md) llevan un caso a S3/MinIO, Kafka, MQTT, Delta Lake, DuckDB, PostgreSQL, Avro/ORC u Ollama, más una guía de CDC con PostgreSQL + Debezium + Kafka. Requieren provisionar servicios, red aislada, datos ficticios y credenciales efímeras. **Nunca contra producción.**

## ✅ Verificación

| Comprobación | Resultado |
|---|---|
| Instancia DEMO, 23 casos | ✅ Completa |
| Instancia REAL local, 23 casos | ✅ Completa |
| Pruebas del laboratorio base | ✅ 6 en `OK` |
| Pruebas del laboratorio integral | ✅ 2 en `OK` |
| Idempotencia: repetir la ejecución | ✅ Sin cambios en los resultados |
| Resultados frente a los de referencia | ✅ Coinciden con [`examples/`](examples/README.md) |
| Materiales didácticos | ✅ 23 fichas, 23 PPT, 23 PDF y 23 simulaciones generados |
| Adaptadores externos | ❌ No ejecutados en este entorno |

### El caso integrador

| Instancia | Reconciliación |
|---|---|
| **DEMO** | 3 pagos · $2.350 CLP · 2 rutas |
| **REAL** | 300 pagos · $232.500 CLP · 5 rutas · 140 filas Gold |

Producto final: `runs/{perfil}/gold/23-control-tower.csv`. Todas las magnitudes y entidades son sintéticas; no representan estadísticas oficiales.

## 🧭 Alcance y metodología

Raw conserva capturas; Bronze conserva registros con procedencia; Silver aplica contratos y validación; Gold utiliza reglas y granularidad definidas. **En otras arquitecturas Raw y Bronze coinciden: la nomenclatura no sustituye las responsabilidades.**

Los casos transforman unidades distintas —un evento, una entidad, una página, un agregado—: **coteja siempre el grano**. Algunos casos de análisis capturan evidencia upstream o de consulta, no otra copia del dataset; verifica su linaje.

No hay garantía distribuida de exactamente una vez, ni ACID multi-escritor, ni conectividad a producción. Los archivos Silver son snapshots, no tablas transaccionales Delta/Iceberg/Hudi. Todas las fechas se expresan en **UTC**: para reporting chileno hay que decidir la zona de negocio (`America/Santiago`) y aplicarla *antes* de agrupar por fecha.

Prioriza la selección de herramientas por **volumen, latencia, costo, seguridad y operabilidad**, no por popularidad. El objetivo es consolidar comprensión, diseño y ejecución, no acumular nombres de herramientas sin aplicación práctica.

## 🤝 Proyecto

| | |
|---|---|
| 🧱 Estándar de desarrollo | [AGENTS.md](AGENTS.md) · [PROMPT-MAESTRO.md](PROMPT-MAESTRO.md) |
| 🤝 Contribuir | [CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) |
| 💬 Soporte y seguridad | [SUPPORT.md](SUPPORT.md) · [SECURITY.md](SECURITY.md) |
| 🗺️ Planificación | [ROADMAP.md](ROADMAP.md) · [CHANGELOG.md](CHANGELOG.md) |
| ⚖️ Licencias | [LICENSE](LICENSE) (código, MIT) · [LICENSE-CONTENT.md](LICENSE-CONTENT.md) (contenido, CC BY-NC-SA 4.0) |
| 📋 Inventarios | [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) · [DATA_LICENSES.md](DATA_LICENSES.md) · [ASSET_LICENSES.md](ASSET_LICENSES.md) · [TRADEMARKS.md](TRADEMARKS.md) · [LICENSING_AUDIT.md](LICENSING_AUDIT.md) |
| 📄 Citar | [CITATION.cff](CITATION.cff) |

---

<div align="center">

**Código bajo [MIT](LICENSE) · contenido educativo bajo [CC BY-NC-SA 4.0](LICENSE-CONTENT.md) · versión 0.1.0**

Material educativo con datos sintéticos y un escenario de transporte público ficticio.
No es asesoría profesional ni garantiza empleo, certificación o resultados.

</div>
