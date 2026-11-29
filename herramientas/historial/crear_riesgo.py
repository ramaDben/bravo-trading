"""Genera la guía 06 Gestión de riesgo desde la guía 05, abre el nivel en la portada,
agrega la calculadora de lote (v2.js y v2.css) y sube los recursos a ?v=12."""
import re, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import datos_riesgo as d
from datos_inter import texto

V = "?v=12"
raiz = pathlib.Path(__file__).resolve().parents[2]
base = (raiz / "guias/intermercado.html").read_text(encoding="utf-8")


def cambiar(s, viejo, nuevo, regex=False):
    if regex:
        r, n = re.subn(viejo, lambda m: nuevo, s, count=1, flags=re.S)
    else:
        n = s.count(viejo); r = s.replace(viejo, nuevo, 1)
    assert n >= 1, viejo[:70]
    return r


def graf(clave, desde=0, hasta=None, alto=250, ancho=True, **attrs):
    v = d.E[clave][desde:None if hasta is None else hasta + 1]
    if alto < 5:
        alto = int((34 * len(v) + 20 + (70 if "orden" in attrs else 0)) * alto)
    clases = "velas" + (" velas--ancho" if ancho else "")
    a = [f'class="{clases}"', f'data-alto="{alto}"', 'data-ritmo="260"']
    for k, x in attrs.items():
        a.append(f'data-{k.replace("_", "-")}="{x}"')
    a.append(f'data-velas="{texto(v)}"')
    return f'<svg {" ".join(a)}></svg>'


def lado(tipo, svg, txt):
    tag = "✕ Así no" if tipo == "mal" else "✓ Así sí"
    return f'''<div class="lado lado--{tipo}">
              <span class="lado__tag">{tag}</span>
              {svg}
              <p>{txt}</p>
            </div>'''


ZONA = "100.2:100.9:Soporte:sop"
error = f'''<div class="caso-error vidrio">
          <h3>Elegir el lote primero y poner el stop «donde alcance»</h3>
          <div class="comparar">
            {lado("mal", graf("ruido", 4, 20, 0.55, False, zonas=ZONA, orden="compra:8:1:100.4:102.5"),
                  "Quieres operar un lote grande, así que el stop tiene que ir cerca para no pasarte del riesgo. Queda dentro del soporte, en pleno ruido: una mecha normal lo toca y <strong>pierdes</strong>, aunque el precio después sube.")}
            {lado("bien", graf("ruido", 4, 20, 0.55, False, zonas=ZONA, orden="compra:8:1:99.8:102.5"),
                  "Primero el stop, donde dice la estructura: bajo el soporte. Después la calculadora te da el lote, más chico, para que la pérdida máxima sea la misma. El ruido no te saca y llegas al <strong>objetivo</strong>.")}
          </div>
        </div>'''

calc = '''<div class="calc vidrio" data-calculadora data-capital="10000" data-valor="1">
        <h3>Ejemplo: cómo cambia el lote con el stop</h3>
        <p class="calc__sub">Oro (XAUUSD) con el contrato estándar de 100 onzas: un tick es 0,01 USD de movimiento y vale 1 USD por lote. Cuenta de 10.000 USD.</p>
        <div class="calc__campos">
          <label>Riesgo por operación: <b data-ver="pct">1 %</b><input name="pct" type="range" min="0.5" max="2" step="0.25" value="1"></label>
          <label>Stop: <b data-ver="stop">500 ticks (5 USD)</b><input name="ticks" type="range" min="100" max="1500" step="50" value="500"></label>
        </div>
        <div class="calc__resultado">
          <div><small>Arriesgas</small><b data-ver="riesgo">100 USD</b></div>
          <div><small>Lote</small><b data-ver="lote">0,20</b></div>
        </div>
        <p class="calc__cuenta" data-ver="cuenta">100 USD ÷ (500 ticks × 1 USD) = 0,20 lotes</p>
        <p class="calc__aviso"><strong>Es un ejemplo para entender la idea, no una herramienta para operar.</strong> Para operar, usa la calculadora de tu plataforma o de tu broker con los datos reales de tu cuenta: el valor del tick cambia según el activo, el broker y la moneda de la cuenta.</p>
      </div>'''

articulo = f'''
      <h2 id="por-que">Por qué el riesgo va primero</h2>
      <p>Puedes leer bien la zona, la tendencia, la vela y el intermercado, y aun así quemar la cuenta. Lo que te mantiene en el juego no es acertar: es <strong>cuánto pierdes cuando te equivocas</strong>. Y te vas a equivocar seguido, porque nadie acierta siempre.</p>
      <p>Las pérdidas grandes pesan más de lo que parece, porque recuperarlas cuesta mucho más:</p>
      <div class="tabla vidrio">
        <table>
          <thead><tr><th>Si pierdes</th><th>Para volver a cero necesitas ganar</th></tr></thead>
          <tbody>
            <tr><td>10 %</td><td>11 %</td></tr>
            <tr><td>20 %</td><td>25 %</td></tr>
            <tr><td>50 %</td><td>100 %</td></tr>
          </tbody>
        </table>
      </div>
      <div class="clave vidrio">
        <p><strong>Idea clave:</strong> antes de entrar ya sabes cuánto puedes perder, en dinero. Esa cifra no la decide el mercado; la decides tú.</p>
      </div>

      <h2 id="cuanto">Cuánto arriesgo por operación</h2>
      <p>Arriesgo entre un <strong>0,5 % y un 2 % del capital</strong> por operación, según la <strong>calidad</strong> de la operación. La calidad la dan las guías anteriores: cuántas cosas juegan a favor.</p>
      <ul>
        <li><strong>Hacia el 0,5 %:</strong> la idea es buena, pero falta algo. Por ejemplo, la zona y la vela están, pero el intermercado no acompaña del todo.</li>
        <li><strong>Hacia el 2 %:</strong> está todo alineado. Zona clara, tendencia a favor, vela de confirmación, indicadores de acuerdo y los activos moviéndose juntos.</li>
      </ul>
      <p>Nunca más del 2 %. Con un 2 % por operación, diez pérdidas seguidas (pasa) te dejan con más del 80 % de la cuenta. Con un 10 %, te dejan con un tercio.</p>

      <h2 id="stop">El stop lo pone la estructura</h2>
      <p>El stop va donde tu idea <strong>deja de valer</strong>, no a una distancia que te acomode. En una compra, bajo el último mínimo más alto o bajo la zona de soporte; en una venta, sobre el último máximo más bajo o sobre la resistencia. Es la estructura del nivel 02.</p>
      <figure class="figura vidrio">
        {graf("estr", 0, 22, 260, marcas="3:l:Mín:neutra; 14:l:Mín ↑:alza", orden="compra:15:1:101.5:104.6")}
        <figcaption>Compra en el retroceso, con el stop bajo el mínimo más alto. Si el precio rompe ese mínimo, la tendencia ya no es la que pensabas y la operación se cierra.</figcaption>
      </figure>

      <h2 id="lote">El lote sale de la calculadora</h2>
      <p>Con el riesgo en dinero y el stop definidos, el tamaño de la posición ya no es una opinión: es una cuenta.</p>
      <div class="formula vidrio"><b>Lote</b> = riesgo en dinero ÷ (ticks del stop × valor del tick por lote)</div>
      <p>Eso es lo que yo llamo <strong>diluir el apalancamiento según los ticks que arriesgo</strong>. Si el stop queda lejos, el lote baja; si queda cerca, sube. La pérdida máxima es siempre la misma.</p>
      <p>Uso una calculadora que programé en MQL5 y corre dentro de MetaTrader 5. Este simulador hace la misma cuenta con un ejemplo en el oro: mueve el stop y mira cómo cambia el lote mientras el riesgo queda igual.</p>
      {calc}

      <h2 id="beneficio">Riesgo/beneficio: por encima de 1,5</h2>
      <p>La <strong>relación riesgo/beneficio</strong> compara lo que puedes ganar con lo que arriesgas. Busco operaciones con una relación <strong>de 1,5 o más</strong>: si arriesgo 100, el objetivo está a 150 o más. Si el siguiente nivel está más cerca que eso, no tomo la operación.</p>
      <p>La relación decide qué tan seguido necesitas acertar para no perder plata:</p>
      <div class="tabla vidrio">
        <table>
          <thead><tr><th>Relación</th><th>Aciertos mínimos para no perder</th></tr></thead>
          <tbody>
            <tr><td>1 a 1</td><td>50 %</td></tr>
            <tr><td>1 a 1,5</td><td>40 %</td></tr>
            <tr><td>1 a 2</td><td>33 %</td></tr>
          </tbody>
        </table>
      </div>
      <figure class="figura vidrio">
        {graf("rr", 0, 20, 250, zonas="100.1:100.8:Soporte:sop", orden="compra:13:1:100:102.4")}
        <figcaption>El stop está bajo el soporte y el objetivo, a dos veces esa distancia. Con relaciones así, puedes equivocarte más de la mitad de las veces y aun así ganar.</figcaption>
      </figure>

      <h2 id="limites">Límites diarios: como en una cuenta de fondeo</h2>
      <p>Opero con los <strong>mismos límites de las cuentas de fondeo</strong>, también en mi capital: una pérdida máxima diaria y una pérdida máxima total. Si llego al límite del día, dejo de operar hasta el día siguiente.</p>
      <p>En la mayoría de las empresas de fondeo esos límites rondan el 5 % diario y el 10 % total, pero cambian según la empresa y el programa: revisa los de tu cuenta. El límite diario existe para cortar los días malos antes de que se vuelvan semanas malas.</p>

      <h2 id="errores">Errores comunes</h2>
      <p>Este es el error más típico y el que más cuentas destruye. A la izquierda el error y a la derecha cómo hacerlo bien.</p>
      <div class="casos">
        {error}
      </div>

      <h2 id="resumen">Resumen</h2>
      <ul>
        <li>El riesgo se define antes de entrar, en dinero.</li>
        <li>Entre 0,5 % y 2 % del capital por operación, según la calidad. Nunca más.</li>
        <li>El stop lo pone la estructura, no tu bolsillo.</li>
        <li>El lote sale de la calculadora: riesgo ÷ (ticks × valor del tick).</li>
        <li>Relación riesgo/beneficio de 1,5 o más.</li>
        <li>Límites diarios y totales, como en una cuenta de fondeo.</li>
      </ul>

      <h2 id="preguntas">Preguntas frecuentes</h2>
      <div class="preguntas">
        <details class="vidrio"><summary>¿Puedo mover el stop si el precio se acerca?</summary><p>Alejarlo, nunca: eso es aumentar el riesgo que ya decidiste. Acercarlo a favor, cuando la estructura nueva lo justifica, sí.</p></details>
        <details class="vidrio"><summary>¿Y si el lote que me da la calculadora es muy chico?</summary><p>Entonces el stop está muy lejos para tu capital. Opera el lote chico, busca una entrada mejor con un stop más corto, o deja pasar la operación. Lo que no se hace es subir el lote.</p></details>
        <details class="vidrio"><summary>¿Qué es un tick?</summary><p>El movimiento mínimo del precio. En el oro suele ser 0,01 USD; en las divisas, el último decimal de la cotización. Cada broker indica cuánto vale un tick por lote en cada activo.</p></details>
        <details class="vidrio"><summary>¿Siempre arriesgo el mismo porcentaje?</summary><p>No. Entre 0,5 % y 2 %, según cuántas cosas juegan a favor. Lo que no cambia es que el porcentaje se decide antes de entrar.</p></details>
      </div>
'''

s = base
s = cambiar(s, r"<title>.*?</title>", "<title>Gestión de riesgo: guía completa — Bravo Trading</title>", True)
s = cambiar(s, r'<meta name="description" content=".*?">',
            '<meta name="description" content="Aprende a gestionar el riesgo: cuánto arriesgar por operación, dónde poner el stop, cómo calcular el lote según los ticks del stop y qué relación riesgo/beneficio buscar. Con simulador de lote.">', True)
s = cambiar(s, "Intermercado</p>", "Gestión de riesgo</p>")
s = cambiar(s, r'<svg class="insignia insignia--grande".*?</svg>',
            '<svg class="insignia insignia--grande" viewBox="0 0 64 64" aria-hidden="true"><use href="#escudo" fill="url(#g-naranja)"/><g stroke="#fff" stroke-width="3" fill="none"><circle cx="32" cy="31" r="12"/><circle cx="32" cy="31" r="5"/><line x1="32" y1="14" x2="32" y2="20"/><line x1="32" y1="42" x2="32" y2="48"/></g></svg>', True)
s = cambiar(s, "// Nivel 05 · Avanzado", "// Nivel 06 · Avanzado")
s = cambiar(s, r"<h1>.*?</h1>", '<h1>Gestión de riesgo: <span class="degradado">lo que te mantiene en el juego</span></h1>', True)
s = cambiar(s, r'<p class="hero__bajada">.*?</p>',
            '<p class="hero__bajada">Cuánto arriesgar, dónde va el stop, cómo sale el lote y qué relación riesgo/beneficio buscar. El último nivel, y el que separa al que dura del que quema la cuenta.</p>', True)
s = cambiar(s, r'<div class="guia-meta">.*?</div>',
            '<div class="guia-meta"><span class="vidrio">11 min de lectura</span><span class="vidrio">Simulador de lote</span><span class="vidrio">Gratis</span></div>', True)
s = cambiar(s, r"<ol>\s*<li><a href=\"#que-es\">.*?</ol>", """<ol>
        <li><a href="#por-que">Por qué el riesgo va primero</a></li>
        <li><a href="#cuanto">Cuánto arriesgo</a></li>
        <li><a href="#stop">El stop</a></li>
        <li><a href="#lote">El lote</a></li>
        <li><a href="#beneficio">Riesgo/beneficio</a></li>
        <li><a href="#limites">Límites diarios</a></li>
        <li><a href="#errores">Errores comunes</a></li>
        <li><a href="#resumen">Resumen</a></li>
        <li><a href="#preguntas">Preguntas frecuentes</a></li>
      </ol>""", True)
a = s.index('<article class="articulo">') + len('<article class="articulo">')
b = s.index('      <div class="completado vidrio">')
s = s[:a] + articulo + s[b:]
s = cambiar(s, "<small>NIVEL 05 COMPLETADO</small>", "<small>RUTA COMPLETA · 6 DE 6</small>")
s = cambiar(s, "<b>Ya sabes leer de qué lado jugar antes de mirar el gráfico.</b>", "<b>Completaste la ruta: zonas, tendencia, velas, indicadores, intermercado y riesgo.</b>")
s = cambiar(s, "Siguiente: <strong>Nivel 06 · Gestión de riesgo</strong> (próximamente). Suscríbete y te aviso cuando salga.",
            'Vuelve al <a href="../index.html#niveles"><strong>mapa de niveles</strong></a> cuando quieras repasar. Suscríbete y te aviso cuando haya material nuevo.')
s = re.sub(r'\?v=\d+', V, s)
(raiz / "guias/gestion-de-riesgo.html").write_text(s, encoding="utf-8")

# guía 05: el siguiente nivel ya existe
p5 = raiz / "guias/intermercado.html"
s5 = p5.read_text(encoding="utf-8")
if "gestion-de-riesgo.html" not in s5:
    s5 = cambiar(s5, "Siguiente: <strong>Nivel 06 · Gestión de riesgo</strong> (próximamente). Suscríbete y te aviso cuando salga.",
                 'Siguiente: <a href="gestion-de-riesgo.html"><strong>Nivel 06 · Gestión de riesgo →</strong></a>')
p5.write_text(re.sub(r'\?v=\d+', V, s5), encoding="utf-8")
for nombre in ["guias/soportes-y-resistencias.html", "guias/tendencia-y-estructura.html", "guias/velas-japonesas.html", "guias/indicadores-tecnicos.html"]:
    p = raiz / nombre
    p.write_text(re.sub(r'\?v=\d+', V, p.read_text(encoding="utf-8")), encoding="utf-8")

# portada: nivel 06 disponible
pi = raiz / "index.html"
si = pi.read_text(encoding="utf-8")
if "guias/gestion-de-riesgo.html" not in si:
    viejo = re.search(r'<div class="nivel nivel--bloqueado vidrio revelar retraso-2" style="--tinte:rgba\(255,122,26,.2\)">\s*<div class="nivel__cab">\s*<div><span class="nivel__num">NIVEL 06.*?<div class="progreso">.*?</div></div>\s*</div>', si, re.S)
    assert viejo
    bloque = viejo.group(0)
    nuevo = (bloque.replace('<div class="nivel nivel--bloqueado vidrio revelar retraso-2"', '<a class="nivel vidrio revelar retraso-2" href="guias/gestion-de-riesgo.html"', 1)
             .replace("NIVEL 06 · EN PREPARACIÓN", "NIVEL 06 · DISPONIBLE")
             .replace("<span>🔒 En preparación</span><span>pronto</span>", "<span>Leer guía →</span><span>con simulador</span>")
             .replace('<i style="--p:5%"></i>', '<i style="--p:100%"></i>'))
    assert nuevo.endswith("</div>")
    nuevo = nuevo[: -len("</div>")] + "</a>"
    si = si.replace(bloque, nuevo, 1)
si = re.sub(r'\?v=\d+', V, si)
pi.write_text(si, encoding="utf-8")

# v2.js: calculadora de lote
pj = raiz / "assets/v2.js"
sj = pj.read_text(encoding="utf-8")
if "data-calculadora" not in sj:
    sj = cambiar(sj, "  /* ---------- Aparición al hacer scroll ---------- */", """  /* ---------- Calculadora de lote (guía 06) ---------- */
  document.querySelectorAll("[data-calculadora]").forEach(c => {
    const num = n => parseFloat(c.querySelector(`[name="${n}"]`).value) || 0;
    const ver = (n, x) => { c.querySelector(`[data-ver="${n}"]`).textContent = x; };
    const es = (x, dec) => x.toLocaleString("es-CL", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    const capital = +c.dataset.capital, valor = +c.dataset.valor;
    const calcular = () => {
      const pct = num("pct"), ticks = num("ticks"), riesgo = capital * pct / 100;
      const lote = Math.floor(riesgo / (ticks * valor) * 100) / 100;
      ver("pct", es(pct, 2).replace(/,?0+$/, "") + " %");
      ver("stop", es(ticks, 0) + " ticks (" + es(ticks * 0.01, 1).replace(/,0$/, "") + " USD)");
      ver("riesgo", es(riesgo, 0) + " USD");
      ver("lote", es(lote, 2));
      ver("cuenta", `${es(riesgo, 0)} USD ÷ (${es(ticks, 0)} ticks × ${es(valor, 0)} USD) = ${es(lote, 2)} lotes`);
    };
    c.addEventListener("input", calcular);
    calcular();
  });

  /* ---------- Aparición al hacer scroll ---------- */""")
    pj.write_text(sj, encoding="utf-8")

pc = raiz / "assets/v2.css"
sc = pc.read_text(encoding="utf-8")
if ".calc {" not in sc:
    sc += """
/* guía 06: tablas, fórmula y calculadora de lote */
.tabla { margin: 18px 0; padding: 6px 18px; border-radius: 16px; overflow-x: auto; }
.tabla table { width: 100%; border-collapse: collapse; font-size: .95rem; }
.tabla th, .tabla td { text-align: left; padding: 10px 8px; border-bottom: 1px solid var(--vidrio-borde); }
.tabla th { color: var(--suave); font: 600 .78rem var(--mono); text-transform: uppercase; letter-spacing: .04em; }
.tabla tr:last-child td { border-bottom: 0; }
.formula { margin: 18px 0; padding: 16px 20px; border-radius: 16px; font: 600 1rem var(--mono); text-align: center; }
.formula b { color: var(--naranja); }
.calc { margin: 22px 0; padding: 22px; border-radius: 18px; border: 1px solid rgba(255,122,26,.35); }
.calc h3 { margin: 0 0 14px; }
.calc__campos { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.calc label { display: flex; flex-direction: column; gap: 6px; font-size: .88rem; color: var(--suave); }
.calc label b { color: var(--texto); }
.calc input[type=number] { background: rgba(255,255,255,.05); border: 1px solid var(--vidrio-borde); border-radius: 10px; color: var(--texto); font: 600 1rem var(--mono); padding: 10px 12px; }
.calc input[type=number]:focus { outline: 2px solid var(--naranja); outline-offset: 1px; }
.calc input[type=range] { accent-color: var(--naranja); margin-top: 10px; }
.calc__resultado { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 18px; }
.calc__resultado div { padding: 14px 16px; border-radius: 14px; background: rgba(255,122,26,.08); }
.calc__resultado small { display: block; color: var(--suave); font: 600 .72rem var(--mono); text-transform: uppercase; }
.calc__resultado b { font: 800 1.6rem "Archivo", sans-serif; }
.calc__sub { color: var(--suave); font-size: .88rem; margin: -6px 0 14px; }
.calc__cuenta { font: 600 .9rem var(--mono); text-align: center; margin: 14px 0 0; }
.calc__aviso { color: var(--suave); font-size: .85rem; margin: 14px 0 0; padding: 12px 14px; border-radius: 12px; border: 1px dashed rgba(255,122,26,.45); }
.calc__aviso strong { color: var(--texto); }
@media (max-width: 760px) { .calc__campos, .calc__resultado { grid-template-columns: 1fr; } }
"""
    pc.write_text(sc, encoding="utf-8")

if "--prueba" in sys.argv:
    prueba = s.replace('class="revelar', 'class="visible revelar').replace('href="../', 'href="').replace('src="../', 'src="')
    (raiz / "_prueba.html").write_text(prueba, encoding="utf-8")
print("ok")
