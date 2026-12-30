# Caso 17 — Machine learning sobre datos del lago — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Explotación**.

Con el histórico de demanda se ajusta un modelo y se predicen los días siguientes. Lo importante aquí no es el modelo —es una regresión lineal— sino no hacer trampa: no mirar el futuro al entrenar y comparar contra un baseline.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/17.svg](../../diagrams/17.svg) |
| Presentación | [`materiales/ppt/17-ml.pptx`](../../../materiales/ppt/17-ml.pptx) |
| Guía para novatos | [`materiales/pdf/17-ml.pdf`](../../../materiales/pdf/17-ml.pdf) |
| Simulación interactiva | [`materiales/simulaciones/17-ml.html`](../../../materiales/simulaciones/17-ml.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Separación temporal entrenamiento/prueba: por qué no vale una división aleatoria.
- Fuga de información: cómo se cuela el futuro en el entrenamiento sin darse cuenta.
- Por qué un modelo sin baseline no significa nada.
- MAE: qué mide y qué no mide.
- Deriva: por qué un modelo que funcionaba deja de funcionar.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Conjunto** | Se construye la serie histórica de demanda diaria. |
| **División temporal** | El primer 75 % entrena, el 25 % final evalúa; nunca al revés y nunca aleatorio. |
| **Ajuste** | Regresión por mínimos cuadrados calculada de verdad, con sus parámetros registrados. |
| **Evaluación** | MAE sobre el tramo de prueba, comparado con un baseline que repite la última observación. |
| **Silver** | Tabla con día, valor real y valor estimado. |
| **Gold** | Métricas, parámetros y comparación contra el baseline. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| Álgebra con la biblioteca estándar | Mínimos cuadrados sin dependencias. |
| PyArrow | Conjunto de entrenamiento y predicciones en Parquet. |
| JSON | Métricas y parámetros del modelo. |

### Hardware y dimensionamiento

Una regresión no pide nada. El coste real del aprendizaje automático está en preparar los atributos y en reentrenar: esa es la parte que escala mal, no el ajuste.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| scikit-learn | Modelos clásicos con validación y canalizaciones. |
| MLflow | Registro de experimentos, parámetros, métricas y modelos. |
| Feast, Tecton | Almacén de atributos coherente entre entrenamiento y servicio. |
| SageMaker, Azure ML, Vertex AI | Entrenamiento, registro y despliegue gestionados. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 17 --profile demo
```

12 días, ajuste y evaluación.

**Mayor volumen**

```bash
uv run python -m advanced_lab 17 --profile real
```

90 días, 67 de entrenamiento y 23 de prueba.

**Ver la evaluación**

```bash
cat runs/demo/gold/17-evaluation.json
```

MAE, parámetros y baseline.

## 5. Problemas conocidos y cómo se abordan

### División aleatoria en una serie temporal

**Por qué ocurre.** El modelo entrena con días posteriores a los que evalúa; el resultado es excelente y completamente falso.

**Cómo se aborda.** División estrictamente temporal; es lo que implementa este caso.

### Fuga por atributos calculados sobre todo el conjunto

**Por qué ocurre.** Normalizar con la media global mete información del futuro en el entrenamiento.

**Cómo se aborda.** Calcular las estadísticas sólo sobre el tramo de entrenamiento y aplicarlas al de prueba.

### No hay baseline

**Por qué ocurre.** Un MAE de 8 no dice nada si repetir el último valor da 7.

**Cómo se aborda.** Comparar siempre contra un baseline trivial y publicar ambos.

### Los atributos de entrenamiento no son los de producción

**Por qué ocurre.** En producción un atributo no está disponible a tiempo y el modelo recibe otra cosa.

**Cómo se aborda.** Almacén de atributos o, como mínimo, el mismo código de preparación en ambos caminos.

### El modelo envejece sin que nadie mire

**Por qué ocurre.** Cambia el comportamiento y el error crece mes a mes en silencio.

**Cómo se aborda.** Vigilar la deriva de entrada y de predicción, con umbral de reentrenamiento declarado.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Almacén de atributos | Elimina la diferencia entre entrenamiento y servicio, que es la causa más común de fallo. | Maduro. |
| Validación temporal deslizante | Evaluación más honesta en series, con varios cortes sucesivos. | Maduro; pendiente en este laboratorio. |
| Modelos base para series temporales | Modelos preentrenados que predicen sin ajuste específico. | Emergente; prometedores, aún poco contrastados en producción. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | SageMaker para entrenar y registrar, Feature Store, S3 para los conjuntos. |
| Azure | Azure ML con registro de modelos y puntos de servicio gestionados. |
| Google Cloud | Vertex AI con canalizaciones, almacén de atributos y vigilancia de modelos. |

### Pasos de migración

1. Versionar el conjunto de entrenamiento junto con el código que lo genera.
2. Registrar cada experimento con sus parámetros y métricas.
3. Publicar el modelo en un registro con etapas y aprobación.
4. Instrumentar la vigilancia de deriva antes de servir predicciones.

### Qué vigilar

- Un modelo sin conjunto de entrenamiento versionado no es reproducible, y por tanto no es auditable.
- El coste de inferencia en continuo suele superar al de entrenamiento.
- Si la predicción afecta a personas, hacen falta explicabilidad y revisión de sesgo, no sólo exactitud.

## 8. Qué está simulado

Nada en el método: el ajuste por mínimos cuadrados, la división temporal y el MAE son reales. Lo que no hay es registro de experimentos, almacén de atributos, vigilancia de deriva ni despliegue del modelo.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 17 --profile demo
```

Resultado esperado:

- 12 días en Bronze
- 9 de entrenamiento y 3 de prueba
- MAE 3,63 comparado con el baseline

Simulación paso a paso en el navegador: [`materiales/simulaciones/17-ml.html`](../../../materiales/simulaciones/17-ml.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
