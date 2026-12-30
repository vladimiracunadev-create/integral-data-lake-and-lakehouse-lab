# Caso 17 — Machine Learning

![Esquema de flujo](../../diagrams/17.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/17-ml.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/17-ml.pdf) · [simulación interactiva](../../../materiales/simulaciones/17-ml.html)

## Problema y alcance
Serie temporal de demanda ficticia.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Serie temporal de demanda ficticia.
2. **Adquisición:** Crear conjunto histórico; separar primeras 75% observaciones para ajuste OLS.
3. **Raw / Bronze / Silver:** Guardar historia y predicción con día, real y estimado. Sin fuga temporal; no uso de datos de prueba en entrenamiento.
4. **Gold y consumo:** Métricas MAE, parámetros, comparación con baseline última observación.
5. **Verificación de resultados:** DEMO: 12 días; REAL: 90 días y 23 pruebas temporales.
6. **Recuperación y prueba negativa:** Comparar MAE contra baseline; estudiar estacionalidad, deriva y validación rolling, no prometer precisión futura.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 17 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 17 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 12 días; REAL: 90 días y 23 pruebas temporales.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
scikit-learn, MLflow, feature store, model registry; baseline local OLS realmente ajustado.

## Conceptos y terminología
Training, testing, feature, label, leakage, MAE, MLOps, drift, model registry.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
