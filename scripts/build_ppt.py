"""Genera materiales/ppt/NN-<slug>.pptx desde scripts/contenido.py.

Requiere python-pptx:  uv run --with python-pptx python scripts/build_ppt.py
"""
import pathlib
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Pt

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from contenido import CASOS, PALETA  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "materiales" / "ppt"

ANCHO, ALTO = Emu(12192000), Emu(6858000)   # 16:9
MARGEN = Emu(685800)
FUENTE = "Arial"


def c(nombre):
    return RGBColor.from_string(PALETA[nombre])


def fondo(diapo):
    diapo.background.fill.solid()
    diapo.background.fill.fore_color.rgb = c("fondo")


def texto(diapo, x, y, ancho, alto, contenido, tam=18, negrita=False,
          color="tinta", align=PP_ALIGN.LEFT, interlineado=1.15):
    caja = diapo.shapes.add_textbox(x, y, ancho, alto)
    marco = caja.text_frame
    marco.word_wrap = True
    marco.margin_left = marco.margin_right = 0
    marco.margin_top = marco.margin_bottom = 0
    lineas = contenido if isinstance(contenido, list) else [contenido]
    for i, linea in enumerate(lineas):
        p = marco.paragraphs[0] if i == 0 else marco.add_paragraph()
        p.alignment = align
        p.line_spacing = interlineado
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = linea
        r.font.size = Pt(tam)
        r.font.bold = negrita
        r.font.name = FUENTE
        r.font.color.rgb = c(color)
    return caja


def barra(diapo, color):
    """Franja de color a la izquierda, al estilo de los esquemas del repositorio."""
    from pptx.enum.shapes import MSO_SHAPE
    f = diapo.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(0), Emu(0), Emu(152400), ALTO)
    f.fill.solid()
    f.fill.fore_color.rgb = c(color)
    f.line.fill.background()
    f.shadow.inherit = False


def tarjeta(diapo, x, y, ancho, alto, relleno, borde):
    from pptx.enum.shapes import MSO_SHAPE
    f = diapo.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, ancho, alto)
    f.fill.solid()
    f.fill.fore_color.rgb = c(relleno)
    f.line.color.rgb = c(borde)
    f.line.width = Pt(1.2)
    f.shadow.inherit = False
    f.adjustments[0] = 0.06
    return f


def nueva(prs, color="origen"):
    d = prs.slides.add_slide(prs.slide_layouts[6])
    fondo(d)
    barra(d, color)
    return d


def titulo_seccion(diapo, numero, titulo, color="origen"):
    texto(diapo, MARGEN, Emu(480000), ANCHO - 2 * MARGEN, Emu(400000),
          numero, tam=14, negrita=True, color=color)
    texto(diapo, MARGEN, Emu(740000), ANCHO - 2 * MARGEN, Emu(700000),
          titulo, tam=34, negrita=True, color="tinta")


def vinetas(diapo, items, y=Emu(1600000), tam=17, color="tinta"):
    cuerpo = [f"•  {x}" for x in items]
    texto(diapo, MARGEN, y, ANCHO - 2 * MARGEN, ALTO - y - Emu(600000),
          cuerpo, tam=tam, color=color, interlineado=1.4)


def tabla(diapo, encabezados, filas, y=Emu(1600000), anchos=None):
    n_col, n_fil = len(encabezados), len(filas) + 1
    ancho_total = ANCHO - 2 * MARGEN
    alto = Emu(min(360000, int((ALTO - y - Emu(600000)) / n_fil)))
    forma = diapo.shapes.add_table(n_fil, n_col, MARGEN, y, ancho_total, alto * n_fil)
    t = forma.table
    if anchos:
        for i, frac in enumerate(anchos):
            t.columns[i].width = Emu(int(ancho_total * frac))
    for j, h in enumerate(encabezados):
        celda = t.cell(0, j)
        celda.text = h
        celda.fill.solid()
        celda.fill.fore_color.rgb = c("banda_f")
        p = celda.text_frame.paragraphs[0]
        p.runs[0].font.size = Pt(13)
        p.runs[0].font.bold = True
        p.runs[0].font.name = FUENTE
        p.runs[0].font.color.rgb = c("tinta")
    for i, fila in enumerate(filas, start=1):
        for j, valor in enumerate(fila):
            celda = t.cell(i, j)
            celda.text = str(valor)
            celda.fill.solid()
            celda.fill.fore_color.rgb = c("fondo")
            p = celda.text_frame.paragraphs[0]
            p.runs[0].font.size = Pt(12)
            p.runs[0].font.name = FUENTE
            p.runs[0].font.color.rgb = c("tinta")
    return t


def recorta(s, n):
    s = str(s)
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def construir(caso):
    prs = Presentation()
    prs.slide_width, prs.slide_height = ANCHO, ALTO

    # 1 · Portada
    d = nueva(prs, "origen")
    texto(d, MARGEN, Emu(1700000), ANCHO - 2 * MARGEN, Emu(500000),
          f"CASO {caso.num}  ·  {caso.familia.upper()}", tam=16, negrita=True, color="origen")
    texto(d, MARGEN, Emu(2100000), ANCHO - 2 * MARGEN, Emu(1200000),
          caso.titulo, tam=44, negrita=True, color="tinta")
    texto(d, MARGEN, Emu(3400000), Emu(8000000), Emu(1600000),
          caso.resumen, tam=18, color="suave", interlineado=1.35)
    texto(d, MARGEN, ALTO - Emu(900000), ANCHO - 2 * MARGEN, Emu(400000),
          "Integral Data Lake and Lakehouse Lab  ·  material educativo  ·  datos sintéticos",
          tam=12, color="suave")

    # 2 · Qué contiene
    d = nueva(prs, "origen")
    titulo_seccion(d, "01 · CONTENIDO", "Qué se aprende en este caso")
    vinetas(d, caso.contenido)

    # 3 · Cómo se implementa
    d = nueva(prs, "bronze")
    titulo_seccion(d, "02 · IMPLEMENTACIÓN", "Cómo está construido", "bronze")
    tabla(d, ["Paso", "Qué hace"],
          [[p, recorta(x, 150)] for p, x in caso.implementacion],
          anchos=[0.22, 0.78])

    # 4 · Tecnologías del laboratorio
    d = nueva(prs, "silver")
    titulo_seccion(d, "03 · TECNOLOGÍAS", "Software del laboratorio", "silver")
    tabla(d, ["Tecnología", "Para qué sirve aquí"],
          [[t, recorta(p, 130)] for t, p in caso.software],
          anchos=[0.32, 0.68])
    texto(d, MARGEN, ALTO - Emu(1250000), ANCHO - 2 * MARGEN, Emu(800000),
          ["Hardware y dimensionamiento", recorta(caso.hardware, 300)],
          tam=13, color="suave", interlineado=1.3)

    # 5 · Tecnologías de producción
    d = nueva(prs, "silver")
    titulo_seccion(d, "03 · TECNOLOGÍAS", "Equivalentes en producción", "silver")
    tabla(d, ["Tecnología", "Cuándo se elige"],
          [[t, recorta(p, 130)] for t, p in caso.produccion],
          anchos=[0.38, 0.62])

    # 6 · Puesta en marcha
    d = nueva(prs, "consumo")
    titulo_seccion(d, "04 · PUESTA EN MARCHA", "Cómo se ejecuta", "consumo")
    y = Emu(1600000)
    alto_item = Emu(820000)
    for titular, comando, nota in caso.puesta_en_marcha[:4]:
        tarjeta(d, MARGEN, y, ANCHO - 2 * MARGEN, alto_item - Emu(110000), "consumo_f", "consumo")
        texto(d, MARGEN + Emu(200000), y + Emu(90000), ANCHO - 2 * MARGEN - Emu(400000),
              Emu(260000), titular, tam=13, negrita=True, color="consumo")
        texto(d, MARGEN + Emu(200000), y + Emu(340000), ANCHO - 2 * MARGEN - Emu(400000),
              Emu(300000), recorta(comando, 110), tam=12, color="tinta")
        y += alto_item

    # 7-8 · Problemas
    for bloque in (caso.problemas[:3], caso.problemas[3:5]):
        if not bloque:
            continue
        d = nueva(prs, "alerta")
        titulo_seccion(d, "05 · PROBLEMAS", "Qué sale mal y cómo se aborda", "alerta")
        y = Emu(1600000)
        alto_item = Emu(1450000)
        for problema, porque, mitiga in bloque:
            tarjeta(d, MARGEN, y, ANCHO - 2 * MARGEN, alto_item - Emu(140000), "alerta_f", "alerta")
            texto(d, MARGEN + Emu(220000), y + Emu(110000), ANCHO - 2 * MARGEN - Emu(440000),
                  Emu(300000), problema, tam=15, negrita=True, color="alerta")
            texto(d, MARGEN + Emu(220000), y + Emu(450000), ANCHO - 2 * MARGEN - Emu(440000),
                  Emu(800000),
                  [f"Por qué: {recorta(porque, 155)}", f"Cómo se aborda: {recorta(mitiga, 155)}"],
                  tam=12, color="tinta", interlineado=1.25)
            y += alto_item

    # 9 · Tecnologías nuevas
    d = nueva(prs, "gold")
    titulo_seccion(d, "06 · TECNOLOGÍAS NUEVAS", "Qué está cambiando", "gold")
    tabla(d, ["Tecnología", "Qué aporta", "Madurez"],
          [[t, recorta(a, 95), m] for t, a, m in caso.nuevas],
          anchos=[0.27, 0.49, 0.24])

    # 10 · Nube: servicios
    d = nueva(prs, "origen")
    titulo_seccion(d, "07 · NUBE", "Servicios equivalentes", "origen")
    tabla(d, ["Proveedor", "Servicios"],
          [["AWS", recorta(caso.nube["aws"], 135)],
           ["Azure", recorta(caso.nube["azure"], 135)],
           ["Google Cloud", recorta(caso.nube["gcp"], 135)]],
          anchos=[0.2, 0.8])

    # 11 · Nube: pasos y cuidados
    d = nueva(prs, "origen")
    titulo_seccion(d, "07 · NUBE", "Cómo se migra y qué vigilar", "origen")
    texto(d, MARGEN, Emu(1600000), Emu(5300000), Emu(3400000),
          ["Pasos de migración"] + [f"{i}.  {recorta(p, 110)}" for i, p in enumerate(caso.nube["pasos"], 1)],
          tam=13, color="tinta", interlineado=1.35)
    texto(d, Emu(6400000), Emu(1600000), Emu(5100000), Emu(3400000),
          ["Qué vigilar"] + [f"•  {recorta(p, 105)}" for p in caso.nube["cuidados"]],
          tam=13, color="alerta", interlineado=1.35)

    # 12 · Qué está simulado
    d = nueva(prs, "alerta")
    titulo_seccion(d, "08 · HONESTIDAD TÉCNICA", "Qué está simulado", "alerta")
    tarjeta(d, MARGEN, Emu(1700000), ANCHO - 2 * MARGEN, Emu(1700000), "alerta_f", "alerta")
    texto(d, MARGEN + Emu(300000), Emu(1950000), ANCHO - 2 * MARGEN - Emu(600000),
          Emu(1300000), caso.simulado.replace("**", ""), tam=16, color="tinta", interlineado=1.35)
    texto(d, MARGEN, Emu(3700000), ANCHO - 2 * MARGEN, Emu(900000),
          "Regla del laboratorio: lo simulado se declara como simulado, en el código, "
          "en la salida y en la documentación.", tam=14, negrita=True, color="suave")

    # 13 · DEMO funcional
    d = nueva(prs, "gold")
    titulo_seccion(d, "09 · DEMO FUNCIONAL", "Ejecútalo y comprueba", "gold")
    tarjeta(d, MARGEN, Emu(1650000), ANCHO - 2 * MARGEN, Emu(700000), "banda_f", "silver")
    texto(d, MARGEN + Emu(250000), Emu(1850000), ANCHO - 2 * MARGEN - Emu(500000),
          Emu(400000), caso.demo["comando"], tam=15, negrita=True, color="tinta")
    texto(d, MARGEN, Emu(2600000), ANCHO - 2 * MARGEN, Emu(1800000),
          ["Resultado esperado"] + [f"•  {x}" for x in caso.demo["esperado"]],
          tam=15, color="tinta", interlineado=1.4)
    texto(d, MARGEN, ALTO - Emu(1100000), ANCHO - 2 * MARGEN, Emu(600000),
          [f"Simulación paso a paso:  materiales/simulaciones/{caso.ident}.html",
           f"Guía para novatos:  materiales/pdf/{caso.ident}.pdf"],
          tam=12, color="suave")

    return prs


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    for caso in CASOS:
        construir(caso).save(SALIDA / f"{caso.ident}.pptx")
    print(f"{len(CASOS)} presentaciones generadas en materiales/ppt/")


if __name__ == "__main__":
    main()
