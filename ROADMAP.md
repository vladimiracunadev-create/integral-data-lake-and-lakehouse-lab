# 🗺️ Roadmap

| Etapa | Objetivo | Estado |
|---|---|---|
| **0.1.0 — Laboratorio ejecutable** | 23 casos con DEMO y REAL local, 31 esquemas SVG, contratos, 8 pruebas, documentación y gobierno | ✅ |
| **0.1.0 — Documentación de publicación** | Licenciamiento dual, auditoría, CI, guías de instalación, estado y preguntas frecuentes | ✅ |
| **Material didáctico** | 23 fichas técnicas, 23 presentaciones, 23 guías PDF y 23 simulaciones interactivas, generadas desde una fuente única | ✅ |
| **Sistema en funcionamiento** | Desplegar el laboratorio sobre infraestructura real y publicarlo en marcha, no sólo ejecutable en local | ⏳ |
| **0.2 — Cobertura de pruebas** | Una prueba de idempotencia/replay y una negativa por caso avanzado, no solo por el integrador | ⏳ |
| **0.3 — Verificación de los adaptadores externos** | Ejecutar y documentar con evidencia los 8 adaptadores de `optional/` (S3/MinIO, Kafka, MQTT, Delta, DuckDB, PostgreSQL, Avro/ORC, Ollama) | ⏳ |
| **0.4 — CDC real** | Guía reproducible PostgreSQL + Debezium + Kafka ejecutada de extremo a extremo, contrastada con la simulación por *triggers* | ⏳ |
| **0.5 — Lakehouse transaccional** | Caso 13 contra Delta o Iceberg reales, con historial, *time travel* y límites multi-escritor medidos | ⏳ |
| **0.6 — Orquestación** | Caso 15 sobre un orquestador real (Airflow o Dagster) con reintentos, SLA y recuperación observables | ⏳ |
| **0.7 — Calidad y catálogo** | Integrar una herramienta de validación declarativa y un catálogo con linaje automático | ⏳ |
| **0.8 — Rendimiento** | Medir y documentar costo, latencia y tamaño por caso; comparar compresión y particionado | ⏳ |
| **0.9 — Sitio y material de aula** | Sitio estático (GitHub Pages) con la galería de esquemas y guía docente | ⏳ |
| **1.0 — Laboratorio completo** | Casos verificados en local y en externo, pruebas completas, rúbrica de evaluación validada | ⏳ |

## Reglas de avance
- Ningún caso se da por cerrado sin ejecución reproducible, conteos reconciliados y prueba negativa.
- Un mecanismo simulado solo se reclasifica como real cuando existe evidencia de ejecución; hasta entonces permanece marcado como simulación ([AGENTS.md](AGENTS.md)).
- Las etapas que dependen de infraestructura (0.3 a 0.6) exigen entorno aislado, datos ficticios y credenciales efímeras.

Propón prioridades con un issue de tipo *Propuesta*.
