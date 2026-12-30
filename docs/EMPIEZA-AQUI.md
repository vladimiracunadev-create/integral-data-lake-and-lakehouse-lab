# 👋 Empieza aquí

Este laboratorio responde a una pregunta: **¿cómo llega un dato desde el sistema que lo produce hasta una consulta analítica, y qué pasa cuando algo falla por el camino?**

No se estudia memorizando una arquitectura. Se estudia ejecutando el recorrido, mirando los archivos que quedan en disco y comparando los conteos con lo que esperabas.

## En 10 minutos

```bash
git clone https://github.com/vladimiracunadev-create/integral-data-lake-and-lakehouse-lab.git
cd integral-data-lake-and-lakehouse-lab
uv sync
uv run python -m advanced_lab all --profile demo
```

Luego abre `runs/demo/` y recorre las carpetas en este orden: `raw/` → `bronze/` → `silver/` → `quarantine/` → `gold/`. Esa secuencia es el laboratorio entero.

Si algo falla, revisa [INSTALL.md](../INSTALL.md).

## Qué mirar primero

| Pregunta | Dónde se responde |
|---|---|
| ¿Qué es Raw, Bronze, Silver y Gold, y por qué no es una sola capa? | [Fundamentos](00-fundamentos.md) |
| ¿Cómo se ve un recorrido completo? | [Caso 01 — CSV](01-csv.md) |
| ¿Qué pasa con un registro inválido? | `runs/demo/quarantine/` y [Caso 01](01-csv.md) |
| ¿Cuál es el mapa de los 23 casos? | [Ruta completa](../advanced_docs/INDEX.md) |
| ¿Qué significa esta palabra? | [Glosario](../advanced_docs/GLOSARIO.md) |
| ¿Qué herramienta se usaría en producción? | [Mapa de tecnologías](../advanced_docs/TECNOLOGIAS.md) |
| ¿Qué es real aquí y qué está simulado? | [Estado honesto](ESTADO.md) |

## Las tres rutas de estudio

### 1. Ruta corta — entender el recorrido (6 casos)
Sigue [BASE-LAB.md](../BASE-LAB.md) y los documentos `docs/00` a `docs/09`. Cubre archivo delimitado, API paginada, CDC, eventos, Excel con evolución de esquema e integración Gold. Es la base: no avances sin ella.

```bash
uv run python -m lake_lab all
```

### 2. Ruta completa — arquitectura de datos (23 casos)
Recorre la [ruta de 23 casos](../advanced_docs/INDEX.md) en orden. Cada caso tiene esquema, instancia DEMO, instancia REAL y entregables. Añade gobierno, lakehouse, orquestación, BI, ML, RAG, geodatos, serving y observabilidad.

```bash
uv run python -m advanced_lab all --profile demo
uv run python -m advanced_lab all --profile real
```

### 3. Ruta de infraestructura — servicios reales
Cuando domines la ruta completa, lleva un caso a infraestructura auténtica con los adaptadores de [`optional/`](../optional/README.md). Requiere provisionar servicios y asumir sus costos y riesgos; **no se ejecutaron en este entorno**.

## Cómo estudiar cada caso

1. **Predice antes de ejecutar.** ¿Cuántos registros llegarán a Bronze? ¿Cuántos a Silver? ¿Cuántos a cuarentena? Anótalo.
2. **Ejecuta la instancia DEMO** y compara con tu predicción. Donde te equivocaste está la lección.
3. **Ubica las capas en disco** y abre los archivos. Identifica el grano, la clave lógica, el contrato y el punto de control.
4. **Ejecuta la instancia REAL** y observa qué cambia con el volumen y con la persistencia auténtica.
5. **Rompe algo**: borra un checkpoint, repite una ejecución, corrompe un campo. Explica el resultado.
6. **Responde los entregables** del caso sin mirar la documentación.

## Qué debes poder explicar al terminar

- De dónde viene el dato, cómo se obtiene y con qué contrato.
- Qué responsabilidad cumple cada capa y por qué la nomenclatura no la sustituye.
- Cuál es el grano de cada producto y por qué un *join* equivocado lo rompe.
- Qué se rechaza, dónde queda y cómo se reprocesa.
- Qué garantiza el sistema y qué **no** garantiza.
- Qué tecnología elegirías para un volumen, una latencia, un costo y una exigencia de seguridad dados, y por qué.

## Antes de seguir

Lee el [estado honesto](ESTADO.md). Saber qué está simulado es parte del aprendizaje: confundir una cola SQLite con Kafka es exactamente el error que este laboratorio intenta evitar.
