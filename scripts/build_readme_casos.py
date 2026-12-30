"""Reescribe en README.md y en materiales/README.md la sección de los 23 casos.

Se delimita con marcas HTML para poder regenerarla sin tocar el resto.
"""
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from contenido import CASOS  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SITIO = "https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab"
INI, FIN = "<!-- CASOS:INICIO -->", "<!-- CASOS:FIN -->"


def seccion():
    familias = {}
    for c in CASOS:
        familias.setdefault(c.familia, []).append(c)

    L = [INI, "", "## 🗂️ Los 23 casos", "",
         "Cada caso tiene **su propia página**, con el esquema, la simulación corriendo en "
         "el navegador, la ficha completa y los enlaces al PDF, la presentación y el código.",
         "", f"> 🌐 **[Abrir el sitio del laboratorio]({SITIO}/)** — ahí se ve todo sin "
         "descargar nada.", ""]

    for fam, cs in familias.items():
        L += [f"### {fam}", "",
              "| Nº | Caso | Qué resuelve | Página | Materiales |",
              "|---|---|---|---|---|"]
        for c in cs:
            r = c.resumen
            r = (r[:112].rsplit(" ", 1)[0] + "…") if len(r) > 115 else r
            L.append(
                f"| **{c.num}** | **{c.titulo}** | {r} "
                f"| [🌐 Ver caso]({SITIO}/casos/{c.ident}.html) "
                f"| [🧪 sim]({SITIO}/casos/{c.ident}.html#simulacion) · "
                f"[📕 pdf]({SITIO}/casos/pdf/{c.ident}.pdf) · "
                f"[📊 ppt]({SITIO}/casos/ppt/{c.ident}.pptx) · "
                f"[📋 ficha](advanced_docs/cases/{c.num}/ficha-tecnica.md) |")
        L.append("")

    L += [
        "### Qué trae cada caso", "",
        "| Pieza | Qué es | Dónde se ve |",
        "|---|---|---|",
        "| 🖼️ **Esquema** | Diagrama de extremo a extremo, de origen a consumidor, con los "
        "controles de cada tramo | en la página del caso |",
        "| 🧪 **Simulación** | Interactiva: cada registro recorre Raw → Bronze → Silver → "
        "cuarentena → Gold, paso a paso y con su motivo | en la página del caso |",
        "| 📋 **Ficha técnica** | Contenido, implementación, software y hardware, puesta en "
        "marcha, problemas con causa y mitigación, tecnologías nuevas y migración a AWS, "
        "Azure y GCP | en la página del caso y en Markdown |",
        "| 📕 **Guía PDF** | 7 páginas que explican desde cero, para quien empieza | PDF |",
        "| 📊 **Presentación** | 13 diapositivas con la misma estructura, para clase | PPTX |",
        "| ▶️ **DEMO y REAL** | Dos instancias ejecutables, con sus conteos verificados "
        "| línea de comandos |",
        "", FIN]
    return "\n".join(L)


def main():
    p = RAIZ / "README.md"
    t = p.read_text(encoding="utf-8")
    nuevo = seccion()
    if INI in t:
        t = re.sub(re.escape(INI) + r".*?" + re.escape(FIN), nuevo, t, flags=re.S)
    else:
        # Va justo después de la introducción, antes de "Comenzar".
        t = t.replace("## 🚀 Comenzar", nuevo + "\n\n## 🚀 Comenzar", 1)
    p.write_text(t, encoding="utf-8")
    print("README: sección de los 23 casos regenerada")


if __name__ == "__main__":
    main()
