# Registro de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). Versionado [SemVer](https://semver.org/lang/es/).

## [No publicado]

### Añadido

**Material didáctico para los 23 casos (92 piezas)**
- Fuente de verdad única en `scripts/contenido.py`: para cada caso, contenido, implementación paso a paso, software y hardware, puesta en marcha, problemas conocidos con su causa y su mitigación, tecnologías emergentes con su madurez, y migración a AWS, Azure y Google Cloud con pasos y advertencias.
- **23 fichas técnicas** (`advanced_docs/cases/NN/ficha-tecnica.md`), generadas.
- **23 presentaciones** `.pptx` de 13 diapositivas (`materiales/ppt/`), en la paleta de los esquemas del repositorio.
- **23 guías PDF para novatos** de 7 páginas (`materiales/pdf/`), que explican desde cero sin dar nada por sabido.
- **23 simulaciones interactivas** HTML autocontenidas (`materiales/simulaciones/`): cada registro recorre Raw, Bronze, Silver, cuarentena y Gold paso a paso, con narración del porqué y conteos que coinciden con la ejecución real.
- Generadores `scripts/build_fichas.py`, `build_ppt.py`, `build_pdf.py`, `build_simulacion.py` y `build_all.py`, deterministas y verificados en CI.
- Índice de materiales (`materiales/README.md`) y enlaces desde el README de cada caso, la ruta de 23 casos y el índice de documentación.
- Nuevo trabajo de CI que regenera fichas y simulaciones, falla si hay diferencias sin regenerar y comprueba que existan las cuatro piezas de los 23 casos.
- Grupo de dependencias `materiales` en `pyproject.toml` (python-pptx y reportlab), ajeno al laboratorio.

### Notas
- Cada ficha, presentación y guía declara explícitamente qué queda simulado en su caso.
- El sistema en funcionamiento sobre infraestructura real sigue pendiente; ver [ROADMAP.md](ROADMAP.md).

## [0.1.0] — 2026-12-30

Primera versión pública.

### Añadido

**Laboratorio base (casos 01–06)**
- Pipeline `lake_lab` con adquisición desde CSV, API JSON paginada, CDC sobre SQLite, eventos JSONL, libro Excel con dos versiones de esquema e integración Gold en SQL.
- Capas Raw (con `sha256=` de procedencia), Bronze, Silver en Parquet, cuarentena, tardíos, checkpoint de CDC y auditoría por fuente.
- Documentación por caso en `docs/`, fundamentos, desafíos, soluciones y diseño para producción, con 8 esquemas SVG y galería offline.

**Laboratorio integral (casos 07–23)**
- Pipeline `advanced_lab` con 17 casos adicionales: ERP/CRM, formatos y archivos, API con webhook, SQL incremental, IoT y mensajería, object storage con particiones y compactación, lakehouse con versiones, gobierno y calidad, orquestación y recuperación, Data Warehouse y BI, machine learning, documentos no estructurados, recuperación RAG, geodatos, serving y reverse ETL, logs y observabilidad, y un caso integrador que reconcilia el conjunto.
- Dos instancias por caso: **DEMO** trazable y **REAL local** con mayor volumen, persistencia SQLite/Parquet, HTTP real en `127.0.0.1` para API y webhook, lectura real de PDF y productos Gold.
- 23 esquemas SVG de extremo a extremo y galería offline.
- Documentación por caso con recorrido, verificación, prueba negativa, conceptos y entregables; índice, glosario, mapa de tecnologías, arquitecturas y autoevaluación.

**Verificación**
- 8 pruebas (`tests/` y `advanced_tests/`) que cubren conteos, contratos, idempotencia del CDC y reconciliación del caso integrador.
- Resultados de referencia en `examples/demo/` y `examples/real/`, obtenidos de ejecuciones reales.
- Contratos de esquema legibles en `schemas/`.

**Instancias externas**
- 8 adaptadores opcionales en `optional/` (S3/MinIO, Kafka, MQTT, Delta Lake, DuckDB, PostgreSQL, Avro/ORC, Ollama) y guía de CDC con PostgreSQL, Debezium y Kafka. **No ejecutados en este entorno**, declarado explícitamente.

**Publicación y gobierno**
- Licenciamiento dual: código MIT, contenido educativo CC BY-NC-SA 4.0, con `NOTICE`, auditoría de licencias e inventarios de activos, datos y terceros.
- Guías de contribución, conducta, seguridad, soporte, instalación, estado honesto y preguntas frecuentes; estándar de desarrollo en `AGENTS.md` y roadmap.
- Integración continua: ejecución de ambos perfiles, ambas baterías de pruebas, verificación estructural de enlaces y escaneo de secretos.
- Portada SVG, insignias y plantillas de issue y pull request.

### Notas
- Todos los datos son sintéticos y el escenario de transporte público es ficticio.
- El laboratorio no implementa CDC nativa del WAL, un broker distribuido, tablas transaccionales Delta/Iceberg/Hudi ni IAM real: esos mecanismos están simulados localmente y se declaran como tales.

[0.1.0]: https://github.com/vladimiracunadev-create/integral-data-lake-and-lakehouse-lab/tree/main
