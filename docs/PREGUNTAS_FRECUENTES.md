# ❓ Preguntas frecuentes

## Sobre el laboratorio

**¿Necesito una cuenta cloud, Docker o un clúster?**
No. La ruta completa de los 23 casos corre en una máquina con Python y tres dependencias. Solo los adaptadores opcionales de [`optional/`](../optional/README.md) requieren servicios externos, y son opcionales.

**¿Cuál es la diferencia entre DEMO y REAL?**
DEMO usa pocos registros para que puedas seguir cada paso y contar a mano. REAL usa mayor volumen, persistencia auténtica (Parquet, SQLite), HTTP real en `127.0.0.1` y lectura real de PDF. Mismo recorrido funcional, distinta escala y distinto grado de autenticidad técnica. El detalle está en el [estado honesto](ESTADO.md).

**¿Y la instancia «REAL externa»?**
Es una guía y un adaptador para desplegar el caso sobre infraestructura que provisionas tú (Kafka, PostgreSQL, S3, Delta…). **No se ejecutó en este entorno** y así está declarado. No se presenta una simulación como si fuera un servicio real.

**¿Puedo empezar por el caso 13 porque me interesa el lakehouse?**
Puedes, pero el CLI resolverá sus dependencias de entrada y entenderás la mitad. El orden existe porque cada caso asume el grano, el contrato y el linaje de los anteriores. Haz al menos los casos 01 a 06.

**¿Por qué dos laboratorios, `lake_lab` y `advanced_lab`?**
`lake_lab` es el laboratorio original de 6 casos, conservado íntegro con su documentación en `docs/`. `advanced_lab` lo amplía a 23 casos y escribe su salida en `runs/`. Se mantienen separados para no romper el material base.

## Sobre la ejecución

**¿Por qué mis conteos no coinciden con la documentación?**
Casi siempre por una ejecución parcial: `runs/` conserva la salida de casos anteriores. Borra el directorio y ejecuta el perfil completo:

```bash
rm -rf runs && uv run python -m advanced_lab all --profile demo
```

**¿Es seguro ejecutarlo dos veces?**
Sí, y conviene hacerlo. El pipeline es idempotente por clave lógica: repetir una ejecución no duplica registros en Bronze ni en Silver, y el checkpoint de CDC no retrocede. Una de las pruebas verifica exactamente eso.

**¿Dónde quedan los registros rechazados?**
En `runs/{perfil}/quarantine/{caso}/records.jsonl`, con el motivo. Un registro inválido no se descarta en silencio: se aparta, se cuenta y se puede reprocesar. Es el comportamiento que se enseña.

**¿Por qué un pago referencia una tarjeta que ya no está vigente?**
Porque el hecho histórico no se borra cuando cambia la dimensión. El caso integrador lo reporta como `payments_without_current_card`: es una reconciliación esperada, no un error.

**El caso 18 no extrae texto de un PDF que le puse.**
Si es un escaneo, necesita OCR y el laboratorio no lo realiza; su propia salida lo declara (`"ocr": "not performed"`). Solo lee PDF con capa de texto.

**¿Por qué los casos 09 y 21 abren un puerto?**
Para ejercitar HTTP real: un servidor en `127.0.0.1` con puerto efímero, que se cierra al terminar. No se expone en la red. Si ves `Address already in use`, otro proceso ocupa el puerto.

## Sobre el contenido

**¿Los datos son reales?**
No. Todos son sintéticos y el escenario de transporte público es **ficticio**: rutas, tarifas, tarjetas y abordajes están inventados y no representan a ningún operador ni estadística oficial ([DATA_LICENSES.md](../DATA_LICENSES.md)).

**¿Por qué los duplicados y los montos inválidos están ahí?**
A propósito. Son el material didáctico: sin datos sucios no se aprende validación, cuarentena ni reconciliación. No los corrijas en los fixtures.

**¿Raw y Bronze no son lo mismo?**
En este laboratorio no: Raw conserva la captura original con su `sha256=`, Bronze conserva los registros interpretados con metadatos de procedencia. En otras arquitecturas sí coinciden. La nomenclatura no sustituye las responsabilidades, y esa es justamente la lección.

**¿Por qué todo está en UTC?**
Porque mezclar zonas antes de agrupar es un error caro y frecuente. Para reporting chileno hay que decidir la zona de negocio (`America/Santiago`) y aplicarla **antes** de agrupar por fecha, no al rotular el resultado.

**¿Esto me prepara para un puesto de ingeniero de datos?**
Te prepara para **explicar y ejecutar** el recorrido de un dato y para razonar la elección de herramientas por volumen, latencia, costo, seguridad y operabilidad. No sustituye experiencia con infraestructura real ni promete empleo, certificación ni ingresos.

## Sobre contribuir

**Encontré un error en un conteo.**
Abre un issue con la plantilla de error, indicando el comando exacto, el perfil y la salida obtenida frente a la esperada.

**Quiero añadir un caso.**
Lee [AGENTS.md](../AGENTS.md) y [CONTRIBUTING.md](../CONTRIBUTING.md) primero: todo caso nuevo exige ubicación arquitectónica, esquema SVG, instancias DEMO y REAL, pruebas y declaración explícita de lo que queda simulado.

**¿Qué licencia tiene?**
Doble: el código es MIT ([LICENSE](../LICENSE)) y el contenido educativo es CC BY-NC-SA 4.0 ([LICENSE-CONTENT.md](../LICENSE-CONTENT.md)).
