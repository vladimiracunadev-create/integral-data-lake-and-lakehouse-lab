# 04 — Obtención por eventos y streaming simulado

![Diagrama del caso streaming](diagrams/04-stream.svg)

**Escenario:** los validadores envían eventos de abordaje. El archivo JSON Lines contiene cada mensaje en su orden de llegada.

| Concepto | Interpretación |
|---|---|
| event_id | Identidad única de evento |
| event_time | Instante del hecho, no necesariamente llegada |
| Orden de llegada | Posición en el JSONL; en un broker se usa offset/partición |
| Watermark | Mayor tiempo válido observado − 5 minutos en este ejercicio |
| Evento tardío | Su tiempo es anterior al watermark vigente al llegar |

```bash
uv run python -m lake_lab stream --output lake_stream
```

Secuencia: E01 válido; E02 avanza el máximo a 10:09; E02 repetido; E03 llega con 10:02, antes del watermark 10:04, y pasa a late; E04 avanza máximo a 10:11; E05 tiene timestamp inválido. El watermark final es 10:06. Resultado: 3 aceptados, 2 rechazados, 1 tardío. El evento tardío no debe perderse: se conserva para decidir un posible reprocesamiento. El snapshot Gold excluye tardíos por esta política explícita.

**Ejercicio:** cambia la tolerancia de retraso en el código a 8 minutos y predice el efecto antes de ejecutar. Diseña cómo publicar una corrección retroactiva al consumidor sin duplicar hechos.

Límite: aquí se relee un JSONL finito y la memoria de deduplicación se reconstruye. Un stream real necesitaría offsets durables, estado por clave, particiones, idempotencia del destino y garantías de entrega. No se afirma exactamente una vez.
