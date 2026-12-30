# 01 — Obtención batch: CSV a Parquet y SQL

![Diagrama del caso CSV](diagrams/01-csv.svg)

**Escenario:** el sistema de recaudación entrega un archivo de pagos. Cada fila es una transacción, en pesos chilenos.

1. Identificar el origen y comprobar que la entrega está completa.
2. Capturar los bytes y calcular SHA-256; preservar el archivo en Raw.
3. Interpretar UTF-8, encabezados y separador con un parser CSV, no con split de coma.
4. Añadir procedencia a cada fila (Bronze).
5. Validar clave, monto entero no negativo y timestamp con zona.
6. Separar errores en cuarentena, deduplicar por payment_id y escribir Parquet tipado.
7. En el caso Gold, materializar la tabla SQL y consultar totales.

Contrato Silver: payment_id string (clave lógica), card_id string, route_id string, paid_at timestamp UTC, amount_clp int64.

```bash
uv run python -m lake_lab csv --output lake_csv
```

Revisa `lake_csv/raw`, `bronze/csv/records.jsonl`, `quarantine/csv/records.jsonl`, `silver/fare_payments/data.parquet` y `audit/csv.json`.

**Resultado:** 5 filas recibidas; 3 válidas (por un total de $2.350 CLP), 1 duplicado y 1 monto inválido. Repetir el caso no suma pagos.

**Ejercicio:** copia la carpeta data, agrega una fila con timestamp sin offset y otra con monto negativo; ejecuta con --data apuntando a tu copia. Explica por qué se deben apartar sin destruir el original. Cambia el delimitador a punto y coma y adapta explícitamente el contrato de lectura. No uses la extensión como única validación.
