# Caso 20 — Geodatos — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **No tabular**.

Las paradas tienen coordenadas. Parece una tabla con dos números más, pero no lo es: el orden de los ejes, el sistema de referencia y el tipo de geometría deciden si el mapa sale bien o las paradas aparecen en el océano.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/20.svg](../../diagrams/20.svg) |
| Presentación | [`materiales/ppt/20-geodatos.pptx`](../../../materiales/ppt/20-geodatos.pptx) |
| Guía para novatos | [`materiales/pdf/20-geodatos.pdf`](../../../materiales/pdf/20-geodatos.pdf) |
| Simulación interactiva | [`materiales/simulaciones/20-geodatos.html`](../../../materiales/simulaciones/20-geodatos.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- GeoJSON: colección de entidades, geometría y propiedades.
- El orden es longitud y luego latitud, al revés de como se dice en voz alta.
- Sistema de referencia: WGS84 frente a proyecciones métricas, y por qué importa al medir.
- Índices espaciales: por qué una consulta por proximidad necesita algo más que un B-tree.
- Vectorial frente a ráster: qué problema resuelve cada uno.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Captura** | El GeoJSON original se conserva íntegro en Raw. |
| **Lectura** | Se recorre la colección de entidades, se comprueba que cada geometría sea de tipo `Point` y se extraen sus propiedades. |
| **Validación** | Se verifica el rango: longitud entre −180 y 180, latitud entre −90 y 90, y se declara el orden de los ejes. |
| **Bronze** | Una entidad por registro, con su posición en la colección. |
| **Silver** | Longitud, latitud y ruta validados contra contrato. |
| **Gold** | Paradas por ruta, insumo del caso integrador. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| `json` | GeoJSON es JSON con una estructura acordada. |
| Validación de rango propia | Comprobación explícita de coordenadas. |
| PyArrow | Contrato de las paradas. |

### Hardware y dimensionamiento

Los puntos no piden nada. El ráster sí: una imagen satelital de una región ocupa gigabytes y su procesamiento se parece más al tratamiento de imagen que a la analítica tabular.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| PostGIS | El estándar en bases relacionales con capacidades espaciales e índices GiST. |
| GeoParquet | Geometrías en formato columnar, interoperable con el lago. |
| GeoPandas, GDAL/OGR | Procesamiento y conversión entre decenas de formatos espaciales. |
| WFS/WMS, Mapbox, deck.gl | Publicación y visualización de capas. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 20 --profile demo
```

Lee las paradas y valida rangos.

**Mayor volumen**

```bash
uv run python -m advanced_lab 20 --profile real
```

100 puntos sintéticos.

**Ver el resultado**

```bash
cat runs/demo/gold/20-stops-by-route.json
```

Paradas por ruta.

## 5. Problemas conocidos y cómo se abordan

### Se invierten longitud y latitud

**Por qué ocurre.** GeoJSON exige [lon, lat] pero casi todo el mundo dice «latitud y longitud»; las paradas de Santiago aparecen en China.

**Cómo se aborda.** Declarar el orden en el contrato y validar rangos: una latitud de 120 es imposible y delata la inversión.

### Se mezclan sistemas de referencia

**Por qué ocurre.** Unos datos en WGS84 y otros en una proyección local: las distancias salen mal sin que nada falle.

**Cómo se aborda.** Declarar el sistema de cada conjunto y reproyectar explícitamente antes de operar.

### Se miden distancias en grados

**Por qué ocurre.** Un grado de longitud mide distinto en el ecuador que en Punta Arenas.

**Cómo se aborda.** Reproyectar a un sistema métrico antes de medir, o usar funciones geodésicas.

### Geometrías inválidas

**Por qué ocurre.** Polígonos que se cruzan a sí mismos rompen las operaciones espaciales.

**Cómo se aborda.** Validar la geometría al ingerir y repararla o rechazarla, nunca propagarla.

### Consulta por proximidad sin índice

**Por qué ocurre.** Comparar cada punto con todos es cuadrático y no escala.

**Cómo se aborda.** Índice espacial (GiST, R-tree) o rejilla de teselas.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| GeoParquet | Lleva las geometrías al lago sin perder interoperabilidad. | Maduro y en rápida adopción. |
| H3 y S2: índices jerárquicos de celdas | Convierten la proximidad en comparación de cadenas y simplifican la agregación. | Maduro. |
| Apache Sedona | Procesamiento espacial distribuido sobre Spark. | Maduro para volúmenes grandes. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | S3 con GeoParquet, Athena con funciones espaciales, Location Service. |
| Azure | ADLS Gen2, Synapse con datos espaciales, Azure Maps. |
| Google Cloud | BigQuery GIS con funciones espaciales nativas, Earth Engine para ráster. |

### Pasos de migración

1. Declarar el sistema de referencia como metadato obligatorio del conjunto.
2. Migrar a GeoParquet para conservar la geometría tipada en el lago.
3. Indexar con H3 o S2 si la consulta habitual es por proximidad.
4. Validar y reparar geometrías en la ingesta, no al consultar.

### Qué vigilar

- Los datos de localización de personas son especialmente sensibles y a menudo reidentificables.
- El ráster multiplica el coste de almacenamiento: conviene definir resolución y retención.
- Las licencias de cartografía de terceros restringen el uso; revisarlas antes de integrarlas.

## 8. Qué está simulado

Nada en el mecanismo: el GeoJSON es real y la validación de rangos también. Lo que no hay es índice espacial, reproyección ni operaciones geométricas; sólo puntos.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 20 --profile demo
```

Resultado esperado:

- 4 entidades en DEMO (100 en REAL)
- sistema de referencia: WGS84 lon/lat
- puntos sintéticos validados por rango

Simulación paso a paso en el navegador: [`materiales/simulaciones/20-geodatos.html`](../../../materiales/simulaciones/20-geodatos.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
