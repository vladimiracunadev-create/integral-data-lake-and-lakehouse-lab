# Caso 14 — Gobierno, seguridad y calidad — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Gobierno**.

Los pagos llevan identificadores de tarjeta. ¿Quién puede verlos? ¿De dónde salió esta tabla? ¿Cumple sus reglas? Sin respuesta a esas tres preguntas, un lago se convierte en un pantano del que nadie se fía.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/14.svg](../../diagrams/14.svg) |
| Presentación | [`materiales/ppt/14-gobierno.pptx`](../../../materiales/ppt/14-gobierno.pptx) |
| Guía para novatos | [`materiales/pdf/14-gobierno.pdf`](../../../materiales/pdf/14-gobierno.pdf) |
| Simulación interactiva | [`materiales/simulaciones/14-gobierno.html`](../../../materiales/simulaciones/14-gobierno.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Catálogo, metadatos y linaje: qué es cada cosa y para qué sirve.
- Seudonimización con HMAC: por qué no es lo mismo que anonimizar.
- Control de acceso basado en roles y en atributos.
- Reglas de calidad ejecutables (unicidad, no negatividad) y su evidencia.
- Por qué el gobierno se diseña con el dato, no se añade después.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Contrato y huella** | Se lee el contrato de Silver y la huella del conjunto de origen para fijar el linaje. |
| **Seudonimización** | El identificador de tarjeta se sustituye por un HMAC con clave; el dato original no cruza a la tabla publicada. |
| **Política** | Se evalúa una política de roles declarada en JSON y se deja evidencia de qué rol accedió a qué. |
| **Calidad** | Reglas de unicidad de clave y de no negatividad del importe, con su resultado registrado. |
| **Catálogo** | Se publica una entrada con esquema, responsable, linaje y clasificación. |
| **Gold** | Informe de calidad y tabla seudonimizada. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| `hmac` con clave | Seudonimización reproducible pero no reversible sin la clave. |
| JSON | Catálogo, linaje y política, legibles y versionables. |
| PyArrow | Contrato como artefacto verificable. |

### Hardware y dimensionamiento

Despreciable. El coste del gobierno es organizativo: alguien tiene que ser responsable de cada conjunto de datos y mantener la clasificación al día.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| OpenMetadata, DataHub, Microsoft Purview, Glue Catalog | Catálogo con búsqueda, clasificación y responsables. |
| OpenLineage y Marquez | Linaje estándar capturado desde los propios trabajos. |
| Great Expectations, Soda, dbt tests | Reglas de calidad ejecutables en la canalización. |
| IAM, KMS, Lake Formation, Unity Catalog | Permisos efectivos, cifrado y gestión de claves. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 14 --profile demo
```

Produce catálogo, linaje, calidad y evidencia.

**Ver la calidad**

```bash
cat runs/demo/gold/14-quality.json
```

Resultado de las reglas.

**Ver el catálogo**

```bash
ls runs/demo/catalog/
```

Entrada de catálogo y política simulada.

## 5. Problemas conocidos y cómo se abordan

### Se confunde seudonimizar con anonimizar

**Por qué ocurre.** Un HMAC es reversible si se filtra la clave, y sigue permitiendo correlacionar. Legalmente sigue siendo dato personal.

**Cómo se aborda.** Tratar la clave como secreto crítico, rotarla y documentar que el resultado no es anónimo.

### El linaje se documenta a mano

**Por qué ocurre.** Se escribe una vez, el proceso cambia y el documento miente desde el segundo despliegue.

**Cómo se aborda.** Capturar el linaje desde la ejecución (OpenLineage) y no desde un diagrama.

### Las reglas de calidad no cortan nada

**Por qué ocurre.** Se miden, se grafican y nadie actúa; el dato malo llega igual al informe.

**Cómo se aborda.** Definir qué regla bloquea la publicación y qué regla sólo avisa, y cumplirlo.

### Los permisos se dan sobre el almacenamiento

**Por qué ocurre.** Alguien sin acceso a la tabla lee el archivo directamente en el bucket.

**Cómo se aborda.** Permisos en el catálogo y en el almacenamiento, coherentes entre sí: el más laxo es el efectivo.

### Datos personales en entornos de prueba

**Por qué ocurre.** Se copia producción a desarrollo «para probar» y el dato personal se multiplica sin control.

**Cómo se aborda.** Generación sintética o seudonimización irreversible antes de salir de producción.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Malla de datos con gobierno federado | Cada dominio es responsable de su producto, con reglas comunes y cumplimiento automático. | En adopción; exige madurez organizativa. |
| Políticas como código (OPA) | Los permisos se versionan, se revisan y se prueban como el resto del código. | Maduro. |
| Cifrado y computación que preservan la privacidad | Permiten calcular sobre datos protegidos sin exponerlos. | Emergente; aplicable a casos concretos, no general. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | Lake Formation para permisos finos, Glue Catalog, Macie para clasificación, KMS para claves. |
| Azure | Purview para catálogo y clasificación, Unity Catalog, Key Vault. |
| Google Cloud | Dataplex, Data Catalog, DLP API para detección, Cloud KMS. |

### Pasos de migración

1. Registrar cada conjunto con responsable, clasificación y contrato.
2. Emitir linaje desde los trabajos con un estándar abierto.
3. Llevar la seudonimización a un servicio de claves con rotación y auditoría.
4. Hacer que una regla crítica de calidad bloquee la publicación.

### Qué vigilar

- La residencia de datos puede obligar a una región concreta: afecta a la arquitectura entera.
- Los registros de auditoría también son datos personales y tienen su propia retención.
- El derecho de supresión obliga a poder borrar de verdad, incluso en instantáneas históricas.

## 8. Qué está simulado

El **IAM está simulado**: la política se evalúa en memoria y se registra la decisión, pero nada impide realmente el acceso al archivo. Un IAM real aplica permisos efectivos, audita y no se puede eludir leyendo el almacenamiento.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 14 --profile demo
```

Resultado esperado:

- 3 registros procesados
- entrada de catálogo publicada
- linaje: base/silver/fare_payments → silver/14
- reglas de unicidad y no negatividad evaluadas

Simulación paso a paso en el navegador: [`materiales/simulaciones/14-gobierno.html`](../../../materiales/simulaciones/14-gobierno.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
