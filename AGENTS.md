# Estándar permanente de desarrollo del laboratorio

Estas reglas se aplican a toda creación, revisión o ampliación de casos, código, datos, esquemas y documentación. Valen para personas y para asistentes de IA que colaboren en el repositorio. El [prompt maestro](PROMPT-MAESTRO.md) es la versión operativa de este estándar para una sesión de ampliación.

## Principio central
El repositorio es un **laboratorio ejecutable de ingeniería y arquitectura de datos**, no un catálogo de herramientas ni una colección de resúmenes. Cada caso debe permitir comprender el recorrido de un dato desde su sistema de origen hasta un producto analítico, ejecutarlo, verificar sus conteos y explicar qué ocurre si falla.

## Honestidad técnica: la regla que gobierna todas las demás
- **Nunca se declara real un servicio simulado.** CDC por *triggers*, cola SQLite/JSONL, snapshot de lakehouse con puntero de versión e IAM simulado se nombran como simulación en el código, en la salida y en la documentación.
- **No se inventan garantías.** El laboratorio no ofrece exactamente-una-vez distribuido, ACID multi-escritor, catálogo federado ni conectividad a producción. Donde un mecanismo real lo daría, se explica la diferencia.
- Se distingue siempre entre **DEMO** (pocos registros, pasos visibles), **REAL local** (volumen mayor, persistencia y protocolo auténticos en la máquina) y **REAL externa** (guía y adaptador para infraestructura que el estudiante provisiona, **no ejecutada aquí**).
- Toda ampliación reporta las pruebas que **no** pudo completar y por qué.

## Estructura de un caso
Cada caso nuevo o revisado define y documenta:

1. **Ubicación arquitectónica**: a qué responsabilidad pertenece. No se crea un bloque aislado si corresponde ampliar uno existente.
2. **Escenario y origen**: fuente, representación, formato, protocolo, método de obtención, contrato, claves, volumen, frecuencia y **grano**.
3. **Esquema SVG** de extremo a extremo, de origen a consumidor, con los controles.
4. **Instancia DEMO y REAL local** ejecutables de forma independiente, con datos sintéticos realistas.
5. **Capas** Raw/Bronze/Silver/Gold cuando apliquen, con calidad, cuarentena, metadatos, linaje, seguridad y recuperación. No se fuerzan capas innecesarias.
6. **Terminología** en el [glosario](advanced_docs/GLOSARIO.md), tecnologías alternativas en el [mapa](advanced_docs/TECNOLOGIAS.md) y selección razonada con sus límites.
7. **Pruebas**: positiva, negativa, idempotencia/replay, reconciliación y contrato; incorporadas a la ruta de ejecución completa.
8. **Verificación cruzada**: README, enlaces, diagramas, CLI, casos anteriores y resultados declarados.

## Datos
- Solo datos sintéticos generados por el proyecto. Prohibidos los datos personales, las credenciales, los volcados de producción y las estadísticas oficiales presentadas como propias.
- El escenario de transporte es ficticio y debe seguir siéndolo: nombres, tarifas y rutas inventados.
- Los defectos deliberados (duplicados, montos inválidos, eventos tardíos, versiones de esquema) son parte del material didáctico: se documentan, no se corrigen en silencio.

## Código
- Python 3.10+, biblioteca estándar más PyArrow, openpyxl y pypdf. Una dependencia nueva se justifica en el *pull request*.
- Se conservan compatibles el CLI, la estructura de `runs/`, el orden de los casos, la licencia y los contratos, salvo cambio expresamente aprobado y propagado a documentación, diagramas y pruebas.
- Idempotencia comprobable: repetir una ejecución no duplica registros ni corrompe el checkpoint.
- El contrato ejecutable vive en Python; `schemas/*.json` es su reflejo legible y debe actualizarse con él.
- Los conteos citados en la documentación y los archivos de `examples/` provienen de ejecuciones reales, no se escriben a mano.

## Capas y semántica
- **Raw** conserva capturas y procedencia; **Bronze**, registros interpretados con metadatos; **Silver**, datos validados contra contrato; **Gold**, productos con regla y granularidad declaradas.
- En otras arquitecturas Raw y Bronze coinciden: la nomenclatura no sustituye las responsabilidades, y así debe explicarse.
- Los casos transforman unidades distintas (un evento, una entidad, una página, un agregado): **siempre se coteja el grano**.
- Algunos casos de análisis capturan evidencia upstream o de consulta, no otra copia del dataset: su linaje se declara.

## Documentación
- Español claro y formal; identificadores, rutas y salidas en inglés tal como los produce el código.
- Sin frases publicitarias, absolutos ni promesas de empleo, certificación o precisión predictiva.
- Cada caso enlaza su esquema, su DEMO, su REAL y el código que lo implementa.

## Publicación
- Antes de publicar: `uv run python -m advanced_lab all --profile demo`, `--profile real`, y las dos baterías de pruebas, sin fallos.
- Un cambio temático por *commit*; mensajes convencionales (`feat:`, `fix:`, `docs:`, `test:`).
- No mezclar cambios ajenos ni archivos locales (`runs/`, `lake/`, `.venv/` están ignorados).
