# 02 — Obtención mediante API HTTP y paginación

![Diagrama de caso API](diagrams/02-api.svg)

**Escenario:** una aplicación expone mediciones de ocupación de buses. Las páginas se entregan en JSON; cada página contiene items y next.

- La API es la interfaz; HTTP es el protocolo; JSON es la representación.
- Un cliente hace GET de la primera página, persiste la respuesta exacta, obtiene los items y sigue next hasta que sea nulo.
- Bronze conserva el nombre de página y la ubicación del registro. Silver valida identificadores, tiempo y ocupación.
- El identificador observation_id evita contar dos veces una observación repetida.

```bash
uv run python -m lake_lab api --output lake_api
```

Prueba también el servidor HTTP local indicado en README. El fixture simula un snapshot paginado fijo y el código detecta ciclos de páginas. No implementa tokens reales, autenticación, backoff, rate limits, reintentos ni cursores incrementales persistentes; planificarlos antes de usar una API de producción.

**Resultado:** 2 páginas, 4 observaciones recibidas, 3 aceptadas, 1 repetida.

**Ejercicio:** agrega una tercera página con una observación válida, encadénala a la anterior y compara. Simula un next que vuelva a la primera página: el pipeline debe fallar en lugar de entrar en un bucle. Diseña cómo distinguir errores permanentes (400/401/403) de fallos transitorios (429/5xx).
