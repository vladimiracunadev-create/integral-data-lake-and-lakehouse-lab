"""Genera site/: el sitio público del laboratorio, con una página por caso.

Cada página de caso contiene TODO lo del caso a la vista, sin descargar nada:
esquema, simulación interactiva funcionando, ficha completa, y enlaces al PDF,
la presentación y el código.

    python3 scripts/build_sitio.py
"""
import html as H
import json
import pathlib
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from contenido import CASOS, PALETA  # noqa: E402

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SITIO = RAIZ / "site"
BASE = "https://vladimiracunadev-create.github.io/integral-data-lake-and-lakehouse-lab"
REPO = "https://github.com/vladimiracunadev-create/integral-data-lake-and-lakehouse-lab"


def e(t):
    return H.escape(str(t).replace("**", ""), quote=False)


FAMILIAS = {
    "Adquisición": "origen", "Incremental": "bronze", "Almacenamiento": "raw",
    "Gobierno": "alerta", "Explotación": "gold", "No tabular": "consumo",
    "Integración": "silver",
}


def css():
    v = "\n".join(f"  --{k.replace('_','-')}:#{x};" for k, x in PALETA.items())
    return f""":root{{
{v}
  --sombra:0 1px 3px rgba(21,43,64,.07),0 6px 18px rgba(21,43,64,.05);
}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--fondo);color:var(--tinta);
  font:16px/1.62 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}}
.hoja{{max-width:1120px;margin:0 auto;padding:0 24px}}
a{{color:var(--origen)}}

/* cabecera del sitio */
.nav{{position:sticky;top:0;z-index:50;background:rgba(248,250,252,.94);
  backdrop-filter:blur(10px);border-bottom:1.5px solid var(--linea)}}
.nav .hoja{{display:flex;align-items:center;gap:20px;height:58px;flex-wrap:wrap}}
.nav .marca{{font-weight:800;color:var(--tinta);text-decoration:none;font-size:15.5px;
  letter-spacing:-.2px}}
.nav a.v{{color:var(--suave);text-decoration:none;font-size:14px;font-weight:600}}
.nav a.v:hover{{color:var(--origen)}}
.nav .der{{margin-left:auto;display:flex;gap:16px;align-items:center}}

/* portada */
.hero{{padding:58px 0 34px;border-bottom:1.5px solid var(--linea)}}
.hero h1{{font-size:clamp(30px,5vw,46px);line-height:1.12;margin:0 0 14px;
  letter-spacing:-1.1px}}
.hero p.lede{{font-size:19px;color:var(--suave);max-width:70ch;margin:0 0 24px}}
.cifras{{display:flex;gap:30px;flex-wrap:wrap;margin-top:28px}}
.cifra b{{display:block;font-size:30px;line-height:1.1;color:var(--origen)}}
.cifra span{{font-size:12.5px;color:var(--suave);letter-spacing:.5px;font-weight:600}}
.botones{{display:flex;gap:12px;flex-wrap:wrap;margin-top:28px}}
.btn{{display:inline-block;padding:11px 20px;border-radius:10px;font-weight:700;
  font-size:14.5px;text-decoration:none;border:1.6px solid var(--origen);
  background:var(--origen);color:#fff}}
.btn.s{{background:#fff;color:var(--origen)}}

h2.sec{{font-size:26px;margin:46px 0 8px;letter-spacing:-.5px}}
p.sub{{color:var(--suave);margin:0 0 24px;max-width:72ch}}

/* rejilla de casos */
.rejilla{{display:grid;gap:15px;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));
  margin-bottom:12px}}
.tar{{display:block;background:#fff;border:1.5px solid var(--linea);border-radius:13px;
  padding:17px 19px;text-decoration:none;color:inherit;box-shadow:var(--sombra);
  transition:transform .16s,box-shadow .16s,border-color .16s}}
.tar:hover{{transform:translateY(-2px);border-color:var(--origen);
  box-shadow:0 4px 10px rgba(21,43,64,.09),0 14px 30px rgba(21,43,64,.08)}}
.tar .fila{{display:flex;align-items:center;gap:10px;margin-bottom:7px}}
.tar .n{{font-size:12.5px;font-weight:800;color:var(--suave);letter-spacing:.9px}}
.eti{{font-size:10.5px;font-weight:800;letter-spacing:.8px;padding:3px 9px;
  border-radius:999px;text-transform:uppercase}}
.tar h3{{margin:0 0 7px;font-size:17.5px;letter-spacing:-.3px}}
.tar p{{margin:0;font-size:13.8px;color:var(--suave);line-height:1.5}}
.tar .pie{{margin-top:12px;font-size:12px;color:var(--origen);font-weight:700}}

/* página de caso */
.caso-cab{{padding:34px 0 26px;border-bottom:1.5px solid var(--linea)}}
.caso-cab h1{{font-size:clamp(26px,4.2vw,38px);margin:10px 0 12px;letter-spacing:-.8px}}
.caso-cab p.lede{{font-size:17.5px;color:var(--suave);max-width:76ch;margin:0}}
.acciones{{display:flex;gap:10px;flex-wrap:wrap;margin-top:22px}}
.acc{{display:inline-flex;align-items:center;gap:7px;padding:9px 15px;border-radius:9px;
  background:#fff;border:1.5px solid var(--linea);text-decoration:none;
  font-size:13.5px;font-weight:700;color:var(--tinta)}}
.acc:hover{{border-color:var(--origen);color:var(--origen)}}

.indice{{position:sticky;top:58px;background:rgba(248,250,252,.94);
  backdrop-filter:blur(10px);border-bottom:1.5px solid var(--linea);z-index:40;
  overflow-x:auto}}
.indice .hoja{{display:flex;gap:19px;height:46px;align-items:center;white-space:nowrap}}
.indice a{{font-size:13px;font-weight:700;color:var(--suave);text-decoration:none}}
.indice a:hover{{color:var(--origen)}}

section.bloque{{padding:38px 0;border-bottom:1.5px solid var(--linea)}}
section.bloque > h2{{font-size:23px;margin:0 0 6px;letter-spacing:-.5px}}
section.bloque > p.intro{{color:var(--suave);margin:0 0 20px;max-width:74ch}}
section.bloque h3{{font-size:16.5px;margin:24px 0 8px}}
ul.lista{{margin:0 0 4px;padding-left:21px}}
ul.lista li{{margin-bottom:8px}}

table{{width:100%;border-collapse:collapse;background:#fff;border:1.5px solid var(--linea);
  border-radius:12px;overflow:hidden;box-shadow:var(--sombra);margin:6px 0 18px}}
th{{background:var(--banda-f);text-align:left;padding:11px 14px;font-size:12.5px;
  letter-spacing:.4px;border-bottom:1.5px solid var(--linea)}}
td{{padding:11px 14px;border-bottom:1px solid var(--linea);font-size:14.5px;
  vertical-align:top}}
tr:last-child td{{border-bottom:none}}

.esquema{{background:#fff;border:1.5px solid var(--linea);border-radius:12px;padding:14px;
  box-shadow:var(--sombra)}}
.esquema img{{width:100%;height:auto;display:block}}

.paso{{background:#fff;border:1.5px solid var(--linea);border-radius:12px;
  padding:15px 18px;margin-bottom:12px;box-shadow:var(--sombra)}}
.paso b{{display:block;margin-bottom:7px;font-size:15px}}
code,pre{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
pre{{background:var(--banda-f);border:1.5px solid var(--linea);border-radius:9px;
  padding:12px 15px;font-size:13.5px;overflow-x:auto;margin:8px 0}}
code{{background:var(--banda-f);padding:2px 6px;border-radius:5px;font-size:.9em}}
pre code{{background:none;padding:0}}

.prob{{background:var(--alerta-f);border:1.5px solid var(--alerta);border-radius:12px;
  padding:15px 18px;margin-bottom:12px}}
.prob b.t{{display:block;color:var(--alerta);font-size:15.5px;margin-bottom:8px}}
.prob p{{margin:0 0 7px;font-size:14.5px}}
.prob p:last-child{{margin:0}}

.aviso{{border-left:5px solid var(--alerta);background:var(--alerta-f);
  padding:15px 19px;border-radius:0 11px 11px 0;margin:4px 0}}
.nota{{border-left:5px solid var(--origen);background:var(--origen-f);
  padding:15px 19px;border-radius:0 11px 11px 0;margin:16px 0}}

.pasos-nube{{display:grid;gap:18px;grid-template-columns:1fr 1fr}}
@media(max-width:760px){{.pasos-nube{{grid-template-columns:1fr}}}}

.entre{{display:flex;justify-content:space-between;gap:14px;padding:30px 0 50px;
  flex-wrap:wrap}}
.entre a{{display:block;background:#fff;border:1.5px solid var(--linea);border-radius:12px;
  padding:14px 19px;text-decoration:none;color:inherit;max-width:46%;
  box-shadow:var(--sombra)}}
.entre a:hover{{border-color:var(--origen)}}
.entre span{{display:block;font-size:11.5px;color:var(--suave);font-weight:800;
  letter-spacing:.8px}}
.entre b{{font-size:15px}}

footer.pie{{border-top:1.5px solid var(--linea);padding:28px 0 40px;
  color:var(--suave);font-size:13.5px}}

/* ---- simulación ---- */
.sim{{background:#fff;border:1.5px solid var(--linea);border-radius:13px;padding:20px;
  box-shadow:var(--sombra)}}
.sim .barra{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:17px}}
.sim button{{font:700 14px inherit;padding:9px 17px;border-radius:9px;
  border:1.5px solid var(--origen);background:var(--origen);color:#fff;cursor:pointer}}
.sim button.sec{{background:#fff;color:var(--origen)}}
.sim button:disabled{{opacity:.4;cursor:not-allowed}}
.chips{{display:flex;gap:9px;flex-wrap:wrap;margin-bottom:15px}}
.chip{{flex:1;min-width:118px;border:1.5px solid var(--linea);border-radius:11px;
  padding:9px 12px;background:var(--fondo);transition:.25s}}
.chip.on{{box-shadow:0 0 0 3px rgba(55,92,153,.15)}}
.chip b{{display:block;font-size:10.5px;letter-spacing:.9px;color:var(--suave)}}
.chip .n{{font-size:25px;font-weight:800;line-height:1.15}}
.c-raw{{border-color:var(--raw)}} .c-raw .n{{color:var(--raw)}}
.c-bronze{{border-color:var(--bronze)}} .c-bronze .n{{color:var(--bronze)}}
.c-silver{{border-color:var(--silver)}} .c-silver .n{{color:var(--silver)}}
.c-gold{{border-color:var(--gold)}} .c-gold .n{{color:var(--gold)}}
.c-alerta{{border-color:var(--alerta)}} .c-alerta .n{{color:var(--alerta)}}
.narra{{border-left:5px solid var(--origen);background:var(--origen-f);
  padding:13px 16px;border-radius:0 10px 10px 0;margin-bottom:16px;min-height:62px;
  font-size:14.5px}}
.narra b{{display:block;margin-bottom:3px}}
.sim table{{box-shadow:none}}
.sim tbody tr{{opacity:.3;transition:.3s}}
.sim tbody tr.vis{{opacity:1}}
.sim tbody tr.ok{{background:var(--silver-f)}}
.sim tbody tr.rechazado{{background:var(--alerta-f)}}
.sim tbody tr.tardio{{background:var(--gold-f)}}
.sim td{{font-size:13.5px}}
.marca{{font-weight:800;font-size:12.5px;white-space:nowrap}}
.m-ok{{color:var(--consumo)}} .m-rechazado{{color:var(--alerta)}} .m-tardio{{color:var(--gold)}}
.motivo{{color:var(--suave);font-size:12.5px}}
.mec{{border:1.5px solid var(--bronze);background:var(--bronze-f);border-radius:11px;
  padding:14px 17px;margin-top:16px;font-size:14.5px}}
.mec b{{color:var(--bronze)}}
.oro{{margin-top:16px;border:1.5px solid var(--gold);background:var(--gold-f);
  border-radius:11px;padding:15px 18px;display:none}}
.oro.on{{display:block}}
.oro h4{{margin:0 0 10px;font-size:16px;color:var(--gold)}}
.oro table{{border-color:var(--gold);box-shadow:none}}
.oro th{{background:#fff9e6}}
"""


SIM_JS = """
(function(){
const D = __DATOS__;
const raiz = document.getElementById('sim');
const q = s => raiz.querySelector(s);
let paso = 0, auto = null;
const N = D.registros.length, PASOS = 3 + N + 1;

function pinta(){
  q('#cab').innerHTML = D.campos.map(c=>'<th>'+c+'</th>').join('')
    + '<th>Estado</th><th>Motivo</th>';
  q('#filas').innerHTML = D.registros.map((r,i)=>
    '<tr id="r'+i+'">'+r.d.map(v=>'<td>'+v+'</td>').join('')
    +'<td class="marca" id="m'+i+'"></td><td class="motivo" id="n'+i+'"></td></tr>').join('');
  q('#ocab').innerHTML = D.gold.cabecera.map(c=>'<th>'+c+'</th>').join('');
  q('#ofilas').innerHTML = D.gold.filas.map(f=>
    '<tr class="vis">'+f.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('');
}
const cont = (k,n)=>{ q('#k-'+k+' .n').textContent = n; };
function resalta(k){
  raiz.querySelectorAll('.chip').forEach(c=>c.classList.remove('on'));
  if(k) q('#k-'+k).classList.add('on');
}
const narra = (t,x)=>{ q('#narra').innerHTML = '<b>'+t+'</b>'+x; };

function aplica(){
  const ok = D.registros.filter(r=>r.e==='ok').length;
  if(paso===0){
    pinta(); ['raw','bronze','silver','cuarentena','gold'].forEach(k=>cont(k,0));
    q('#oro').classList.remove('on'); resalta(null);
    narra('Paso 0 · Origen','Estos son los '+N+' registros que llegan del sistema de '
      +'origen. Antes de avanzar, intenta predecir cuántos llegarán a Silver y cuántos '
      +'acabarán en cuarentena.');
    return;
  }
  if(paso===1){
    raiz.querySelectorAll('#filas tr').forEach(t=>t.classList.add('vis'));
    cont('raw',N); resalta('raw');
    narra('Paso 1 · Raw','Raw conserva la captura íntegra: los '+N+' registros tal como '
      +'llegaron, con su huella SHA-256. Todavía no se ha interpretado ni descartado nada. '
      +'Esta copia es la que permite demostrar qué se recibió.');
    return;
  }
  if(paso===2){
    cont('bronze',N); resalta('bronze');
    narra('Paso 2 · Bronze','Bronze interpreta cada registro y le añade su procedencia: de '
      +'qué origen, de qué archivo y de qué posición salió. Siguen siendo '+N+': aquí '
      +'todavía no se valida nada.');
    return;
  }
  if(paso<=2+N){
    const i = paso-3, r = D.registros[i];
    const cl = r.e==='tardío' ? 'tardio' : r.e;
    q('#r'+i).classList.add(cl);
    q('#m'+i).textContent = r.e==='ok' ? '✓ Silver'
      : r.e==='rechazado' ? '✕ Cuarentena' : '⏱ Apartado';
    q('#m'+i).className = 'marca m-'+cl;
    q('#n'+i).textContent = r.m || 'cumple el contrato';
    const h = D.registros.slice(0,i+1);
    cont('silver', h.filter(x=>x.e==='ok').length);
    cont('cuarentena', h.filter(x=>x.e==='rechazado').length);
    resalta(r.e==='ok'?'silver':r.e==='rechazado'?'cuarentena':'gold');
    narra('Paso '+(i+3)+' · Silver · registro '+(i+1)+' de '+N,
      r.e==='ok' ? 'Cumple el contrato: tipos correctos y clave válida. Pasa a Silver.'
      : r.e==='rechazado'
        ? 'No cumple: '+r.m+'. Va a cuarentena con el motivo escrito. No se pierde: se '
          +'puede revisar y reprocesar.'
        : 'Caso especial: '+r.m+'. Se aparta y se cuenta, en lugar de falsear el resultado.');
    return;
  }
  cont('gold', D.gold.filas.length); resalta('gold'); q('#oro').classList.add('on');
  narra('Paso final · Gold','De '+N+' registros de entrada, '+ok+' cumplieron el contrato y '
    +(N-ok)+' se apartaron. Gold agrega lo válido al grano declarado y publica el producto. '
    +'Ese es el recorrido completo de un dato.');
}
function detener(){ if(auto){clearInterval(auto);auto=null;q('#auto').textContent='Automático';} }
function sig(){ if(paso<PASOS-1){paso++;aplica();} if(paso>=PASOS-1){q('#psig').disabled=true;detener();} }
q('#psig').onclick = sig;
q('#auto').onclick = ()=>{ if(auto) return detener();
  q('#auto').textContent='Pausar'; auto=setInterval(sig,1500); };
q('#reset').onclick = ()=>{ detener(); paso=0; q('#psig').disabled=false; aplica(); };
aplica();
})();
"""


def sim_html(c):
    datos = {
        "campos": [e(x) for x in c.sim["campos"]],
        "registros": [{"d": [e(v) for v in r["d"]], "e": r["e"], "m": e(r.get("m", ""))}
                      for r in c.sim["registros"]],
        "gold": {"cabecera": [e(x) for x in c.sim["gold"][1]],
                 "filas": [[e(v) for v in f] for f in c.sim["gold"][2]]},
    }
    js = SIM_JS.replace("__DATOS__", json.dumps(datos, ensure_ascii=False))
    return f"""<div class="sim" id="sim">
  <div class="barra">
    <button id="psig">Paso siguiente</button>
    <button id="auto" class="sec">Automático</button>
    <button id="reset" class="sec">Reiniciar</button>
  </div>
  <div class="chips">
    <div class="chip c-raw" id="k-raw"><b>RAW</b><span class="n">0</span></div>
    <div class="chip c-bronze" id="k-bronze"><b>BRONZE</b><span class="n">0</span></div>
    <div class="chip c-silver" id="k-silver"><b>SILVER</b><span class="n">0</span></div>
    <div class="chip c-alerta" id="k-cuarentena"><b>CUARENTENA</b><span class="n">0</span></div>
    <div class="chip c-gold" id="k-gold"><b>GOLD</b><span class="n">0</span></div>
  </div>
  <div class="narra" id="narra"></div>
  <table><thead><tr id="cab"></tr></thead><tbody id="filas"></tbody></table>
  <div class="mec"><b>{e(c.sim['mecanismo'][0])}.</b> {e(c.sim['mecanismo'][1])}</div>
  <div class="oro" id="oro">
    <h4>{e(c.sim['gold'][0])}</h4>
    <table><thead><tr id="ocab"></tr></thead><tbody id="ofilas"></tbody></table>
  </div>
</div>
<script>{js}</script>"""


def cabecera(titulo, desc, prof=0):
    r = "../" if prof else ""
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<link rel="stylesheet" href="estilo.css">
</head><body>
<nav class="nav"><div class="hoja">
  <a class="marca" href="{r}index.html">🌊 Integral Data Lake &amp; Lakehouse Lab</a>
  <div class="der">
    <a class="v" href="{r}index.html#casos">Los 23 casos</a>
    <a class="v" href="{r}index.html#empezar">Empezar</a>
    <a class="v" href="{REPO}">GitHub</a>
  </div>
</div></nav>"""


PIE = f"""<footer class="pie"><div class="hoja">
<b>Integral Data Lake and Lakehouse Lab</b> — laboratorio ejecutable de ingeniería y
arquitectura de datos. Material educativo con datos sintéticos y escenario de transporte
ficticio.<br>
Código bajo <a href="{REPO}/blob/main/LICENSE">MIT</a> ·
contenido bajo <a href="{REPO}/blob/main/LICENSE-CONTENT.md">CC BY-NC-SA 4.0</a> ·
<a href="{REPO}">repositorio</a> ·
<a href="{REPO}/blob/main/docs/ESTADO.md">qué está simulado</a>
</div></footer></body></html>"""


def pagina_caso(c, antes, despues):
    col = FAMILIAS.get(c.familia, "origen")
    h = [cabecera(f"Caso {c.num} — {c.titulo}", c.resumen, prof=1)]
    w = h.append

    w(f"""<header class="caso-cab"><div class="hoja">
  <div class="fila" style="display:flex;gap:11px;align-items:center">
    <span class="n" style="font-size:12.5px;font-weight:800;color:var(--suave);
      letter-spacing:.9px">CASO {c.num}</span>
    <span class="eti" style="background:var(--{col}-f);color:var(--{col})">{e(c.familia)}</span>
  </div>
  <h1>{e(c.titulo)}</h1>
  <p class="lede">{e(c.resumen)}</p>
  <div class="acciones">
    <a class="acc" href="#simulacion">🧪 Simulación</a>
    <a class="acc" href="pdf/{c.ident}.pdf">📕 Guía PDF</a>
    <a class="acc" href="ppt/{c.ident}.pptx">📊 Presentación</a>
    <a class="acc" href="{REPO}/blob/main/{c.codigo}">💻 Código</a>
    <a class="acc" href="{REPO}/blob/main/advanced_docs/cases/{c.num}/demo.md">▶️ DEMO</a>
  </div>
</div></header>

<div class="indice"><div class="hoja">
  <a href="#esquema">Esquema</a><a href="#simulacion">Simulación</a>
  <a href="#contenido">Contenido</a><a href="#implementacion">Implementación</a>
  <a href="#tecnologias">Tecnologías</a><a href="#marcha">Puesta en marcha</a>
  <a href="#problemas">Problemas</a><a href="#nuevas">Tecnologías nuevas</a>
  <a href="#nube">Nube</a><a href="#demo">DEMO</a>
</div></div>

<div class="hoja">

<section class="bloque" id="esquema">
  <h2>Esquema de extremo a extremo</h2>
  <p class="intro">Del sistema de origen al consumidor, con los controles de cada tramo.</p>
  <div class="esquema"><img src="diagrams/{c.num}.svg" alt="Esquema del caso {c.num}"></div>
</section>

<section class="bloque" id="simulacion">
  <h2>Simulación interactiva</h2>
  <p class="intro">{e(c.sim['pregunta'])} Avanza paso a paso y observa qué le ocurre a cada
  registro, y por qué. Los conteos son los mismos que produce la ejecución real.</p>
  {sim_html(c)}
</section>

<section class="bloque" id="contenido">
  <h2>Qué contiene este caso</h2>
  <ul class="lista">{''.join(f'<li>{e(x)}</li>' for x in c.contenido)}</ul>
</section>

<section class="bloque" id="implementacion">
  <h2>Cómo se implementa</h2>
  <p class="intro">Paso a paso, tal como está escrito en
  <a href="{REPO}/blob/main/{c.codigo}"><code>{c.codigo}</code></a>.</p>
  <table><thead><tr><th style="width:23%">Paso</th><th>Qué hace</th></tr></thead><tbody>
  {''.join(f'<tr><td><b>{e(p)}</b></td><td>{e(d)}</td></tr>' for p, d in c.implementacion)}
  </tbody></table>
</section>

<section class="bloque" id="tecnologias">
  <h2>Tecnologías</h2>
  <h3>Software empleado en el laboratorio</h3>
  <table><thead><tr><th style="width:32%">Tecnología</th><th>Para qué sirve aquí</th></tr></thead>
  <tbody>{''.join(f'<tr><td><b>{e(t)}</b></td><td>{e(p)}</td></tr>' for t, p in c.software)}
  </tbody></table>
  <h3>Hardware y dimensionamiento</h3>
  <p>{e(c.hardware)}</p>
  <h3>Equivalentes en producción</h3>
  <table><thead><tr><th style="width:38%">Tecnología</th><th>Cuándo se elige</th></tr></thead>
  <tbody>{''.join(f'<tr><td><b>{e(t)}</b></td><td>{e(p)}</td></tr>' for t, p in c.produccion)}
  </tbody></table>
</section>

<section class="bloque" id="marcha">
  <h2>Puesta en marcha</h2>
  {''.join(f'<div class="paso"><b>{e(t)}</b><pre><code>{e(cm)}</code></pre><p style="margin:6px 0 0;font-size:14.5px">{e(nt)}</p></div>' for t, cm, nt in c.puesta_en_marcha)}
</section>

<section class="bloque" id="problemas">
  <h2>Problemas conocidos</h2>
  <p class="intro">Los errores que ocurren de verdad. Entenderlos vale más que memorizar
  nombres de herramientas.</p>
  {''.join(f'<div class="prob"><b class="t">{e(pr)}</b><p><b>Por qué ocurre.</b> {e(pq)}</p><p><b>Cómo se aborda.</b> {e(mi)}</p></div>' for pr, pq, mi in c.problemas)}
</section>

<section class="bloque" id="nuevas">
  <h2>Tecnologías nuevas que afectan a este caso</h2>
  <table><thead><tr><th style="width:26%">Tecnología</th><th>Qué aporta</th>
  <th style="width:22%">Madurez</th></tr></thead><tbody>
  {''.join(f'<tr><td><b>{e(t)}</b></td><td>{e(a)}</td><td>{e(m)}</td></tr>' for t, a, m in c.nuevas)}
  </tbody></table>
</section>

<section class="bloque" id="nube">
  <h2>Migración a la nube</h2>
  <table><thead><tr><th style="width:20%">Proveedor</th><th>Servicios equivalentes</th></tr></thead>
  <tbody>
    <tr><td><b>AWS</b></td><td>{e(c.nube['aws'])}</td></tr>
    <tr><td><b>Azure</b></td><td>{e(c.nube['azure'])}</td></tr>
    <tr><td><b>Google Cloud</b></td><td>{e(c.nube['gcp'])}</td></tr>
  </tbody></table>
  <div class="pasos-nube">
    <div><h3>Pasos de migración</h3><ol class="lista">
      {''.join(f'<li>{e(p)}</li>' for p in c.nube['pasos'])}</ol></div>
    <div><h3>Qué vigilar</h3><ul class="lista">
      {''.join(f'<li>{e(p)}</li>' for p in c.nube['cuidados'])}</ul></div>
  </div>
</section>

<section class="bloque" id="demo">
  <h2>DEMO funcional</h2>
  <p class="intro">Esto se ejecuta de verdad y escribe archivos en disco. La simulación de
  arriba ilustra el mecanismo; esto es el laboratorio.</p>
  <pre><code>{e(c.demo['comando'])}</code></pre>
  <h3>Resultado esperado</h3>
  <ul class="lista">{''.join(f'<li>{e(x)}</li>' for x in c.demo['esperado'])}</ul>
  <div class="aviso"><b>Qué está simulado.</b> {e(c.simulado)}</div>
  <div class="nota">Material completo de este caso:
    <a href="pdf/{c.ident}.pdf">guía PDF de 7 páginas</a> ·
    <a href="ppt/{c.ident}.pptx">presentación de 13 diapositivas</a> ·
    <a href="{REPO}/blob/main/advanced_docs/cases/{c.num}/ficha-tecnica.md">ficha técnica</a> ·
    <a href="{REPO}/blob/main/advanced_docs/cases/{c.num}/real.md">instancia REAL</a>
  </div>
</section>

<div class="entre">""")

    if antes:
        w(f'<a href="{antes.ident}.html"><span>← CASO ANTERIOR</span>'
          f'<b>{e(antes.num)} · {e(antes.titulo)}</b></a>')
    else:
        w('<span></span>')
    if despues:
        w(f'<a href="{despues.ident}.html" style="text-align:right">'
          f'<span>CASO SIGUIENTE →</span><b>{e(despues.num)} · {e(despues.titulo)}</b></a>')
    w("</div></div>")
    w(PIE)
    return "\n".join(h)


def pagina_indice():
    grupos = {}
    for c in CASOS:
        grupos.setdefault(c.familia, []).append(c)

    tarjetas = []
    for fam, cs in grupos.items():
        col = FAMILIAS.get(fam, "origen")
        tarjetas.append(f'<h2 class="sec">{e(fam)}</h2>'
                        f'<p class="sub">{len(cs)} caso{"s" if len(cs)>1 else ""} '
                        f'de esta responsabilidad.</p><div class="rejilla">')
        for c in cs:
            tarjetas.append(f"""<a class="tar" href="casos/{c.ident}.html">
  <div class="fila"><span class="n">CASO {c.num}</span>
  <span class="eti" style="background:var(--{col}-f);color:var(--{col})">{e(fam)}</span></div>
  <h3>{e(c.titulo)}</h3>
  <p>{e(c.resumen[:135])}{'…' if len(c.resumen) > 135 else ''}</p>
  <div class="pie">Simulación · PDF · PPT · ficha →</div>
</a>""")
        tarjetas.append("</div>")

    return cabecera(
        "Integral Data Lake and Lakehouse Lab",
        "23 casos ejecutables de ingeniería y arquitectura de datos, de origen a producto "
        "analítico, con simulación interactiva, guía PDF y presentación por caso."
    ) + f"""
<header class="hero"><div class="hoja">
  <h1>Un laboratorio ejecutable de<br>ingeniería y arquitectura de datos</h1>
  <p class="lede">23 casos que siguen el recorrido de un dato desde su sistema de origen
  hasta un producto analítico. Cada uno se ejecuta, se verifica y declara qué está
  simulado. No es un catálogo de herramientas.</p>
  <div class="botones">
    <a class="btn" href="#casos">Ver los 23 casos</a>
    <a class="btn s" href="casos/01-csv.html#simulacion">Probar una simulación</a>
    <a class="btn s" href="{REPO}">Repositorio</a>
  </div>
  <div class="cifras">
    <div class="cifra"><b>23</b><span>CASOS</span></div>
    <div class="cifra"><b>46</b><span>INSTANCIAS EJECUTABLES</span></div>
    <div class="cifra"><b>31</b><span>ESQUEMAS</span></div>
    <div class="cifra"><b>92</b><span>MATERIALES</span></div>
    <div class="cifra"><b>8</b><span>PRUEBAS</span></div>
  </div>
</div></header>

<div class="hoja">

<section class="bloque" id="empezar">
  <h2>Qué encuentras en cada caso</h2>
  <p class="intro">Las cinco piezas están en su página, a la vista: no hay que descargar
  nada para entender un caso.</p>
  <table><thead><tr><th style="width:24%">Pieza</th><th>Qué es</th></tr></thead><tbody>
    <tr><td><b>🖼️ Esquema</b></td><td>Diagrama de extremo a extremo, de origen a
      consumidor, con los controles de cada tramo.</td></tr>
    <tr><td><b>🧪 Simulación</b></td><td>Interactiva, en la propia página: cada registro
      recorre Raw → Bronze → Silver → cuarentena → Gold, paso a paso y con su motivo.</td></tr>
    <tr><td><b>📋 Ficha</b></td><td>Contenido, implementación, software y hardware, puesta
      en marcha, problemas con su causa y su mitigación, tecnologías nuevas y migración a
      AWS, Azure y Google Cloud.</td></tr>
    <tr><td><b>📕 Guía PDF</b></td><td>7 páginas que explican desde cero, para quien
      empieza.</td></tr>
    <tr><td><b>📊 Presentación</b></td><td>13 diapositivas con la misma estructura, listas
      para clase.</td></tr>
  </tbody></table>
  <div class="nota"><b>Para ejecutarlo.</b> Necesitas Python 3.10+ y
  <code>uv</code>.<pre><code>git clone {REPO}.git
cd integral-data-lake-and-lakehouse-lab
uv sync
uv run python -m advanced_lab all --profile demo</code></pre></div>
</section>

<section class="bloque" id="casos">
  <h2 style="font-size:27px">Los 23 casos</h2>
  <p class="intro">Agrupados por la responsabilidad arquitectónica a la que pertenecen.
  Cada tarjeta abre la página completa del caso.</p>
  {''.join(tarjetas)}
</section>

<section class="bloque">
  <h2>Honestidad técnica</h2>
  <p class="intro">La regla que gobierna todo el material.</p>
  <div class="aviso">Nunca se declara real un servicio simulado. La captura de cambios por
  disparadores, la cola en SQLite, el snapshot de lakehouse con puntero de versión y el
  control de acceso son <b>simulaciones locales</b>, y así se nombran en el código, en la
  salida y en la documentación. El laboratorio no ofrece exactamente-una-vez distribuido,
  ACID multi-escritor ni catálogo federado: donde un mecanismo real lo daría, se explica la
  diferencia. Cada caso declara qué queda simulado en él.</div>
  <p style="margin-top:16px">El detalle, mecanismo por mecanismo, está en
  <a href="{REPO}/blob/main/docs/ESTADO.md">docs/ESTADO.md</a>. El laboratorio se ejecuta en
  local; <b>no está desplegado sobre infraestructura real</b>, y eso consta en el
  <a href="{REPO}/blob/main/ROADMAP.md">roadmap</a>.</p>
</section>

</div>
{PIE}"""


def main():
    if SITIO.exists():
        shutil.rmtree(SITIO)
    (SITIO / "casos").mkdir(parents=True)
    (SITIO / "estilo.css").write_text(css(), encoding="utf-8")
    (SITIO / "index.html").write_text(pagina_indice(), encoding="utf-8")

    # Recursos que las páginas de caso referencian en rutas relativas.
    shutil.copytree(RAIZ / "advanced_docs" / "diagrams", SITIO / "casos" / "diagrams",
                    ignore=shutil.ignore_patterns("index.html"))
    shutil.copytree(RAIZ / "materiales" / "pdf", SITIO / "casos" / "pdf")
    shutil.copytree(RAIZ / "materiales" / "ppt", SITIO / "casos" / "ppt")
    (SITIO / "casos" / "estilo.css").write_text(css(), encoding="utf-8")
    (SITIO / ".nojekyll").write_text("", encoding="utf-8")

    for i, c in enumerate(CASOS):
        antes = CASOS[i - 1] if i else None
        despues = CASOS[i + 1] if i + 1 < len(CASOS) else None
        (SITIO / "casos" / f"{c.ident}.html").write_text(
            pagina_caso(c, antes, despues), encoding="utf-8")

    print(f"sitio generado: 1 portada + {len(CASOS)} páginas de caso")


if __name__ == "__main__":
    main()
