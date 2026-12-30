# 05 — Obtención de Excel y evolución de esquemas

![Diagrama del caso Excel](diagrams/05-excel.svg)

**Escenario:** un catálogo administrativo de recorridos llega como XLSX, con dos versiones de formato en dos hojas.

| Campo canónico | hoja v1 | hoja v2 |
|---|---|---|
| route_id | route_id | route_code |
| route_name | name | route_name |
| operator_id | operator | operator_id |
| active | valor por defecto true | active booleano |

En Raw se conservan los bytes del XLSX; Bronze preserva los campos originales y la fila/hoja. Silver convierte las dos variantes al contrato común. La versión 2 tiene prioridad sobre la versión 1 y note queda preservado en Bronze, no se incorpora al contrato Silver.

```bash
uv run python -m lake_lab excel --output lake_excel
```

Resultado: 5 filas, 1 rechazada por ID vacío, 1 actualización de R02, 3 rutas vigentes.

**Ejercicio:** añade una hoja v3 con nueva columna obligatoria y un encabezado modificado. Define un nuevo contrato o una adaptación compatible. Estudia cuándo identificar como inválida una fórmula sin valor calculado, distinguir nulo de cero y evitar que Excel transforme identificadores con ceros a la izquierda.

En producción conviene registrar versiones y vigencias, controlar tipos de celdas, archivos cifrados, macros y antivirus, y no aceptar cambios de esquema sin revisión.
