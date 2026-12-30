# Caso 05 — Excel

![Esquema de flujo](../../diagrams/05.svg)

> **Materiales de este caso:** [ficha técnica](ficha-tecnica.md) · [presentación](../../../materiales/ppt/05-excel.pptx) · [guía para novatos (PDF)](../../../materiales/pdf/05-excel.pdf) · [simulación interactiva](../../../materiales/simulaciones/05-excel.html)

## Problema y alcance
Catálogo de rutas en hojas XLSX v1/v2.

## Recorrido de comienzo a fin
1. **Origen y contrato:** Catálogo de rutas en hojas XLSX v1/v2.
2. **Adquisición:** Leer un libro completo con openpyxl; mapeo explícito de versiones.
3. **Raw / Bronze / Silver:** Raw conserva libro; Bronze registra hoja y fila; Silver aplica contrato común.
4. **Gold y consumo:** Dimensión vigente de rutas.
5. **Verificación de resultados:** DEMO: 3 rutas vigentes; REAL: catálogo de 5 rutas y modificación de R02.
6. **Recuperación y prueba negativa:** Agrega columna nueva, cambia encabezado, introduce identificador vacío.

## DEMO — comprensión del recorrido
Ejecuta desde la raíz del repositorio:
```bash
uv run python -m advanced_lab 05 --profile demo
```
Inspecciona `runs/demo/`. Antes de ejecutar, predice conteos y reglas. Ubica Raw/Bronze/Silver/Gold y compara registros originales con la salida.

## REAL — instancia local funcional de negocio
```bash
uv run python -m advanced_lab 05 --profile real
```
La instancia utiliza datos sintéticos realistas de mayor volumen y, cuando aplica, software/servidores locales auténticos. Resultados de referencia: DEMO: 3 rutas vigentes; REAL: catálogo de 5 rutas y modificación de R02.
No supone despliegue empresarial ni datos personales reales.

## REAL EXTERNA — cómo conectar la tecnología de producción
Exportaciones ERP, SharePoint o repositorio autorizado; controles de fórmulas y cambios de tipo.

## Conceptos y terminología
Schema drift, schema evolution, backward compatibility, default, null, type coercion.

## Entregables para aprobar
- Explicar el esquema sin memorizar únicamente la marca tecnológica.
- Evidencia de ejecución DEMO y REAL, conteos reconciliados y resultado Gold.
- Identificar la granularidad, la clave lógica, el contrato y los puntos de control.
- Ejecutar o documentar la prueba de fallo y explicar límites y recuperación.
- Documentar qué tecnología real se utilizó, y qué mecanismos siguen simulados.

Código: `lake_lab/pipeline.py` (casos 01–06) o `advanced_lab/lab.py` (07–23). Para infraestructura externa: [conectores](../../../optional/README.md).
