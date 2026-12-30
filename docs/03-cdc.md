# 03 — Obtención incremental desde una base relacional

![Diagrama del caso CDC](diagrams/03-cdc.svg)

**Escenario:** las tarjetas cambian de estado en la DB operativa. Obtener únicamente el estado actual pierde el historial de cambios; una extracción incremental conserva las operaciones.

El laboratorio utiliza SQLite y un diario construido por triggers. Es un mecanismo didáctico de registro de cambios, **no una captura del WAL ni una implementación de Debezium**.

Diario inicial:
| seq | operación | tarjeta | estado |
|---:|---|---|---|
| 1 | I | A | pending |
| 2 | I | B | active |
| 3 | U | A | active |
| 4 | D | B | nulo |
| 5 | I | C | active |

En cada lote: leer cambios con seq > checkpoint, conservar la extracción en Raw, reconstruir el estado aplicando I/U/D ordenadas por seq, publicar Silver y avanzar el checkpoint. La eliminación retira la tarjeta del snapshot vigente: no borra el pago histórico.

```bash
uv run python -m lake_lab cdc --cdc-limit 2 --output lake_cdc
uv run python -m lake_lab cdc --output lake_cdc
uv run python -m lake_lab cdc --output lake_cdc
```

Esperado: primer lote checkpoint 2 (A pending, B active); segundo lote checkpoint 5 (A active, C active); tercer lote 0 cambios extraídos y estado sin cambios. Examina las extracciones conservadas y el checkpoint JSON.

**Ejercicio:** usa Python sqlite3 para agregar una nueva tarjeta en lake_cdc/source_simulation/cards.sqlite, respetando la clave primaria. Vuelve a ejecutar. ¿Qué habría pasado con una estrategia SELECT WHERE updated_at > last_time sin captura de eliminaciones? ¿Cómo sincronizarías snapshot inicial y posición del log?

Producción exige manejo de posición reiniciable del log, retención, consistencia de snapshot, protección de credenciales, DDL y semántica de borrado.
