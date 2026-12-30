# 00 — Fundamentos: del origen a la base de datos

## Pregunta guía

Una organización recibe una planilla, datos desde una API, movimientos de una base de datos y eventos en tiempo real. ¿Cómo hacer que estén disponibles, íntegros, explicables y consultables?

La respuesta depende de tres decisiones independientes: **cómo obtener**, **cómo conservar** y **cómo preparar/servir** la información.

## Distinciones imprescindibles

| Concepto | Definición y ejemplo |
|---|---|
| Fuente | Sistema productor: aplicación, ERP, sensor, DB, API, archivo. |
| Representación | Organización del contenido: tabular, jerárquico, binario, texto, evento. |
| Formato / extensión | CSV, JSON, JSONL, XLSX, XML, TXT, PDF, Avro, Parquet. La extensión orienta, no garantiza el contenido. |
| Protocolo / acceso | HTTP/S, SFTP, SQL, lectura de objeto, API de broker. No son formatos. |
| Obtención / extracción | Lectura o recepción autorizada: consulta SQL, descarga, notificación push, extracción de logs. |
| Ingestión | Transferencia controlada al destino: lote, microlote o flujo; incluye identificación, persistencia, reintentos. |
| Raw | Datos conservados en representación recibida; facilita auditoría y replay. |
| Bronze | Datos mínimamente interpretados con metadatos; puede coincidir con Raw según la arquitectura. |
| Silver | Registros tipados, normalizados, validados y deduplicados. |
| Gold | Productos con reglas de negocio, granularidad y objetivos de consumo. |
| ETL / ELT | Transformar antes de publicar en el destino analítico / cargar primero y transformar después. |
| Data lake | Repositorio para datos de formatos y niveles de procesamiento diversos; almacenamiento frecuentemente de objetos. |
| Data warehouse | Modelo gestionado y optimizado para consultas analíticas, generalmente estructuradas. |
| Lakehouse | Arquitectura que agrega capacidades de tabla y gestión transaccional a almacenamiento tipo lake. |

No es obligatorio convertir todos los datos originales a una misma extensión. En Raw se preserva el original y, cuando corresponde, en Silver se crea una representación común para consulta.

## Esquema de obtención según origen

| Origen | Entrada y formato | Obtención | Patrón | Riesgo clave |
|---|---|---|---|---|
| Exportación de un ERP | CSV, TSV, Excel | Descarga, SFTP, carpeta de llegada | Batch completo/incremental | Codificación, separador, tipos, archivo incompleto |
| API REST | JSON, XML | HTTP GET, páginas, cursores | Pull periódico | 429, timeout, expiración del cursor, paginación |
| Sistema relacional | Filas SQL, diario CDC | SELECT, snapshot, log de cambios | Incremental | Pérdida de cambios, borrados, reordenamiento |
| Broker/eventos | JSON, Avro, Protobuf | Suscripción/consumo | Streaming | Offsets, duplicados, tardíos, esquema |
| Datos geográficos | GeoJSON, shapefile, raster | Archivo/API/objeto | Batch | Coordenadas, CRS, unidades |
| Documentos | PDF, TXT, HTML, DOCX | Repositorio autorizado, archivo | Batch | Extracción, OCR, revisión, confidencialidad |
| Audio/imágenes | WAV, PNG, JPEG | Carga, objeto, dispositivo | Batch/eventos | Binario, permisos, metadatos |
| Webhook | Payload JSON | Recepción HTTP POST | Push | Autenticidad, reenvíos, orden |

Todos los orígenes anteriores son patrones conceptuales; los cinco primeros casos implementados corresponden exclusivamente a CSV, API, DB, eventos y Excel. Los otros son extensiones propuestas.

### Estructurado, semiestructurado y no estructurado

- Estructurado: tablas con campos y tipos conocidos (SQL, CSV con contrato).
- Semiestructurado: JSON, XML o eventos con campos y jerarquía; pueden evolucionar.
- No estructurado: contenido libre o binario, como audio, imagen o PDF de escaneo. Se almacenan los originales y se genera metadata/extracción según el objetivo.

## Selección del patrón

**¿La fuente envía archivos cerrados?** Batch.  
**¿Puedo pedir los registros nuevos por cursor/fecha?** Pull incremental.  
**¿Debo capturar inserciones, actualizaciones y eliminaciones?** CDC o mecanismo de cambios equivalente.  
**¿Se requiere baja latencia con eventos continuos?** Streaming; determinar garantías de entrega y orden.  
**¿La fuente me notifica?** Push/webhook; verificar autenticidad y persistir antes de confirmar.

Batch no significa necesariamente ETL nocturno. Streaming no implica exactamente una vez. CDC no es simplemente consultar `updated_at`: esa estrategia puede perder borrados o cambios con la misma fecha.

## Fórmulas de control

- Tasa de rechazo = registros rechazados / registros recibidos × 100%.
- Cobertura de una extracción = unidades extraídas / unidades esperadas × 100%, cuando existe un total de control confiable.
- Latencia de llegada = tiempo de ingestión − tiempo de evento.
- Watermark didáctico = mayor tiempo de evento observado − tolerancia de retraso.
- Volumen aproximado de entrada diario = registros por segundo × bytes por registro × 86.400. Añadir compresión, replicación, índices y retención de acuerdo con el diseño real.

Ejemplo: 5 registros recibidos, 2 defectuosos → tasa de rechazo 40%. En CDC Bronze y Silver no son comparables directamente con esta fórmula: uno mide eventos y el otro entidades vigentes.

## Identidad, formato y almacenamiento

Un archivo `pagos.csv` puede contener filas mal formadas. Para incorporarlo a una base:

1. Preservar bytes, codificación y huella de origen.
2. Interpretar separador, encabezados, comillas y delimitadores.
3. Validar contrato (nombres, tipos, obligatoriedad).
4. Aplicar reglas de calidad (clave única, monto, fecha y zona).
5. Normalizar a tipos concretos y publicar Silver (Parquet).
6. Cargar o exponer en motor SQL según objetivo (aquí SQLite).
7. Verificar totales, errores, trazabilidad y claves de unión.

**Nunca confundir una extensión con un esquema de datos.** JSON puede tener varios esquemas y Parquet contiene metadatos de campos/tipos. Una tabla SQL necesita tipos, llaves, restricciones y granularidad definidos.

## Control transversal

Identidad de captura (hash), identificadores de negocio, checkpoint, metadatos de origen, esquema versionado, registro de errores, reconciliación, controles de acceso y recuperación ante fallos. La repetición de una captura idéntica no debe producir duplicados involuntarios.
