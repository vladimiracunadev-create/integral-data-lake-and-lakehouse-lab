# 07 — Taller de consolidación y evaluación

Resolver primero sin consultar las respuestas.

## Nivel 1: identificación (20 puntos)

1. Para CSV, API JSON y tabla SQL, señala fuente, formato, acceso y patrón de ingestión. (6)
2. Dibuja el flujo desde extensión original hasta una tabla SQL analítica, indicando dónde se transforma estructura/tipos. (6)
3. Explica Data Lake, DWH, Lakehouse y Raw/Bronze/Silver/Gold sin confundir sus funciones. (8)

## Nivel 2: operación (30 puntos)

4. Ejecuta los seis casos y verifica los totales de cada auditoría. (6)
5. Demuestra repetición de CSV y API sin incrementar las filas Silver. (6)
6. Ejecuta CDC por dos lotes; muestra el efecto de UPDATE y DELETE y prueba un tercer lote sin cambios. (8)
7. Predice cuál evento del stream es tardío y justifica con el watermark. (5)
8. Documenta cómo validar los esquemas de ambas hojas Excel. (5)

## Nivel 3: diseño y decisiones (30 puntos)

9. Explica por qué unir eventos y pagos directamente por route_id puede duplicar monto. Corrige el SQL. (8)
10. Propón un diseño incremental para API con fallos y páginas repetidas. Incluye checkpoint, control de errores y replay. (8)
11. Una oficina entrega 100 archivos CSV por día. Propón nomenclatura, particionamiento, retención, calidad y catálogo. (7)
12. Un proveedor entrega PDFs escaneados y fotografías. Distingue original, metadatos, extracción y limitaciones de calidad. (7)

## Nivel 4: práctica integradora (20 puntos)

13. Agrega una sexta fuente ficticia: XML de incidentes operativos o JSON de mantenimiento de vehículos. Diseña contrato, adquisición, Raw, Bronze, Silver, calidad y prueba. (12)
14. Redacta un diseño final de una página para migrar a almacenamiento de objetos, motor de procesamiento y catálogo. Incluye controles de privacidad, recuperación y monitoreo. (8)

Autoevaluación propuesta (no una evaluación oficial): 100 puntos posibles. 60: nociones básicas; 75: aplicación autónoma básica; 90: buen dominio del laboratorio. No confundir este desempeño con una certificación de arquitectura.

## Pregunta de simulación de entrevista

Recibes CSV, Excel, API JSON y una base relacional. Debes consolidarlos para análisis de indicadores en un motor SQL, con auditoría y actualización diaria. Explica en 5 minutos: orígenes, extensiones, esquema, mecanismos de obtención, aterrizaje, limpieza, integración y carga. Identifica decisiones que dependen de requisitos todavía desconocidos.
