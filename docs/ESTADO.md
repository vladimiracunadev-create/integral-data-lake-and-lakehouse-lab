# 📊 Estado honesto del laboratorio

**Versión 0.1.0 · corte 2026-12-30.** Este documento existe para que nadie confunda una simulación local con infraestructura de producción. Es la aplicación directa de la primera regla de [AGENTS.md](../AGENTS.md).

## Qué se ejecutó y se verificó

| Comprobación | Resultado |
|---|---|
| `uv sync` con Python 3.12 | ✅ PyArrow 27, openpyxl 3.1.5, pypdf 7.4.2 |
| `advanced_lab all --profile demo` | ✅ 23 casos completos |
| `advanced_lab all --profile real` | ✅ 23 casos completos |
| `unittest discover -s tests` | ✅ 6 pruebas, `OK` |
| `unittest discover -s advanced_tests` | ✅ 2 pruebas, `OK` |
| Generación del material didáctico | ✅ 23 fichas, 23 PPT, 23 PDF y 23 simulaciones |
| Simulaciones frente a la ejecución real | ✅ Los conteos coinciden |
| Adaptadores de `optional/` | ❌ **No ejecutados**: requieren servicios que no existen en este entorno |
| Sistema desplegado en infraestructura real | ❌ **Pendiente**: el laboratorio se ejecuta en local |

## Qué es auténtico en la instancia REAL local

Estos mecanismos **no** están simulados: el laboratorio usa el software real en la máquina.

| Mecanismo | Implementación |
|---|---|
| Persistencia columnar | Archivos Parquet escritos y leídos con PyArrow, con compresión `zstd` y particiones reales |
| Base de datos relacional | SQLite mediante el módulo `sqlite3`, con transacciones y consultas SQL reales |
| HTTP de API y webhook | `ThreadingHTTPServer` en `127.0.0.1`, con peticiones, cabecera de firma y códigos de estado reales (casos 09 y 21) |
| Lectura de PDF | Extracción de texto con pypdf sobre PDF reales (caso 18) |
| Libro Excel | Lectura con openpyxl de un `.xlsx` con dos versiones de esquema (caso 05) |
| Ajuste de modelo | Regresión OLS calculada, con separación temporal entrenamiento/prueba y MAE comparado contra un baseline (caso 17) |
| Recuperación de texto | Similitud coseno sobre frecuencia de términos, calculada (caso 19) |
| Integridad de capturas | SHA-256 real sobre los bytes de Raw |
| Consultas analíticas | SQL ejecutado sobre SQLite para los productos Gold |

## Qué está simulado, y en qué se diferencia de lo real

| Simulación | Cómo está implementada | Qué daría la tecnología real |
|---|---|---|
| **CDC** (caso 03) | *Triggers* de SQLite que escriben en una tabla-diario, más un checkpoint | Debezium o CDC nativo leen el WAL/binlog sin tocar la tabla de origen, sin coste de escritura adicional y sin perder cambios si el *trigger* falla |
| **Cola de mensajes** (casos 04, 11) | Cola durable en SQLite y relectura secuencial de JSONL con *offset* | Kafka, Pulsar o MQTT ofrecen particiones, grupos de consumo, retención, rebalanceo y entrega al menos una vez en varios nodos |
| **Lakehouse transaccional** (caso 13) | Puntero de versión en un archivo, **un solo escritor** | Delta, Iceberg o Hudi dan ACID multi-escritor, resolución de conflictos, *time travel* y compactación coordinada |
| **Catálogo e IAM** (caso 14) | Metadata y políticas en JSON, linaje declarado a mano | Unity Catalog, Polaris, Nessie o un Hive Metastore aplican permisos efectivos, linaje automático y auditoría de acceso |
| **Orquestación** (caso 15) | Reintento y estado en proceso, dentro de una ejecución | Airflow o Dagster persisten estado, programan, aíslan tareas, gestionan dependencias entre DAG y sobreviven a la caída del proceso |
| **Object storage** (caso 12) | Sistema de archivos local con particiones y compactación | S3, ADLS o GCS añaden durabilidad replicada, consistencia, ciclo de vida, clases de almacenamiento y control de acceso |
| **BI** (caso 16) | CSV de hechos y dimensiones listos para importar | Power BI o Tableau gestionan modelo semántico, actualizaciones programadas, seguridad por fila y distribución |
| **Procesamiento distribuido** | No existe: todo corre en un proceso | Spark o Flink reparten el trabajo, toleran fallos de nodo y escalan horizontalmente |

## Qué el laboratorio no garantiza

- **No hay exactamente-una-vez distribuido.** La idempotencia que se prueba es local y por clave lógica.
- **No hay ACID multi-escritor.** El caso 13 asume un escritor único y lo declara en su salida.
- **No hay conectividad a producción.** Ni la hay ni debe habilitarse.
- **No hay OCR.** El caso 18 extrae texto de PDF con capa de texto; los escaneados quedan fuera y la salida lo dice.
- **No hay garantía de precisión predictiva.** El caso 17 compara MAE contra un baseline; no promete nada sobre datos futuros.
- **Los archivos Silver son snapshots**, no tablas transaccionales.
- **Las magnitudes son sintéticas.** No representan estadísticas oficiales de ningún sistema de transporte.

## Resultados de referencia

| Instancia | Caso integrador (23) |
|---|---|
| DEMO | 3 pagos, $2.350 CLP, 2 rutas |
| REAL | 300 pagos, $232.500 CLP, 5 rutas, 140 filas Gold |

Producto final: `runs/{perfil}/gold/23-control-tower.csv`. Los valores completos están en [`examples/`](../examples/README.md).

## Pendientes reconocidos

- Las pruebas de idempotencia y negativas cubren el laboratorio base y el caso integrador, no cada caso avanzado uno por uno.
- Los 8 adaptadores de `optional/` están escritos pero sin evidencia de ejecución.
- La guía de CDC con PostgreSQL, Debezium y Kafka no se ha recorrido de extremo a extremo.
- No hay medición de costo, latencia ni tamaño por caso.

El plan para resolverlos está en el [roadmap](../ROADMAP.md).

## Zona horaria

Todas las fechas de ejemplo se expresan en **UTC**. Para reporting chileno hay que decidir la zona de negocio (`America/Santiago`) y aplicarla **antes** de agrupar por fecha: agrupar en UTC y rotular en hora local es uno de los errores más frecuentes y más caros de este oficio.
