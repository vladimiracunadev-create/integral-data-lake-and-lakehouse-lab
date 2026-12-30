# Caso 09 — API con webhook firmado — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Adquisición**.

En vez de preguntar cada cinco minutos si hay novedades, el proveedor avisa. Eso invierte la responsabilidad: ahora hay que exponer un extremo, verificar que quien llama es quien dice ser y responder rápido sin perder nada.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/09.svg](../../diagrams/09.svg) |
| Presentación | [`materiales/ppt/09-webhook.pptx`](../../../materiales/ppt/09-webhook.pptx) |
| Guía para novatos | [`materiales/pdf/09-webhook.pdf`](../../../materiales/pdf/09-webhook.pdf) |
| Simulación interactiva | [`materiales/simulaciones/09-webhook.html`](../../../materiales/simulaciones/09-webhook.html) |
| Código | [`advanced_lab/lab.py`](../../../advanced_lab/lab.py) |

## 1. Qué contiene este caso

- Diferencia entre sondeo y suscripción, y cuándo conviene cada uno.
- Verificación de firma HMAC: por qué el secreto no viaja y la firma sí.
- Por qué un extremo de recepción debe aceptar rápido y procesar después.
- Reintentos del proveedor y por qué la recepción tiene que ser idempotente.
- Contratos alternativos: GraphQL, OData y SOAP frente a REST.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Servidor real** | Se levanta un `ThreadingHTTPServer` en `127.0.0.1` con puerto efímero: HTTP auténtico, no una simulación. |
| **Firma** | El emisor calcula HMAC sobre el cuerpo y lo manda en una cabecera; el receptor recalcula y compara antes de aceptar. |
| **Recepción** | Se responde `202 Accepted` y se conservan los bytes aceptados en Raw. |
| **Contratos alternativos** | Se interpretan además tres respuestas de ejemplo con forma GraphQL, OData y SOAP. |
| **Silver** | Identificador único de alerta y tipo validados. |
| **Gold** | Conteo de alertas, que alimenta el caso integrador. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| `http.server` (`ThreadingHTTPServer`) | Servidor HTTP real en bucle local. |
| `hmac` y `hashlib` | Firma y verificación con comparación en tiempo constante. |
| `urllib` | Emisor que publica el evento firmado. |
| PyArrow | Contrato de las alertas. |

### Hardware y dimensionamiento

Un extremo de recepción se dimensiona por eventos por segundo y por el tiempo máximo de respuesta que tolera el proveedor. Si se procesa dentro de la petición, la latencia del destino se convierte en latencia del emisor.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| API Gateway + Lambda, Azure Functions, Cloud Run | Recepción gestionada con escalado automático. |
| Kafka, SQS, Pub/Sub | Encolar el evento aceptado y procesarlo fuera de la petición. |
| FastAPI tras un proxy inverso | Cuando se opera la recepción en infraestructura propia. |
| Svix, Hookdeck | Gestión de entrega, reintentos y firma de webhooks como servicio. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m advanced_lab 09 --profile demo
```

Levanta el servidor, firma y publica tres eventos.

**Mayor volumen**

```bash
uv run python -m advanced_lab 09 --profile real
```

48 publicaciones por webhook.

**Ver las alertas**

```bash
cat runs/demo/gold/09-alerts.json
```

El producto final.

## 5. Problemas conocidos y cómo se abordan

### No se verifica la firma

**Por qué ocurre.** Cualquiera que conozca la URL puede inyectar eventos falsos en el lago.

**Cómo se aborda.** HMAC sobre el cuerpo con comparación en tiempo constante, y rechazo con `401` si no cuadra.

### Se procesa dentro de la petición

**Por qué ocurre.** Si el destino se ralentiza, el proveedor agota su espera, reintenta y multiplica la carga.

**Cómo se aborda.** Aceptar, persistir y encolar; procesar fuera de la petición.

### El proveedor reintenta y duplica

**Por qué ocurre.** Un `202` perdido en la red provoca un reenvío del mismo evento.

**Cómo se aborda.** Deduplicar por identificador de evento: la recepción tiene que ser idempotente.

### No hay historial de lo recibido

**Por qué ocurre.** Si el procesamiento falla, el evento ya no existe en ningún sitio.

**Cómo se aborda.** Guardar los bytes aceptados en Raw antes de interpretarlos.

### El extremo queda expuesto sin límite

**Por qué ocurre.** Una avalancha, intencionada o no, tumba el servicio.

**Cómo se aborda.** Límite de tasa, tamaño máximo de cuerpo y autenticación antes de cualquier trabajo.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| CloudEvents | Sobre estándar para metadatos de eventos: facilita interoperar entre proveedores. | Maduro. |
| AsyncAPI | Especificación de interfaces dirigidas por eventos, análoga a OpenAPI. | En adopción. |
| Webhooks con mTLS y firmas rotables | Autenticación mutua y rotación de secretos sin cortar el servicio. | Maduro en proveedores grandes. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | API Gateway, Lambda para validar la firma, SQS para desacoplar, S3 para Raw. |
| Azure | API Management, Functions, Service Bus, ADLS Gen2. |
| Google Cloud | Cloud Endpoints o Cloud Run, Pub/Sub, Cloud Storage. |

### Pasos de migración

1. Publicar el extremo tras una pasarela con límite de tasa y tamaño máximo.
2. Validar la firma en el borde y rechazar antes de consumir recursos.
3. Persistir el cuerpo aceptado y encolar; responder de inmediato.
4. Procesar desde la cola con reintentos y cola de mensajes fallidos.

### Qué vigilar

- El secreto de firma necesita rotación sin interrupción: dos secretos válidos durante la ventana de cambio.
- Una cola de fallidos sin nadie que la vigile es pérdida de datos diferida.
- El proveedor no garantiza orden: el consumidor debe tolerar eventos desordenados.

## 8. Qué está simulado

El HTTP, la firma HMAC y los códigos de estado son **reales**. Lo que no hay es una pasarela, ni límite de tasa, ni autenticación mutua, ni un proveedor externo de verdad al otro lado.

## 9. DEMO funcional

```bash
uv run python -m advanced_lab 09 --profile demo
```

Resultado esperado:

- 6 registros en Bronze
- 6 alertas en Silver
- 3 publicaciones por webhook firmado
- 3 contratos alternativos interpretados

Simulación paso a paso en el navegador: [`materiales/simulaciones/09-webhook.html`](../../../materiales/simulaciones/09-webhook.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
