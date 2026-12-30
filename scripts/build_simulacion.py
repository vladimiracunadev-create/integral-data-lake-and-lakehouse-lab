"""Genera materiales/simulaciones/NN-<slug>.html y su índice.

Cada simulación es un archivo HTML autocontenido: sin dependencias, sin red,
se abre con doble clic. Muestra paso a paso qué le ocurre a cada registro al
recorrer Raw, Bronze, Silver, cuarentena y Gold.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from contenido import CASOS, PALETA  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "materiales" / "simulaciones"

PLANTILLA = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Caso __NUM__ — __TITULO__ · Simulación</title>
<style>
  :root{
    --fondo:#__FONDO__; --tinta:#__TINTA__; --suave:#__SUAVE__; --linea:#__LINEA__;
    --origen:#__ORIGEN__; --raw:#__RAW__; --bronze:#__BRONZE__; --silver:#__SILVER__;
    --gold:#__GOLD__; --consumo:#__CONSUMO__; --alerta:#__ALERTA__;
    --origen-f:#__ORIGEN_F__; --raw-f:#__RAW_F__; --bronze-f:#__BRONZE_F__;
    --silver-f:#__SILVER_F__; --gold-f:#__GOLD_F__; --consumo-f:#__CONSUMO_F__;
    --alerta-f:#__ALERTA_F__; --banda-f:#__BANDA_F__;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--fondo);color:var(--tinta);
       font:15px/1.5 Arial,Helvetica,sans-serif;padding:24px}
  .hoja{max-width:1180px;margin:0 auto}
  header{border-bottom:1.6px solid var(--linea);padding-bottom:14px;margin-bottom:20px}
  .eti{font-size:12.5px;font-weight:700;letter-spacing:1.1px;color:var(--origen)}
  h1{margin:6px 0 4px;font-size:27px}
  .preg{color:var(--suave);font-size:16px;margin:0}
  .barra{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0}
  button{font:600 14px Arial,Helvetica,sans-serif;padding:9px 17px;border-radius:9px;
         border:1.4px solid var(--origen);background:var(--origen);color:#fff;cursor:pointer}
  button.sec{background:transparent;color:var(--origen)}
  button:disabled{opacity:.4;cursor:not-allowed}
  .chips{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:16px}
  .chip{flex:1;min-width:132px;border:1.4px solid var(--linea);border-radius:11px;
        padding:10px 13px;background:#fff;transition:.25s}
  .chip.on{box-shadow:0 0 0 2.5px rgba(55,92,153,.16)}
  .chip b{display:block;font-size:11px;letter-spacing:.9px;color:var(--suave)}
  .chip .n{font-size:26px;font-weight:700;line-height:1.15}
  .c-raw{border-color:var(--raw)} .c-raw .n{color:var(--raw)}
  .c-bronze{border-color:var(--bronze)} .c-bronze .n{color:var(--bronze)}
  .c-silver{border-color:var(--silver)} .c-silver .n{color:var(--silver)}
  .c-gold{border-color:var(--gold)} .c-gold .n{color:var(--gold)}
  .c-alerta{border-color:var(--alerta)} .c-alerta .n{color:var(--alerta)}
  .narra{border-left:5px solid var(--origen);background:var(--origen-f);
         padding:13px 16px;border-radius:0 10px 10px 0;margin-bottom:18px;min-height:62px}
  .narra b{display:block;margin-bottom:3px}
  table{width:100%;border-collapse:collapse;background:#fff;
        border:1.4px solid var(--linea);border-radius:11px;overflow:hidden}
  th{background:var(--banda-f);text-align:left;padding:9px 11px;font-size:12.5px;
     letter-spacing:.4px;border-bottom:1.4px solid var(--linea)}
  td{padding:9px 11px;border-bottom:1px solid var(--linea);font-size:13.5px}
  tr:last-child td{border-bottom:none}
  tbody tr{opacity:.32;transition:.3s}
  tbody tr.vis{opacity:1}
  tbody tr.ok{background:var(--silver-f)}
  tbody tr.rechazado{background:var(--alerta-f)}
  tbody tr.tardio{background:var(--gold-f)}
  .marca{font-weight:700;font-size:12.5px;white-space:nowrap}
  .m-ok{color:var(--consumo)} .m-rechazado{color:var(--alerta)} .m-tardio{color:var(--gold)}
  .motivo{color:var(--suave);font-size:12.5px}
  .mec{border:1.4px solid var(--bronze);background:var(--bronze-f);
       border-radius:11px;padding:14px 17px;margin:18px 0}
  .mec b{color:var(--bronze)}
  .gold{margin-top:20px;border:1.4px solid var(--gold);background:var(--gold-f);
        border-radius:11px;padding:15px 18px;display:none}
  .gold.on{display:block}
  .gold h2{margin:0 0 10px;font-size:17px;color:var(--gold)}
  .gold table{border-color:var(--gold)}
  .gold th{background:#fff9e6}
  footer{margin-top:26px;padding-top:14px;border-top:1.4px solid var(--linea);
         color:var(--suave);font-size:12.5px}
  footer a{color:var(--origen)}
  .aviso{border-left:5px solid var(--alerta);background:var(--alerta-f);
         padding:12px 16px;border-radius:0 10px 10px 0;margin-top:18px;font-size:13.5px}
</style>
</head>
<body>
<div class="hoja">
<header>
  <div class="eti">CASO __NUM__ · __FAMILIA__ · SIMULACIÓN</div>
  <h1>__TITULO__</h1>
  <p class="preg">__PREGUNTA__</p>
</header>

<div class="barra">
  <button id="paso">Paso siguiente</button>
  <button id="auto" class="sec">Automático</button>
  <button id="reset" class="sec">Reiniciar</button>
</div>

<div class="chips">
  <div class="chip c-raw"   id="k-raw"><b>RAW</b><span class="n">0</span></div>
  <div class="chip c-bronze" id="k-bronze"><b>BRONZE</b><span class="n">0</span></div>
  <div class="chip c-silver" id="k-silver"><b>SILVER</b><span class="n">0</span></div>
  <div class="chip c-alerta" id="k-cuarentena"><b>CUARENTENA</b><span class="n">0</span></div>
  <div class="chip c-gold"  id="k-gold"><b>GOLD</b><span class="n">0</span></div>
</div>

<div class="narra" id="narra"><b>Paso 0 · Origen</b><span id="texto"></span></div>

<table>
  <thead><tr id="cabecera"></tr></thead>
  <tbody id="filas"></tbody>
</table>

<div class="mec"><b>__MEC_NOMBRE__.</b> __MEC_DETALLE__</div>

<div class="gold" id="gold">
  <h2>__GOLD_TITULO__</h2>
  <table>
    <thead><tr id="gold-cabecera"></tr></thead>
    <tbody id="gold-filas"></tbody>
  </table>
</div>

<div class="aviso"><b>Qué está simulado.</b> __SIMULADO__</div>

<footer>
  <b>Integral Data Lake and Lakehouse Lab</b> — material educativo con datos sintéticos
  y escenario de transporte ficticio.<br>
  DEMO real: <code>__COMANDO__</code> ·
  <a href="../../advanced_docs/cases/__NUM__/ficha-tecnica.md">ficha técnica</a> ·
  <a href="../pdf/__IDENT__.pdf">guía en PDF</a> ·
  <a href="index.html">todas las simulaciones</a>
</footer>
</div>

<script>
const DATOS = __DATOS__;

const $ = s => document.querySelector(s);
const filas = $("#filas");
let paso = 0, auto = null;

function pinta(){
  $("#cabecera").innerHTML =
    DATOS.campos.map(c => "<th>" + c + "</th>").join("") +
    "<th>Estado</th><th>Motivo</th>";
  filas.innerHTML = DATOS.registros.map((r,i) =>
    '<tr id="r'+i+'">' + r.d.map(v => "<td>" + v + "</td>").join("") +
    '<td class="marca" id="m'+i+'"></td><td class="motivo" id="n'+i+'"></td></tr>'
  ).join("");
  $("#gold-cabecera").innerHTML = DATOS.gold.cabecera.map(c => "<th>"+c+"</th>").join("");
  $("#gold-filas").innerHTML = DATOS.gold.filas.map(f =>
    "<tr class='vis'>" + f.map(v => "<td>"+v+"</td>").join("") + "</tr>").join("");
}

function contador(id, n){ $("#k-"+id+" .n").textContent = n; }

function resalta(id){
  document.querySelectorAll(".chip").forEach(c => c.classList.remove("on"));
  if (id) $("#k-"+id).classList.add("on");
}

function narra(titulo, texto){
  $("#narra").innerHTML = "<b>" + titulo + "</b>" + texto;
}

const N = DATOS.registros.length;
const PASOS = 3 + N + 1;   // origen, raw, bronze, un paso por registro, gold

function aplica(){
  const ok = DATOS.registros.filter(r => r.e === "ok").length;

  if (paso === 0){
    pinta();
    [["raw",0],["bronze",0],["silver",0],["cuarentena",0],["gold",0]].forEach(([k,v])=>contador(k,v));
    $("#gold").classList.remove("on");
    resalta(null);
    narra("Paso 0 · Origen",
      "Estos son los " + N + " registros que llegan del sistema de origen. " +
      "Antes de avanzar, intenta predecir cuántos llegarán a Silver y cuántos acabarán en cuarentena.");
    return;
  }
  if (paso === 1){
    document.querySelectorAll("#filas tr").forEach(t => t.classList.add("vis"));
    contador("raw", N);
    resalta("raw");
    narra("Paso 1 · Raw",
      "Raw conserva la captura íntegra: los " + N + " registros tal como llegaron, " +
      "con su huella SHA-256. Todavía no se ha interpretado ni descartado nada. " +
      "Esta copia es la que permite demostrar qué se recibió.");
    return;
  }
  if (paso === 2){
    contador("bronze", N);
    resalta("bronze");
    narra("Paso 2 · Bronze",
      "Bronze interpreta cada registro y le añade su procedencia: de qué origen, de qué " +
      "archivo y de qué posición salió. Siguen siendo " + N + ": aquí todavía no se valida nada.");
    return;
  }
  if (paso <= 2 + N){
    const i = paso - 3;
    const r = DATOS.registros[i];
    const clase = r.e === "tardío" ? "tardio" : r.e;
    const fila = $("#r"+i);
    fila.classList.add(clase);
    $("#m"+i).textContent = r.e === "ok" ? "✓ Silver"
                          : r.e === "rechazado" ? "✕ Cuarentena" : "⏱ Apartado";
    $("#m"+i).className = "marca m-" + clase;
    $("#n"+i).textContent = r.m || "cumple el contrato";

    const hasta = DATOS.registros.slice(0, i+1);
    contador("silver", hasta.filter(x => x.e === "ok").length);
    contador("cuarentena", hasta.filter(x => x.e === "rechazado").length);
    resalta(r.e === "ok" ? "silver" : r.e === "rechazado" ? "cuarentena" : "gold");
    narra("Paso " + (i+3) + " · Silver · registro " + (i+1) + " de " + N,
      r.e === "ok"
        ? "Cumple el contrato: tipos correctos y clave válida. Pasa a Silver."
        : r.e === "rechazado"
          ? "No cumple: " + r.m + ". Va a cuarentena con el motivo escrito. No se pierde: se puede revisar y reprocesar."
          : "Caso especial: " + r.m + ". Se aparta y se cuenta, en lugar de falsear el resultado.");
    return;
  }
  contador("gold", DATOS.gold.filas.length);
  resalta("gold");
  $("#gold").classList.add("on");
  narra("Paso final · Gold",
    "De " + N + " registros de entrada, " + ok + " cumplieron el contrato y " +
    (N-ok) + " se apartaron. Gold agrega lo válido al grano declarado y publica el producto. " +
    "Ese es el recorrido completo de un dato.");
}

function siguiente(){
  if (paso < PASOS - 1){ paso++; aplica(); }
  if (paso >= PASOS - 1){ $("#paso").disabled = true; detener(); }
}
function detener(){
  if (auto){ clearInterval(auto); auto = null; $("#auto").textContent = "Automático"; }
}
$("#paso").onclick = siguiente;
$("#auto").onclick = () => {
  if (auto) return detener();
  $("#auto").textContent = "Pausar";
  auto = setInterval(siguiente, 1500);
};
$("#reset").onclick = () => { detener(); paso = 0; $("#paso").disabled = false; aplica(); };

aplica();
</script>
</body>
</html>
"""


def escapa(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("**", ""))


def construir(c):
    datos = {
        "campos": [escapa(x) for x in c.sim["campos"]],
        "registros": [{"d": [escapa(v) for v in r["d"]], "e": r["e"],
                       "m": escapa(r.get("m", ""))} for r in c.sim["registros"]],
        "gold": {"cabecera": [escapa(x) for x in c.sim["gold"][1]],
                 "filas": [[escapa(v) for v in f] for f in c.sim["gold"][2]]},
    }
    reemplazos = {
        "__NUM__": c.num, "__IDENT__": c.ident,
        "__TITULO__": escapa(c.titulo), "__FAMILIA__": escapa(c.familia.upper()),
        "__PREGUNTA__": escapa(c.sim["pregunta"]),
        "__MEC_NOMBRE__": escapa(c.sim["mecanismo"][0]),
        "__MEC_DETALLE__": escapa(c.sim["mecanismo"][1]),
        "__GOLD_TITULO__": escapa(c.sim["gold"][0]),
        "__SIMULADO__": escapa(c.simulado),
        "__COMANDO__": escapa(c.demo["comando"]),
        "__DATOS__": json.dumps(datos, ensure_ascii=False),
    }
    for k, v in PALETA.items():
        reemplazos["__" + k.upper() + "__"] = v
    html = PLANTILLA
    for k, v in reemplazos.items():
        html = html.replace(k, v)
    return html


def indice():
    filas = "\n".join(
        f'    <tr><td><b>{c.num}</b></td>'
        f'<td><a href="{c.ident}.html">{escapa(c.titulo)}</a></td>'
        f'<td>{escapa(c.familia)}</td>'
        f'<td>{escapa(c.sim["pregunta"])}</td></tr>'
        for c in CASOS)
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulaciones · Integral Data Lake and Lakehouse Lab</title>
<style>
 body{{margin:0;background:#{PALETA['fondo']};color:#{PALETA['tinta']};
      font:15px/1.55 Arial,Helvetica,sans-serif;padding:28px}}
 .hoja{{max-width:1100px;margin:0 auto}}
 h1{{font-size:28px;margin:0 0 6px}}
 p.sub{{color:#{PALETA['suave']};margin:0 0 22px;font-size:16px}}
 table{{width:100%;border-collapse:collapse;background:#fff;
       border:1.4px solid #{PALETA['linea']};border-radius:11px;overflow:hidden}}
 th{{background:#{PALETA['banda_f']};text-align:left;padding:10px 12px;font-size:12.5px;
    letter-spacing:.4px;border-bottom:1.4px solid #{PALETA['linea']}}}
 td{{padding:10px 12px;border-bottom:1px solid #{PALETA['linea']};font-size:14px}}
 tr:last-child td{{border-bottom:none}}
 a{{color:#{PALETA['origen']};font-weight:600;text-decoration:none}}
 a:hover{{text-decoration:underline}}
 footer{{margin-top:24px;color:#{PALETA['suave']};font-size:12.5px}}
</style></head><body><div class="hoja">
<h1>Simulaciones interactivas</h1>
<p class="sub">Un archivo por caso. Se abren con doble clic: no necesitan servidor,
instalación ni conexión. Cada una recorre paso a paso qué le ocurre a cada registro
al pasar por Raw, Bronze, Silver, cuarentena y Gold.</p>
<table>
  <thead><tr><th>Nº</th><th>Caso</th><th>Familia</th><th>Qué responde</th></tr></thead>
  <tbody>
{filas}
  </tbody>
</table>
<footer><b>Integral Data Lake and Lakehouse Lab</b> — material educativo con datos
sintéticos y escenario de transporte ficticio. Las simulaciones ilustran el mecanismo;
el recorrido real se ejecuta con <code>uv run python -m advanced_lab all --profile demo</code>.</footer>
</div></body></html>
"""


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    for c in CASOS:
        (SALIDA / f"{c.ident}.html").write_text(construir(c), encoding="utf-8")
    (SALIDA / "index.html").write_text(indice(), encoding="utf-8")
    print(f"{len(CASOS)} simulaciones generadas en materiales/simulaciones/")


if __name__ == "__main__":
    main()
