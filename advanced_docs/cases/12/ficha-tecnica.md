# Caso 12 — Object storage, particiones y compactación — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Almacenamiento**.

La telemetría ya validada hay que guardarla de forma que se pueda consultar sin leerlo todo. Aquí se decide cómo se nombra cada objeto, cómo se parte por fecha y por qué miles de archivos diminutos arruinan el rendimiento.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/12.svg](../../diagrams/12.svg) |
| Presentación | [`materiales/ppt/12-object-storage.pptx`](../../../materiales/ppt/12-object-storage.pptx) |
| Guía para novatos | [`materiales/pdf/12-object-storage.pdf`](../../../materiales/pdf/12-object-storage.pdf) |
| Simulación interactiva | [`materiales/simulaciones/12-object-storage.html`](../../../materiales/simulaciones/12-object-storage.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Qué es un almacén de objetos y en qué se diferencia de un sistema de archivos.
- Diseño de la clave del objeto: el prefijo es el índice.
- Particionado por fecha y poda de particiones al consultar.
- El problema de los archivos pequeños y qué hace la compactación.
- Por qué columnar con compresión cambia el coste de leer.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Diseño de clave** | Las claves se construyen por fecha: `objects/dt=2026-12-01/part-0.parquet`; el prefijo permite descartar particiones sin abrirlas. |
| **Escritura** | Parquet comprimido con ZSTD, que mejora la relación tamaño/velocidad frente a GZIP. |
| **Manifiesto** | Se registra clave, tamaño, SHA-256 y número de registros por partición. |
| **Compactación** | Las partes pequeñas de una misma partición se fusionan en archivos mayores. |
| **Reconciliación** | La suma de registros del manifiesto se compara con el total de Silver. |
| **Gold** | Inventario de objetos y reconciliación de filas. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| PyArrow con ZSTD | Escritura columnar comprimida y lectura por columnas. |
| Sistema de archivos local | Sustituye al almacén de objetos; misma lógica de clave. |
| `hashlib` | Huella por objeto para el manifiesto. |

### Hardware y dimensionamiento

El equilibrio está entre tamaño de archivo y paralelismo: archivos de 128 a 512 MB suelen ser el punto dulce. Muchos pequeños saturan de peticiones; pocos enormes impiden repartir el trabajo.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Amazon S3, Azure ADLS Gen2, Google Cloud Storage | Almacén de objetos gestionado con durabilidad replicada. |
| MinIO, Ceph | Almacén compatible con S3 en infraestructura propia. |
| Apache Iceberg, Delta Lake | Compactación y mantenimiento gestionados sobre el almacén. |
| Parquet, ORC | Formatos columnares con estadísticas por bloque. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 12 --profile demo
```

Escribe y cataloga las particiones.

**Mayor volumen**

```bash
uv run python -m advanced_lab 12 --profile real
```

400 filas en 9 objetos.

**Ver el manifiesto**

```bash
cat runs/demo/gold/12-object-manifest.json
```

Clave, tamaño, hash y filas por partición.

**Probar S3 real**

```bash
uv run --with boto3 python optional/real_connectors.py s3 runs/real/silver/11/part.parquet
```

Requiere bucket propio; no ejecutado aquí.

## 5. Problemas conocidos y cómo se abordan

### Miles de archivos diminutos

**Por qué ocurre.** Cada consulta paga una petición por archivo y los metadatos dominan el tiempo total.

**Cómo se aborda.** Compactar por partición hasta un tamaño objetivo y evitar escribir por cada mensaje.

### La partición elegida no se usa al filtrar

**Por qué ocurre.** Se parte por dispositivo pero siempre se consulta por fecha: no se descarta nada.

**Cómo se aborda.** Particionar por la columna por la que realmente se filtra, y medirlo.

### Sobreparticionado

**Por qué ocurre.** Partir por hora y por dispositivo genera millones de prefijos con pocos bytes cada uno.

**Cómo se aborda.** Partir por la granularidad mínima útil; el resto se resuelve con estadísticas del fichero.

### Se asume un sistema de archivos

**Por qué ocurre.** Renombrar un «directorio» en un almacén de objetos no es atómico ni barato: es copiar y borrar.

**Cómo se aborda.** Tratar la clave como identificador inmutable y publicar cambios con un puntero, como en el caso 13.

### Nadie borra nada

**Por qué ocurre.** Las versiones antiguas y los intentos fallidos se acumulan y la factura crece en silencio.

**Cómo se aborda.** Políticas de ciclo de vida y mantenimiento periódico con retención declarada.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Apache Iceberg con compactación automática | El mantenimiento deja de ser un trabajo propio y pasa a ser parte de la tabla. | Maduro y en rápida adopción. |
| Clases de almacenamiento inteligentes | Los objetos migran solos a niveles más baratos según el acceso. | Maduro. |
| Parquet con índices y estadísticas enriquecidas | Descarte de bloques más fino sin necesidad de más particiones. | En evolución activa. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | S3 con prefijos por fecha, políticas de ciclo de vida, Athena con poda de particiones. |
| Azure | ADLS Gen2 con espacio de nombres jerárquico, niveles de acceso, Synapse Serverless. |
| Google Cloud | Cloud Storage con clases Nearline y Coldline, BigQuery con tablas externas. |

### Pasos de migración

1. Sustituir la ruta local por una clave de objeto, conservando el mismo diseño de prefijo.
2. Registrar la tabla en el catálogo para que el motor pode particiones.
3. Programar compactación y limpieza de versiones antiguas.
4. Aplicar políticas de ciclo de vida acordes a la retención acordada.

### Qué vigilar

- El listado de objetos se factura y es lento con millones de claves: el catálogo evita listar.
- Sacar datos de la nube (tráfico de salida) suele costar más que guardarlos.
- El cifrado y el versionado de objetos cambian el coste; conviene decidirlos al principio.

## 8. Qué está simulado

El almacén de objetos es **el sistema de archivos local**. Falta la durabilidad replicada, la consistencia distribuida, el control de acceso por objeto y el modelo de coste por petición, que es justamente lo que decide el diseño.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 12 --profile demo
```

Resultado esperado:

- 1 objeto en DEMO (9 en REAL)
- 400 filas totales en REAL
- compresión ZSTD
- manifiesto con hash por partición

Simulación paso a paso en el navegador: [`materiales/simulaciones/12-object-storage.html`](../../../materiales/simulaciones/12-object-storage.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
