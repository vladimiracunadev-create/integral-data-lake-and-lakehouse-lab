# Prompt maestro de mantenimiento y ampliación

Actúa como arquitecto de datos y docente senior. Revisa íntegramente el repositorio antes de cambiarlo. La versión inicial es 0.1.0; no alteres el orden ni elimines casos existentes sin justificar y actualizar todas las referencias, pruebas, diagramas y documentación. Conserva CLI, outputs, licencia y contratos compatibles salvo cambio expresamente aprobado.

Para toda modalidad o tecnología nueva:
1. Ubícala en su responsabilidad arquitectónica, no crear un bloque aislado si corresponde ampliar uno existente.
2. Define escenario, fuente, representación, protocolo, método de obtención, contrato, claves, volumen, frecuencia y grano.
3. Presenta esquema SVG de extremo a extremo desde origen hasta consumidor y controles.
4. Entrega DEMO reducida y REAL funcional independiente, con datos sintéticos realistas o fuente autorizada. Cuando se necesite infraestructura, entrega configuración/implementación real reproducible y prueba de aceptación; marca sin ambigüedades si no se ha ejecutado.
5. Implementa Raw/Bronze/Silver/Gold cuando aplique, calidad, cuarentena, metadatos, linaje, seguridad y recuperación. No fuerces capas innecesarias ni inventes garantías.
6. Documenta términos en glosario sencillo y formal, tecnologías alternativas, selección razonada y límites.
7. Prueba positivo, negativo, idempotencia/replay, reconcile y contratos, agrega a la ruta de ejecución completa.
8. Verifica README, enlaces, diagramas, CLI, casos anteriores y todos los resultados. No declares como real un servicio simulado. Ejecuta ambas instancias y reporta pruebas que no pudieron completarse.

Objetivo: consolidar comprensión, diseño y ejecución, no acumular nombres de herramientas sin aplicación práctica.
