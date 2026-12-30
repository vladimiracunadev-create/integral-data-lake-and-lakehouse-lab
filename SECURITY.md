# 🔐 Seguridad

## Alcance
Este repositorio es **material educativo ejecutable**: documentación en Markdown, datos sintéticos y código Python que escribe archivos en un directorio local (`runs/`, `lake/`). No incluye credenciales, no procesa datos personales y no se conecta a ningún servicio externo en su ruta por defecto.

Dos matices importantes:

- Los casos **09** y **21** levantan un servidor HTTP **en `127.0.0.1`** durante la ejecución, para ejercitar protocolo real. No se expone en la red.
- Los adaptadores de [`optional/`](optional/README.md) **sí** contactan servicios externos (S3/MinIO, Kafka, MQTT, PostgreSQL, Delta, Ollama) cuando el estudiante los provisiona. Son opcionales, no se ejecutan en CI y deben usarse en redes aisladas con credenciales efímeras y datos ficticios. **No apuntes un adaptador a producción.**

## Reportar un problema
Si encuentras credenciales expuestas, datos personales o material con derechos de terceros, **no publiques detalles**. Usa *Security → Report a vulnerability* en GitHub o abre un issue pidiendo un canal privado.

## Versiones con soporte

| Versión | Soporte |
|---|---|
| 0.1.x | ✅ |
| anteriores | ❌ |

## Buenas prácticas del proyecto
- Sin secretos en el repositorio; los adaptadores leen configuración de variables de entorno, nunca de archivos versionados.
- `runs/`, `lake/`, `.venv/` y las salidas opcionales están ignoradas en Git.
- CI con permisos de solo lectura, acciones oficiales y escaneo de secretos (`gitleaks`).
- Los datos de entrada son sintéticos y el escenario de transporte es ficticio.
