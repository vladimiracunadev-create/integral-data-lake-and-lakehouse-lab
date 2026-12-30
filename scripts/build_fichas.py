"""Genera advanced_docs/cases/NN/ficha-tecnica.md desde scripts/contenido.py.

No editar las fichas a mano: se sobrescriben en cada ejecución.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from contenido import CASOS  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def ficha(c):
    L = []
    w = L.append
    w(f"# {c.nombre} — ficha técnica")
    w("")
    w(f"> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). "
      f"No editar a mano. Familia: **{c.familia}**.")
    w("")
    w(f"{c.resumen}")
    w("")
    w("| Material | Dónde está |")
    w("|---|---|")
    w(f"| Recorrido del caso | [README](README.md) |")
    w(f"| Instancia DEMO | [demo.md](demo.md) |")
    w(f"| Instancia REAL | [real.md](real.md) |")
    w(f"| Esquema | [diagrams/{c.num}.svg](../../diagrams/{c.num}.svg) |")
    w(f"| Presentación | [`materiales/ppt/{c.ident}.pptx`](../../../materiales/ppt/{c.ident}.pptx) |")
    w(f"| Guía para novatos | [`materiales/pdf/{c.ident}.pdf`](../../../materiales/pdf/{c.ident}.pdf) |")
    w(f"| Simulación interactiva | [`materiales/simulaciones/{c.ident}.html`](../../../materiales/simulaciones/{c.ident}.html) |")
    w(f"| Código | [`{c.codigo}`](../../../{c.codigo}) |")
    w("")

    w("## 1. Qué contiene este caso")
    w("")
    for x in c.contenido:
        w(f"- {x}")
    w("")

    w("## 2. Cómo se implementa")
    w("")
    w("| Paso | Qué hace |")
    w("|---|---|")
    for paso, detalle in c.implementacion:
        w(f"| **{paso}** | {detalle} |")
    w("")

    w("## 3. Tecnologías")
    w("")
    w("### Software empleado en el laboratorio")
    w("")
    w("| Tecnología | Para qué sirve aquí |")
    w("|---|---|")
    for t, p in c.software:
        w(f"| {t} | {p} |")
    w("")
    w("### Hardware y dimensionamiento")
    w("")
    w(c.hardware)
    w("")
    w("### Tecnologías de producción equivalentes")
    w("")
    w("| Tecnología | Cuándo se elige |")
    w("|---|---|")
    for t, p in c.produccion:
        w(f"| {t} | {p} |")
    w("")

    w("## 4. Puesta en marcha")
    w("")
    for titular, comando, nota in c.puesta_en_marcha:
        w(f"**{titular}**")
        w("")
        w("```bash")
        w(comando)
        w("```")
        w("")
        w(f"{nota}")
        w("")

    w("## 5. Problemas conocidos y cómo se abordan")
    w("")
    for problema, porque, mitiga in c.problemas:
        w(f"### {problema}")
        w("")
        w(f"**Por qué ocurre.** {porque}")
        w("")
        w(f"**Cómo se aborda.** {mitiga}")
        w("")

    w("## 6. Tecnologías nuevas que afectan a este caso")
    w("")
    w("| Tecnología | Qué aporta | Madurez |")
    w("|---|---|---|")
    for t, aporte, madurez in c.nuevas:
        w(f"| {t} | {aporte} | {madurez} |")
    w("")

    w("## 7. Migración a la nube")
    w("")
    w("| Proveedor | Servicios equivalentes |")
    w("|---|---|")
    w(f"| AWS | {c.nube['aws']} |")
    w(f"| Azure | {c.nube['azure']} |")
    w(f"| Google Cloud | {c.nube['gcp']} |")
    w("")
    w("### Pasos de migración")
    w("")
    for i, p in enumerate(c.nube["pasos"], 1):
        w(f"{i}. {p}")
    w("")
    w("### Qué vigilar")
    w("")
    for p in c.nube["cuidados"]:
        w(f"- {p}")
    w("")

    w("## 8. Qué está simulado")
    w("")
    w(f"{c.simulado}")
    w("")

    w("## 9. DEMO funcional")
    w("")
    w("```bash")
    w(c.demo["comando"])
    w("```")
    w("")
    w("Resultado esperado:")
    w("")
    for e in c.demo["esperado"]:
        w(f"- {e}")
    w("")
    w(f"Simulación paso a paso en el navegador: "
      f"[`materiales/simulaciones/{c.ident}.html`](../../../materiales/simulaciones/{c.ident}.html)")
    w("")
    w("---")
    w("")
    w(f"[← Ruta de casos](../../INDEX.md) · "
      f"[Índice de materiales](../../../materiales/README.md) · "
      f"[Estado honesto](../../../docs/ESTADO.md)")
    return "\n".join(L) + "\n"


def main():
    for c in CASOS:
        destino = RAIZ / "advanced_docs" / "cases" / c.num / "ficha-tecnica.md"
        destino.write_text(ficha(c), encoding="utf-8")
    print(f"{len(CASOS)} fichas técnicas generadas")


if __name__ == "__main__":
    main()
