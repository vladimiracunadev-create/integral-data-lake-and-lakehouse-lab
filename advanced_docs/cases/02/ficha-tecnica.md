# Caso 02 — API REST paginada — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Adquisición**.

Un servicio expone la ocupación de los buses en páginas JSON. Aquí el dato no llega: hay que ir a buscarlo, página a página, sin perder ninguna, sin repetir y sin quedarse colgado si el servidor deja de responder.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/02.svg](../../diagrams/02.svg) |
| Presentación | [`materiales/ppt/02-api.pptx`](../../../materiales/ppt/02-api.pptx) |
| Guía para novatos | [`materiales/pdf/02-api.pdf`](../../../materiales/pdf/02-api.pdf) |
| Simulación interactiva | [`materiales/simulaciones/02-api.html`](../../../materiales/simulaciones/02-api.html) |
| Código | [`lake_lab/pipeline.py`](../../../lake_lab/pipeline.py) |

## 1. Qué contiene este caso

- Diferencia entre paginación por cursor y por desplazamiento, y por qué la segunda se desincroniza.
- Cómo se acota un bucle de paginación para que un cursor defectuoso no lo deje infinito.
- Qué significa que una lectura sea idempotente cuando hay reintentos.
- Por qué Raw guarda la respuesta de cada página por separado.
- Límites de tasa, tiempos de espera y reintentos con espera creciente.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Captura** | GET sobre la primera página; la respuesta se conserva íntegra antes de interpretarla. |
| **Paginación** | Se sigue el campo `next` hasta que viene vacío, con un tope de iteraciones que corta un cursor cíclico. |
| **Raw** | Una captura por página bajo su propio hash: se puede reconstruir la sesión completa de descarga. |
| **Bronze** | Se recorre `items` de cada página; cada observación anota de qué página y posición salió. |
| **Silver** | Se valida `observation_id` y que la ocupación sea un entero; el contrato PyArrow fija los tipos. |
| **Gold** | Media de ocupación por ruta y día. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| `urllib` de la biblioteca estándar | Hacer las peticiones HTTP sin dependencias externas. |
| `http.server` | Levantar un servidor local real contra el que practicar. |
| `json` | Interpretar la respuesta y preservar la estructura anidada. |
| PyArrow | Contrato de tipos y Parquet. |

### Hardware y dimensionamiento

Irrelevante en local. En producción la restricción es la red y el límite de tasa del proveedor: una API que admite 10 peticiones por segundo marca el techo de ingesta, por mucha CPU que sobre.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Airbyte, Fivetran, Meltano | Cuando hay muchas APIs y el coste está en mantener conectores. |
| Apache NiFi | Flujos de adquisición con control visual de contrapresión. |
| AWS Step Functions, Azure Logic Apps | Orquestar paginación larga con estado persistido. |
| OpenAPI + generadores de cliente | Cuando el proveedor publica especificación y conviene no escribir el cliente a mano. |

## 4. Puesta en marcha

**Ejecutar offline**

```bash
uv run python -m lake_lab api
```

Usa fixtures locales; no necesita red.

**Levantar un servidor real**

```bash
uv run python -m http.server 8765 --bind 127.0.0.1 --directory data/api
```

En una terminal aparte.

**Apuntar el caso al servidor**

```bash
uv run python -m lake_lab api --api-base http://127.0.0.1:8765/
```

Mismo recorrido, HTTP auténtico.

**Comprobar las páginas**

```bash
ls lake/raw/api/
```

Una captura por página descargada.

## 5. Problemas conocidos y cómo se abordan

### La paginación por desplazamiento se desincroniza

**Por qué ocurre.** Si se insertan filas mientras se pagina, `offset=100` ya no apunta al mismo sitio: se saltan o se repiten registros.

**Cómo se aborda.** Paginar por cursor estable sobre una clave ordenada, o fijar una instantánea de lectura.

### El bucle no termina

**Por qué ocurre.** Un `next` que apunta a sí mismo deja el proceso girando y consumiendo cuota.

**Cómo se aborda.** Tope duro de iteraciones y detección de cursor repetido, como hace este caso.

### El proveedor aplica límite de tasa

**Por qué ocurre.** Las peticiones empiezan a devolver 429 y el lote queda a medias.

**Cómo se aborda.** Respetar `Retry-After`, espera creciente con aleatoriedad y reanudar desde el último cursor confirmado.

### Un reintento duplica registros

**Por qué ocurre.** La petición llegó pero la respuesta se perdió; el cliente reintenta.

**Cómo se aborda.** Deduplicar por clave lógica en Silver: la idempotencia se resuelve en el destino, no en la red.

### El JSON cambia de forma

**Por qué ocurre.** Un campo pasa de escalar a lista, o se anida un nivel más.

**Cómo se aborda.** Validar contra el contrato y mandar a cuarentena; nunca aplanar a ciegas.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| GraphQL | El cliente pide exactamente los campos que necesita y evita descargar de más. | Maduro, pero complica el control de coste y la caché. |
| Webhooks y suscripciones en lugar de sondeo | El proveedor empuja el cambio y desaparece la paginación periódica. | Maduro; el caso 09 lo implementa. |
| AsyncAPI | Especificación análoga a OpenAPI para interfaces dirigidas por eventos. | En adopción. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | Lambda o Glue para la descarga, S3 para Raw, Step Functions para la paginación con estado, Secrets Manager para las credenciales. |
| Azure | Functions o Data Factory, ADLS Gen2 para Raw, Key Vault para las credenciales. |
| Google Cloud | Cloud Functions o Dataflow, Cloud Storage para Raw, Secret Manager para las credenciales. |

### Pasos de migración

1. Sacar la credencial del código y llevarla a un gestor de secretos con rotación.
2. Persistir el cursor fuera del proceso para poder reanudar tras un fallo.
3. Guardar cada respuesta en object storage antes de interpretarla.
4. Encapsular el límite de tasa en una cola para que la concurrencia no lo desborde.

### Qué vigilar

- Una función sin servidor tiene tiempo máximo de ejecución: una paginación larga debe poder reanudarse.
- El tráfico de salida se factura; descargar lo mismo cada noche es coste puro.
- Las credenciales en variables de entorno quedan en registros y plantillas: usar gestor de secretos.

## 8. Qué está simulado

Nada: el HTTP es real cuando se apunta al servidor local, y los fixtures reproducen respuestas con la misma estructura que la API simulada.

## 9. DEMO funcional

```bash
uv run python -m lake_lab api
```

Resultado esperado:

- 2 páginas descargadas
- 4 registros en Bronze
- 3 válidos en Silver
- 1 rechazado

Simulación paso a paso en el navegador: [`materiales/simulaciones/02-api.html`](../../../materiales/simulaciones/02-api.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
