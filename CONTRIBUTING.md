# 🤝 Guía de contribución

Gracias por querer mejorar el laboratorio. Toda contribución debe respetar el [Código de conducta](CODE_OF_CONDUCT.md) y el estándar técnico de [AGENTS.md](AGENTS.md).

## Formas de ayudar
- 🐞 Corregir errores de código, documentación, enlaces o conteos desactualizados.
- 🧪 Añadir pruebas: caso positivo, negativo, idempotencia/replay y reconciliación.
- 🔌 Aportar adaptadores en [`optional/`](optional/README.md) con instrucciones reproducibles y aceptación verificable.
- 📐 Mejorar un esquema SVG o aclarar un caso de [`advanced_docs/cases/`](advanced_docs/INDEX.md).
- 🧭 Proponer un caso nuevo, siempre ubicado en su responsabilidad arquitectónica.

## Dónde se edita cada cosa

| Quieres cambiar… | Edita | Luego ejecuta |
|---|---|---|
| Un caso base 01–06 | `lake_lab/pipeline.py` | `uv run python -m lake_lab all` y `uv run python -m unittest discover -s tests` |
| Un caso avanzado 07–23 | `advanced_lab/lab.py` | `uv run python -m advanced_lab all --profile demo` y `--profile real` |
| Un contrato de esquema | `lake_lab/pipeline.py` (`SCHEMAS`) y `schemas/*.json` | Las dos pruebas; el JSON debe reflejar el contrato ejecutable |
| La documentación de un caso | `advanced_docs/cases/NN/` o `docs/NN-*.md` | Revisar enlaces y el conteo declarado contra la ejecución |
| Un esquema visual | `advanced_docs/diagrams/NN.svg` o `docs/diagrams/*.svg` | Comprobar que abre en `diagrams/index.html` |
| Un conector externo | `optional/real_connectors.py` y `optional/README.md` | Declarar explícitamente si **no** se ejecutó |
| Resultados de referencia | `examples/demo/` o `examples/real/` | Regenerarlos desde una ejecución real, no a mano |

> Los valores de `examples/` y los conteos citados en la documentación provienen de ejecuciones reales. Si cambias el pipeline, actualízalos en el mismo *commit*.

## Reglas que no se negocian
- **No declarar real un servicio simulado.** CDC por *triggers*, cola SQLite/JSONL, snapshot de lakehouse e IAM simulado se nombran como simulación, siempre.
- **No inventar garantías**: no hay exactamente-una-vez distribuido, ACID multi-escritor ni conectividad a producción.
- **Datos sintéticos únicamente.** Nada de datos personales, credenciales, volcados de producción ni estadísticas oficiales presentadas como propias.
- **Compatibilidad**: no se altera el orden de los casos, el CLI, la estructura de `runs/` ni los contratos sin justificarlo y actualizar documentación, diagramas y pruebas.
- **Idempotencia**: una ejecución repetida no debe duplicar registros en Bronze/Silver ni corromper el checkpoint.

## Flujo
1. Abre un *issue* con la plantilla correspondiente o comenta uno existente.
2. Haz un *fork* y crea una rama: `git checkout -b mejora/caso-13-versiones`.
3. Cambia lo mínimo necesario y verifica:
   ```bash
   uv sync
   uv run python -m advanced_lab all --profile demo
   uv run python -m advanced_lab all --profile real
   uv run python -m unittest discover -s tests
   uv run python -m unittest discover -s advanced_tests
   ```
4. Abre un *pull request* explicando qué cambia, por qué, y qué pruebas ejecutaste (o cuáles no pudiste completar y por qué).

## Estilo
- Español claro y formal en la documentación; identificadores, rutas y salidas en inglés tal como los produce el código.
- Un cambio temático por *commit*; mensajes convencionales (`feat:`, `fix:`, `docs:`, `test:`).
- Python 3.10+, biblioteca estándar más PyArrow, openpyxl y pypdf. Una dependencia nueva debe justificarse en el *pull request*.
- Declara el uso de IA (herramienta, propósito, verificación humana, decisión final).

## Licencia de las contribuciones
El código aportado se licencia bajo [MIT](LICENSE); el contenido educativo, bajo [CC BY-NC-SA 4.0](LICENSE-CONTENT.md).
