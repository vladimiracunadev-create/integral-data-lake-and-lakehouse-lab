# Contratos de esquema

El contrato ejecutable está en `lake_lab/pipeline.py` (SCHEMAS: PyArrow). Archivo `silver-contracts.json` facilita lectura sin ejecutar Python. El registro declara claves lógicas y tipos; las reglas de obligatoriedad se aplican en cada validador, no se confunden con una restricción física de Parquet. Gold verifica el esquema antes de cargar.
