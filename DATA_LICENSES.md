# Licencias y procedencia de datos

Inventario revisado el **2026-12-30**.

> **Todos los datos de este repositorio son sintéticos y generados por el proyecto.** El escenario de transporte público es ficticio: rutas, tarjetas, tarifas, abordajes y observaciones no corresponden a ningún operador, sistema de pago ni estadística oficial. No hay datos personales, ni reales ni seudonimizados.

| Ruta | Naturaleza | Licencia |
|---|---|---|
| `data/fare_payments.csv` | Pagos de tarifa de ejemplo, con duplicado y monto inválido deliberados | `CC BY-NC-SA 4.0` |
| `data/api/` | Fixtures JSON paginados que simulan la respuesta de una API | `CC BY-NC-SA 4.0` |
| `data/boarding_events.jsonl` | Eventos de abordaje, con un evento tardío y duplicados deliberados | `CC BY-NC-SA 4.0` |
| `data/routes.xlsx` | Libro Excel con dos versiones de esquema de rutas | `CC BY-NC-SA 4.0` |
| `advanced_data/docs/` | PDF y texto sintéticos de mantenimiento, operaciones y rutas (casos 18–19) | `CC BY-NC-SA 4.0` |
| `schemas/*.json` | Contratos de esquema legibles, derivados del contrato ejecutable en Python | `CC BY-NC-SA 4.0` |
| `examples/demo/`, `examples/real/` | Resultados de referencia obtenidos de ejecuciones reales del pipeline | `CC BY-NC-SA 4.0` |
| `scripts/contenido.py` | Fuente de verdad del material didáctico de los 23 casos; incluye los registros de ejemplo de las simulaciones | `CC BY-NC-SA 4.0` (contenido) · `MIT` (código) |
| `sql/gold.sql` | Consultas de integración y agregación | `MIT` (código) |

Los datos de mayor volumen del perfil REAL (300 pagos, 400 eventos, 90 días de serie, 100 puntos geográficos, 240 registros de log) **se generan en tiempo de ejecución** dentro de `runs/real/` y no se versionan.

Si una contribución incorpora datos, debe documentar fuente, permiso, licencia, finalidad, minimización y método de anonimización antes de ser aceptada. No se aceptan volcados de producción, datos personales, credenciales ni estadísticas de terceros presentadas como propias.
