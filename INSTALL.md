# ⚙️ Instalación y ejecución

## Requisitos

| Requisito | Versión | Nota |
|---|---|---|
| Python | 3.10 o superior | Verificado con CPython 3.12 |
| [uv](https://docs.astral.sh/uv/) | reciente | Recomendado; gestiona entorno y dependencias |
| Espacio en disco | ~250 MB | PyArrow es la dependencia pesada |

No hacen falta cuenta cloud, Docker, broker, base de datos externa ni conexión a internet una vez instaladas las dependencias.

## Instalar

```bash
git clone https://github.com/vladimiracunadev-create/integral-data-lake-and-lakehouse-lab.git
cd integral-data-lake-and-lakehouse-lab
uv sync
```

`uv sync` crea `.venv/` e instala PyArrow, openpyxl y pypdf.

### Sin uv

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install "pyarrow>=15" "openpyxl>=3.1" "pypdf>=4"
```

Después, sustituye `uv run python` por `python` en todos los comandos.

## Ejecutar

```bash
# Las dos instancias de los 23 casos
uv run python -m advanced_lab all --profile demo
uv run python -m advanced_lab all --profile real

# Un caso suelto (el CLI resuelve sus dependencias de entrada)
uv run python -m advanced_lab 09 --profile real

# Solo el laboratorio base (casos 01-06, salida en lake/)
uv run python -m lake_lab all
uv run python -m lake_lab csv
```

### Opciones útiles

| Opción | Efecto |
|---|---|
| `--profile demo` \| `real` | Elige la instancia; las salidas se separan en `runs/demo` y `runs/real` |
| `--output ruta` | Escribe en otro directorio en lugar de `runs/{perfil}` |
| `--cdc-limit N` | Limita los cambios extraídos en el caso 03 (`lake_lab`) |
| `--api-base URL` | Apunta el caso 02 a un servidor HTTP real |

## Verificar

```bash
uv run python -m unittest discover -s tests -v            # 6 pruebas del laboratorio base
uv run python -m unittest discover -s advanced_tests -v   # 2 pruebas del integral
```

Resultado esperado: `OK` en ambas. Compara después tus salidas con los valores de referencia:

```bash
diff <(uv run python -c "import json;print(json.dumps(json.load(open('runs/demo/gold/23-reconciliation.json')),indent=2,sort_keys=True))") \
     <(uv run python -c "import json;print(json.dumps(json.load(open('examples/demo/23-reconciliation.json')),indent=2,sort_keys=True))")
```

## Inspeccionar resultados sin instalar un cliente SQL

```bash
uv run python -c "import pyarrow.parquet as p; print(p.read_table('runs/demo/base/silver/fare_payments/data.parquet').to_pylist())"
uv run python -c "import sqlite3; c=sqlite3.connect('runs/demo/base/gold/analytics.sqlite'); print(c.execute('SELECT * FROM daily_route_metrics').fetchall())"
cat runs/demo/run-summary.json
column -s, -t runs/real/gold/23-control-tower.csv | head
```

## Probar HTTP real en el laboratorio base

En una terminal:

```bash
uv run python -m http.server 8765 --bind 127.0.0.1 --directory data/api
```

En otra:

```bash
uv run python -m lake_lab api --api-base http://127.0.0.1:8765/
```

Los casos 09 y 21 del laboratorio integral ya levantan y cierran su propio servidor local durante la ejecución.

## Limpiar

```bash
rm -rf runs lake optional-output
```

Esos directorios están ignorados en Git y se regeneran en cada ejecución.

## Instancias externas

Los adaptadores de [`optional/`](optional/README.md) requieren servicios que debes provisionar tú (S3/MinIO, Kafka, MQTT, PostgreSQL, Delta, Ollama). **No se ejecutaron en este entorno.** Úsalos solo en redes aisladas, con datos ficticios y credenciales efímeras, y nunca contra producción.

## Problemas frecuentes

| Síntoma | Causa y solución |
|---|---|
| `ModuleNotFoundError: pyarrow` | Falta `uv sync`, o estás usando el Python del sistema en vez del entorno |
| La descarga de PyArrow tarda | Son ~60 MB; se descarga una sola vez por entorno |
| `Address already in use` en los casos 09 o 21 | Otro proceso ocupa el puerto local; ciérralo y repite |
| Los conteos no coinciden con la documentación | Borra `runs/` y vuelve a ejecutar el perfil completo; una ejecución parcial deja entradas de casos previos |
| El caso 18 no extrae texto | Los PDF escaneados necesitarían OCR; el laboratorio no lo realiza y lo declara en su salida |
