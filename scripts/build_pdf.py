"""Genera materiales/pdf/NN-<slug>.pdf: guía para novatos, desde scripts/contenido.py.

Requiere reportlab:  uv run --with reportlab python scripts/build_pdf.py

El tono es deliberadamente introductorio: explica antes de nombrar, evita la
jerga sin definir y no da por sabido nada del oficio.
"""
import pathlib
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from contenido import CASOS, PALETA  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "materiales" / "pdf"


def C(n):
    return colors.HexColor("#" + PALETA[n])


ANCHO_UTIL = A4[0] - 40 * mm

E = {
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=23, leading=28,
                         textColor=C("tinta"), spaceAfter=4),
    "sub": ParagraphStyle("sub", fontName="Helvetica", fontSize=11.5, leading=16,
                          textColor=C("suave"), spaceAfter=14),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=14.5, leading=19,
                         textColor=C("tinta"), spaceBefore=16, spaceAfter=7),
    "h3": ParagraphStyle("h3", fontName="Helvetica-Bold", fontSize=11.5, leading=15,
                         textColor=C("bronze"), spaceBefore=9, spaceAfter=3),
    "p": ParagraphStyle("p", fontName="Helvetica", fontSize=10.5, leading=15.5,
                        textColor=C("tinta"), alignment=TA_LEFT, spaceAfter=7),
    "li": ParagraphStyle("li", fontName="Helvetica", fontSize=10.5, leading=15.5,
                         textColor=C("tinta"), leftIndent=11, bulletIndent=2, spaceAfter=4),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=9.5, leading=13.5,
                           textColor=C("tinta"), backColor=C("banda_f"),
                           borderPadding=7, leftIndent=2, spaceBefore=3, spaceAfter=9),
    "nota": ParagraphStyle("nota", fontName="Helvetica", fontSize=10, leading=14.5,
                           textColor=C("tinta"), backColor=C("alerta_f"),
                           borderColor=C("alerta"), borderWidth=0.8, borderPadding=9,
                           spaceBefore=5, spaceAfter=10),
    "pie": ParagraphStyle("pie", fontName="Helvetica", fontSize=7.8, leading=10,
                          textColor=C("suave")),
}


def esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("**", ""))


def tabla(encabezados, filas, anchos):
    datos = [[Paragraph(f"<b>{esc(h)}</b>", E["p"]) for h in encabezados]]
    datos += [[Paragraph(esc(x), E["p"]) for x in fila] for fila in filas]
    t = Table(datos, colWidths=[ANCHO_UTIL * a for a in anchos], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), C("banda_f")),
        ("GRID", (0, 0), (-1, -1), 0.5, C("linea")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def construir(caso):
    h = []
    a = h.append

    a(Paragraph(f"Caso {caso.num} · {esc(caso.familia)}", E["sub"]))
    a(Paragraph(esc(caso.titulo), E["h1"]))
    a(Paragraph("Guía para empezar desde cero", E["sub"]))
    a(Paragraph(esc(caso.resumen), E["p"]))

    a(Paragraph("Antes de empezar: las cuatro capas", E["h2"]))
    a(Paragraph(
        "Todo este laboratorio mueve el dato por cuatro zonas, siempre en el mismo orden. "
        "Si entiendes esto, entiendes los 23 casos:", E["p"]))
    a(tabla(["Zona", "Qué guarda", "Para qué"], [
        ["Raw", "El archivo tal como llegó, sin tocar", "Poder demostrar qué se recibió"],
        ["Bronze", "Los registros ya interpretados, con su origen", "Saber de dónde salió cada fila"],
        ["Silver", "Sólo lo que cumple el contrato acordado", "Trabajar con datos en los que se confía"],
        ["Gold", "El resultado que alguien va a leer", "Responder una pregunta de negocio"],
    ], [0.14, 0.46, 0.40]))
    a(Paragraph(
        "Lo que no cumple el contrato no se tira: va a <b>cuarentena</b>, con el motivo "
        "escrito, y se puede revisar y reprocesar.", E["p"]))

    a(Paragraph("1. Qué vas a aprender aquí", E["h2"]))
    for x in caso.contenido:
        a(Paragraph(esc(x), E["li"], bulletText="•"))

    a(Paragraph("2. Pruébalo ahora", E["h2"]))
    a(Paragraph(
        "Necesitas Python 3.10 o superior y <font face='Courier'>uv</font>. "
        "Desde la carpeta del repositorio:", E["p"]))
    a(Paragraph("uv sync", E["code"]))
    a(Paragraph("Y después, este caso:", E["p"]))
    a(Paragraph(esc(caso.demo["comando"]), E["code"]))
    a(Paragraph("Deberías ver esto:", E["p"]))
    for x in caso.demo["esperado"]:
        a(Paragraph(esc(x), E["li"], bulletText="•"))
    a(Paragraph(
        f"<b>Antes de mirar el resultado, escribe en un papel qué números esperas.</b> "
        f"Donde te equivoques está la lección. Si prefieres verlo paso a paso en el "
        f"navegador, abre <font face='Courier'>materiales/simulaciones/{caso.ident}.html</font>.",
        E["p"]))

    a(PageBreak())

    a(Paragraph("3. Cómo está hecho por dentro", E["h2"]))
    a(tabla(["Paso", "Qué hace"],
            [[p, x] for p, x in caso.implementacion], [0.22, 0.78]))

    a(Paragraph("4. Con qué está hecho", E["h2"]))
    a(tabla(["Herramienta", "Para qué sirve aquí"],
            [[t, p] for t, p in caso.software], [0.32, 0.68]))
    a(Paragraph("<b>¿Qué equipo hace falta?</b>", E["p"]))
    a(Paragraph(esc(caso.hardware), E["p"]))

    a(Paragraph("5. Cómo se ejecuta, paso a paso", E["h2"]))
    for titular, comando, nota in caso.puesta_en_marcha:
        a(KeepTogether([
            Paragraph(esc(titular), E["h3"]),
            Paragraph(esc(comando), E["code"]),
            Paragraph(esc(nota), E["p"]),
        ]))

    a(PageBreak())

    a(Paragraph("6. Qué suele salir mal", E["h2"]))
    a(Paragraph(
        "Estos son los errores que de verdad ocurren en el trabajo. Entenderlos vale "
        "más que memorizar nombres de herramientas.", E["p"]))
    for problema, porque, mitiga in caso.problemas:
        a(KeepTogether([
            Paragraph(esc(problema), E["h3"]),
            Paragraph(f"<b>Por qué pasa.</b> {esc(porque)}", E["p"]),
            Paragraph(f"<b>Qué se hace.</b> {esc(mitiga)}", E["p"]),
        ]))

    a(Paragraph("7. En qué se usa de verdad", E["h2"]))
    a(Paragraph(
        "El laboratorio corre en tu equipo. Esto es lo que se usaría en una empresa "
        "para el mismo problema:", E["p"]))
    a(tabla(["Tecnología", "Cuándo se elige"],
            [[t, p] for t, p in caso.produccion], [0.38, 0.62]))

    a(Paragraph("8. Qué está cambiando", E["h2"]))
    a(tabla(["Tecnología", "Qué aporta", "Madurez"],
            [[t, x, m] for t, x, m in caso.nuevas], [0.26, 0.50, 0.24]))

    a(PageBreak())

    a(Paragraph("9. Si esto se llevara a la nube", E["h2"]))
    a(tabla(["Proveedor", "Servicios equivalentes"],
            [["AWS", caso.nube["aws"]], ["Azure", caso.nube["azure"]],
             ["Google Cloud", caso.nube["gcp"]]], [0.2, 0.8]))
    a(Paragraph("Pasos de la migración", E["h3"]))
    for i, p in enumerate(caso.nube["pasos"], 1):
        a(Paragraph(esc(p), E["li"], bulletText=f"{i}."))
    a(Paragraph("Qué vigilar", E["h3"]))
    for p in caso.nube["cuidados"]:
        a(Paragraph(esc(p), E["li"], bulletText="•"))

    a(Paragraph("10. Qué es de verdad y qué está simulado", E["h2"]))
    a(Paragraph(esc(caso.simulado), E["nota"]))
    a(Paragraph(
        "Esta distinción es parte del aprendizaje. Confundir una simulación local con "
        "la tecnología real es justo el error que este material intenta evitar.", E["p"]))

    a(Paragraph("Y ahora, ¿qué?", E["h2"]))
    for x in [
        "Vuelve a ejecutar el caso: el resultado debe ser idéntico. Eso es la idempotencia.",
        "Rompe algo a propósito —borra un archivo de control, cambia un dato— y explica qué pasó.",
        "Abre la simulación del navegador y sigue cada registro de principio a fin.",
        "Lee la ficha técnica del caso para el detalle completo.",
        "Pasa al caso siguiente sólo cuando puedas explicar éste sin mirar.",
    ]:
        a(Paragraph(esc(x), E["li"], bulletText="•"))

    return h


def construir_pdf(caso, destino):
    doc = BaseDocTemplate(str(destino), pagesize=A4,
                          leftMargin=20 * mm, rightMargin=20 * mm,
                          topMargin=18 * mm, bottomMargin=18 * mm,
                          title=f"Caso {caso.num} — {caso.titulo}",
                          author="Vladimir Acuña",
                          subject="Integral Data Lake and Lakehouse Lab")
    marco = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="n")

    def decorar(canvas, documento):
        canvas.saveState()
        canvas.setFillColor(C("origen"))
        canvas.rect(0, 0, 4 * mm, A4[1], stroke=0, fill=1)
        canvas.setFillColor(C("suave"))
        canvas.setFont("Helvetica", 7.8)
        canvas.drawString(20 * mm, 10 * mm,
                          f"Caso {caso.num} — {caso.titulo}  ·  Integral Data Lake and "
                          f"Lakehouse Lab  ·  datos sintéticos, escenario ficticio")
        canvas.drawRightString(A4[0] - 20 * mm, 10 * mm, str(documento.page))
        canvas.restoreState()

    doc.addPageTemplates([PageTemplate(id="p", frames=[marco], onPage=decorar)])
    doc.build(construir(caso))


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    for caso in CASOS:
        construir_pdf(caso, SALIDA / f"{caso.ident}.pdf")
    print(f"{len(CASOS)} guías PDF generadas en materiales/pdf/")


if __name__ == "__main__":
    main()
