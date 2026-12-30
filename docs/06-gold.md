# 06 — Consolidación de las fuentes y consumo

![Diagrama de integración Gold](diagrams/06-gold.svg)

**Escenario:** dirección de gestión requiere métricas diarias por recorrido. Silver contiene 5 tablas con granularidades distintas.

| Tabla | Unidad / grano |
|---|---|
| fare_payments | un pago por payment_id |
| observations | una observación por observation_id |
| cards | una tarjeta vigente por card_id |
| boardings | un evento de abordaje aceptado por event_id |
| routes | un recorrido vigente por route_id |

No unir directamente 3 tablas de hechos sobre route_id: si hay 2 pagos y 2 observaciones en R01, se obtienen 4 pares y se pueden duplicar sumas. Primero agregar cada fuente por **(día UTC, ruta)**, luego unir resultados agregados y catálogo.

```bash
uv run python -m lake_lab all
uv run python -m lake_lab gold
```

Estudia sql/gold.sql. Abre gold/daily_route_metrics.csv y audit/gold.json.

| Día UTC | Ruta | Pagos | Recaudación CLP | Observaciones | Ocupación media | Abordajes aceptados |
|---|---|---:|---:|---:|---:|---:|
| 2026-12-30 | R01 | 2 | 1600 | 2 | 25 | 2 |
| 2026-12-30 | R02 | 1 | 750 | 1 | 12 | 1 |

Reconciliar $2.350 CLP con Silver. El valor medio de ocupación es media simple de observaciones aceptadas; no equivale a ocupación media temporal ponderada. Abordajes y pagos son indicadores diferentes, no deben identificarse automáticamente. Hay un pago cuya tarjeta B no está en el catálogo vigente: registrar la condición y conservar el hecho porque pudo haber sido válido históricamente. Para análisis histórico completo, usar dimensión con vigencias.

**Ejercicio:** incluye una fecha con una ruta sin observaciones. Comprueba que un indicador ausente no se confunda con promedio cero. Crea una consulta para comparar recaudación, pagos y recuento de eventos sin multiplicar hechos. Define si día UTC o de Santiago es la granularidad de negocio.
