# Caso 08 — Formatos y archivos comprimidos — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Adquisición**.

Tres socios entregan lo mismo de tres maneras: XML, TSV dentro de un ZIP y texto de ancho fijo comprimido con GZIP. Hay que normalizar las tres, reconciliar lo que está repetido y no abrir un archivo comprimido a ciegas.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/08.svg](../../diagrams/08.svg) |
| Presentación | [`materiales/ppt/08-formatos.pptx`](../../../materiales/ppt/08-formatos.pptx) |
| Guía para novatos | [`materiales/pdf/08-formatos.pdf`](../../../materiales/pdf/08-formatos.pdf) |
| Simulación interactiva | [`materiales/simulaciones/08-formatos.html`](../../../materiales/simulaciones/08-formatos.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Por qué un archivo comprimido es una superficie de ataque y cómo se abre con seguridad.
- Texto de ancho fijo: cuándo aparece y por qué sobrevive en sistemas antiguos.
- XML con espacios de nombres frente a JSON: cuándo conviene cada uno.
- Reconciliar la misma entidad entregada por tres canales distintos.
- Diferencia entre formato de intercambio y formato de almacenamiento analítico.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Captura** | Los tres archivos se conservan tal cual llegan, comprimidos incluidos. |
| **Apertura segura** | El ZIP se lee por entradas conocidas, sin extraer rutas arbitrarias: un nombre como `../../etc/passwd` no debe poder escribir fuera del destino. |
| **Interpretación** | Un lector por formato: `xml.etree`, `csv` con tabulador y corte por posiciones para el ancho fijo. |
| **Bronze** | Tres variantes anotadas con su formato de origen. |
| **Silver** | Se normalizan identificador y severidad a un contrato común y se reconcilian los duplicados idénticos entre canales. |
| **Gold** | Conteo de incidentes por severidad. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| `zipfile`, `gzip` | Lectura de comprimidos de la biblioteca estándar. |
| `xml.etree.ElementTree` | Interpretación de XML. |
| Corte por posiciones | Lectura de ancho fijo según el mapa de columnas acordado. |
| PyArrow | Contrato común de los tres canales. |

### Hardware y dimensionamiento

La descompresión es intensiva en CPU y en memoria. Un archivo pequeño puede expandirse miles de veces (*zip bomb*): hay que acotar el tamaño descomprimido antes de confiar en él.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Apache NiFi | Rutas de adquisición con lectores por formato y contrapresión. |
| AWS Glue, Azure Data Factory | Lectores gestionados para formatos heredados. |
| Apache Avro, Protobuf | Cuando se puede negociar el formato de intercambio con el socio. |
| Parquet, ORC | Formato de destino analítico, nunca de intercambio con el socio. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 08 --profile demo
```

Lee los tres formatos.

**Mayor volumen**

```bash
uv run python -m advanced_lab 08 --profile real
```

300 registros, 200 duplicados reconciliados.

**Ver el resultado**

```bash
cat runs/demo/gold/08-incidents-by-severity.json
```

Incidentes por severidad.

## 5. Problemas conocidos y cómo se abordan

### El ZIP contiene rutas de escape

**Por qué ocurre.** Una entrada llamada `../../config` escribe fuera del destino al extraer sin validar.

**Cómo se aborda.** No extraer: leer la entrada por nombre conocido, validar la ruta resultante y acotar el tamaño.

### Expansión desproporcionada

**Por qué ocurre.** Un archivo de kilobytes se descomprime en gigabytes y agota el disco.

**Cómo se aborda.** Límite explícito de tamaño descomprimido y de número de entradas.

### El ancho fijo cambia una posición

**Por qué ocurre.** Un campo crece un carácter y todas las columnas siguientes se desplazan.

**Cómo se aborda.** Versionar el mapa de posiciones y validar longitud total de línea antes de cortar.

### El XML trae espacios de nombres

**Por qué ocurre.** Las rutas sin prefijo dejan de encontrar los nodos y el lote entra vacío sin error.

**Cómo se aborda.** Declarar el espacio de nombres y fallar si el nodo esperado no aparece.

### La misma entidad llega por dos canales

**Por qué ocurre.** Se cuenta dos veces y el informe infla los incidentes.

**Cómo se aborda.** Reconciliar por clave lógica y registrar cuántos duplicados se fusionaron.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Zstandard | Mejor relación compresión/velocidad que GZIP; ya es el valor por defecto en este laboratorio para Parquet. | Maduro. |
| Apache Arrow Flight | Transporte de datos columnar sin serializar a un formato de texto. | Maduro para integraciones internas. |
| Formatos de archivo con autodescripción | Parquet y Avro llevan su esquema dentro: desaparece el mapa de posiciones externo. | Maduro; el objetivo al que migrar los canales heredados. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | S3 con notificación de evento, Lambda por formato, Glue para normalizar. |
| Azure | Blob Storage con Event Grid, Functions, Data Factory. |
| Google Cloud | Cloud Storage con Pub/Sub, Cloud Functions, Dataflow. |

### Pasos de migración

1. Recibir en una zona de aterrizaje con permisos de sólo escritura para el socio.
2. Analizar el archivo en un entorno aislado antes de procesarlo.
3. Normalizar al contrato común y escribir Parquet particionado.
4. Publicar el informe de reconciliación junto al dato, no aparte.

### Qué vigilar

- Un archivo de un tercero es entrada no confiable: aislamiento y límites antes que confianza.
- Muchos archivos pequeños disparan el coste por petición y degradan la lectura.
- Conviene acordar con el socio una migración a un formato autodescriptivo; el heredado es deuda.

## 8. Qué está simulado

Nada: los tres formatos se leen de verdad, con sus bibliotecas reales. Lo sintético son los datos y el hecho de que los «socios» sean archivos locales.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 08 --profile demo
```

Resultado esperado:

- 12 registros en Bronze
- 4 incidentes en Silver
- 3 formatos distintos
- 8 duplicados reconciliados

Simulación paso a paso en el navegador: [`materiales/simulaciones/08-formatos.html`](../../../materiales/simulaciones/08-formatos.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
