# Auditoría de licencias y propiedad intelectual

**Repositorio:** `vladimiracunadev-create/integral-data-lake-and-lakehouse-lab`
**Fecha de corte:** 2026-12-30 · **Versión:** 0.1.0
**Alcance:** árbol Git completo: código, documentación, datos sintéticos, contratos de esquema, esquemas gráficos y configuración de CI.

## Resultado

| Tipo de material propio | Licencia |
|---|---|
| Código (`lake_lab/`, `advanced_lab/`, `tests/`, `advanced_tests/`, `optional/`, `sql/`) y configuración técnica (`.github/`, `pyproject.toml`) | MIT |
| Contenido educativo: `docs/`, `advanced_docs/`, `BASE-LAB.md`, `PROMPT-MAESTRO.md`, `AGENTS.md`, guías y evaluaciones | CC BY-NC-SA 4.0 |
| Datos sintéticos (`data/`, `advanced_data/`, `examples/`, `schemas/`) | CC BY-NC-SA 4.0 |
| Activos gráficos propios (`assets/`, `*/diagrams/`) | CC BY-NC-SA 4.0 |
| Productos, marcas y estándares de terceros | Licencia original; fuera de la concesión del proyecto |

## Verificaciones realizadas
- Búsqueda de credenciales y secretos en el árbol: ninguno; los adaptadores opcionales leen variables de entorno. Reforzado por `gitleaks` en CI.
- Inventario de binarios versionados: `data/routes.xlsx` y tres documentos en `advanced_data/docs/`, todos generados por el proyecto. No hay binarios de procedencia desconocida.
- Dependencias: tres de ejecución (PyArrow, openpyxl, pypdf), todas con licencia permisiva compatible, no redistribuidas ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).
- Datos: 100 % sintéticos, escenario ficticio, sin datos personales ni estadísticas oficiales ([DATA_LICENSES.md](DATA_LICENSES.md)).
- Contenido de terceros: no se reproducen textos, logotipos, capturas ni fragmentos de especificaciones; solo se citan por nombre.
- Contribuyentes: autor único (Vladimir Acuña), con asistencia de IA declarada en el historial de *commits* (`Co-Authored-By`).

## Riesgos y pendientes
- Los nombres comerciales se usan de forma descriptiva ([TRADEMARKS.md](TRADEMARKS.md)); revalidar en cada versión mayor.
- El mapa de tecnologías cita versiones y capacidades de productos que cambian: revisar su vigencia al publicar una versión nueva.
- Los adaptadores opcionales añaden dependencias de terceros en el entorno del estudiante, no en el repositorio; su licencia es responsabilidad de quien las instala.
- Esta auditoría es un inventario técnico del proyecto; **no es asesoría jurídica**.
