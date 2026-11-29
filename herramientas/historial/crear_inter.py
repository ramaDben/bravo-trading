"""Genera la guía 05 Intermercado desde la guía 04, abre el nivel en la portada,
rehace el mapa intermercado con los activos de Bravo y sube los recursos a ?v=11."""
import re, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import datos_inter as d

V = "?v=11"
raiz = pathlib.Path(__file__).resolve().parents[2]
base = (raiz / "guias/indicadores-tecnicos.html").read_text(encoding="utf-8")


def cambiar(s, viejo, nuevo, regex=False):
    if regex:
        r, n = re.subn(viejo, lambda m: nuevo, s, count=1, flags=re.S)
    else:
        n = s.count(viejo); r = s.replace(viejo, nuevo, 1)
    assert n >= 1, viejo[:70]
    return r


def graf(clave, desde=0, hasta=None, alto=230, ancho=True, **attrs):
    v = d.E[clave][desde:None if hasta is None else hasta + 1]
    if alto < 5:   # alto relativo al ancho del gráfico (para los que van lado a lado)
        alto = int((34 * len(v) + 20 + (70 if "orden" in attrs else 0)) * alto)
    clases = "velas" + (" velas--ancho" if ancho else "")
    a = [f'class="{clases}"', f'data-alto="{alto}"', 'data-ritmo="260"']
    for k, x in attrs.items():
        a.append(f'data-{k.replace("_", "-")}="{x}"')
    a.append(f'data-velas="{d.texto(v)}"')
    return f'<svg {" ".join(a)}></svg>'


def par(nombre, svg, texto=""):
    p = f"\n              <p>{texto}</p>" if texto else ""
    return f'''<div class="lado lado--par">
              <span class="lado__tag">{nombre}</span>
              {svg}{p}
            </div>'''


def lado(tipo, piezas, texto):
    tag = "✕ Así no" if tipo == "mal" else "✓ Así sí"
    return f'''<div class="lado lado--{tipo}">
              <span class="lado__tag">{tag}</span>
              {piezas}
              <p>{texto}</p>
            </div>'''


def caso(titulo, mal, bien):
    return f'''<div class="caso-error vidrio">
          <h3>{titulo}</h3>
          <div class="comparar">
            {lado("mal", *mal)}
            {lado("bien", *bien)}
          </div>
        </div>'''


def mini(nombre, svg):
    return f'<span class="mini__nombre">{nombre}</span>{svg}'


ZONA_NIV = "941.2:942.1:Soporte:sop"
errores = "\n        ".join([
    caso("Entrar sin nivel porque «la macro dice que sube»",
         (mini("USDCLP · 5 min", graf("clp_niv", 5, 21, 0.55, False, zonas=ZONA_NIV, orden="compra:3:1:943.9")),
          "El dato salió alto y el cobre cae: compras USDCLP en ese mismo momento, en la punta de la subida y lejos de cualquier zona. El precio retrocede antes de seguir y <strong>toca tu stop</strong>. La lectura era buena; la entrada, no."),
         (mini("USDCLP · 5 min", graf("clp_niv", 5, 21, 0.55, False, zonas=ZONA_NIV, orden="compra:11:1:940.7:945.9")),
          "Misma lectura, pero esperas que el precio vuelva al soporte. Compras ahí, con el stop bajo la zona. La subida sigue y llegas al <strong>objetivo</strong>.")),
    caso("Mirar solo USDCLP y olvidarse del cobre",
         (mini("Cobre", graf("cobre_sube", 2, 16, 0.3, False)) + mini("USDCLP · 5 min", graf("clp_falla", 2, 16, 0.55, False, orden="compra:4:1:940.4")),
          "El dato de inflación salió alto y compras USDCLP. Pero el cobre venía subiendo y fortalecía al peso chileno: el impulso del dato dura poco y <strong>toca tu stop</strong>."),
         (mini("Cobre", graf("cobre_cae", 18, 34, 0.3, False)) + mini("USDCLP · 5 min", graf("clp_ej", 6, 22, 0.55, False, zonas="941.4:942.1:Soporte:sop", orden="compra:9:1:940.9:946.5")),
          "El dato salió alto <strong>y</strong> el cobre cae: los dos empujan a USDCLP hacia arriba. Compras en el soporte y llegas al <strong>objetivo</strong>.")),
])

articulo = f'''
      <h2 id="que-es">Qué es el análisis intermercado</h2>
      <p>Ningún activo se mueve solo. El oro, el dólar, el cobre y las monedas se empujan entre ellos, y detrás de casi todos esos empujones está la misma pregunta: <strong>¿qué va a hacer la Reserva Federal con las tasas?</strong></p>
      <p>El <strong>análisis intermercado</strong> es leer esos empujones antes de mirar un gráfico. No te dice dónde entrar; te dice <strong>de qué lado jugar</strong>. El dónde lo siguen dando los niveles 01 a 04: zonas, tendencia, velas e indicadores.</p>
      <div class="clave vidrio">
        <p><strong>Idea clave:</strong> el intermercado te da la dirección y los niveles te dan la entrada. Con una sola de las dos, operas a medias.</p>
      </div>
      <p>Yo opero <strong>oro (XAUUSD)</strong> y <strong>USDCLP</strong> (el dólar contra el peso chileno). Para decidir, sigo los datos macro y me apoyo en el cobre, la plata y USDMXN (el dólar contra el peso mexicano). Esta guía te muestra cómo los leo.</p>

      <h2 id="datos">Los datos marcan la ruta de las tasas</h2>
      <p>La Reserva Federal decide las tasas mirando la economía, y la economía se mide con datos. Por eso sigo los datos de mayor impacto <strong>uno a uno</strong>, a medida que salen. Cada uno es una pieza: la idea es ir armando la ruta hacia la próxima decisión de tasas.</p>
      <ul>
        <li><strong>Inflación:</strong> el IPC (CPI en inglés) y el PCE. Si la inflación sube, la Fed tiene motivos para mantener las tasas altas o subirlas.</li>
        <li><strong>Empleo:</strong> las nóminas no agrícolas (NFP) y la tasa de desempleo. Un mercado laboral fuerte le da espacio a la Fed para no bajar las tasas; si el desempleo sube, se acercan los recortes.</li>
        <li><strong>Los demás datos de alto impacto del calendario:</strong> por ejemplo, el PIB o las ventas minoristas. Todos responden lo mismo: ¿la economía se acelera o se frena?</li>
      </ul>
      <p>Lo que cuenta no es el dato solo, sino cómo sale <strong>frente a lo esperado</strong>. Un dato de inflación alto que el mercado ya esperaba mueve poco; uno que sorprende mueve mucho.</p>
      <h3>Lo que espera el mercado: la CME</h3>
      <p>Para ver hacia dónde apunta el mercado miro las probabilidades de la <strong>CME</strong> (la herramienta FedWatch): muestran, en porcentaje, qué tan probable es que la Fed suba, mantenga o baje las tasas en cada reunión. Cuando un dato sale, esas probabilidades se mueven, y ese movimiento te dice cómo lo leyó el mercado.</p>
      <p>Para USDCLP miro también las decisiones del <strong>Banco Central de Chile</strong>: lo que importa es la diferencia entre las tasas de Chile y las de Estados Unidos. Si Chile baja sus tasas mientras la Fed las mantiene, el peso chileno pierde atractivo.</p>

      <h2 id="ruta">Dos rutas: dólar u oro</h2>
      <p>Con los datos armados, la ruta de las tasas define qué se vuelve más atractivo:</p>
      <div class="rutas">
        <div class="ruta vidrio">
          <h3>Tasas altas o al alza</h3>
          <p class="ruta__por">Inflación que sube, empleo fuerte.</p>
          <ul>
            <li><strong>Dólar ↑</strong> rinde más tenerlo.</li>
            <li><strong>Oro ↓</strong> no paga intereses y pierde atractivo.</li>
            <li><strong>USDCLP ↑</strong> el peso chileno se debilita.</li>
          </ul>
        </div>
        <div class="ruta vidrio">
          <h3>Tasas a la baja</h3>
          <p class="ruta__por">Inflación que cede, desempleo que sube.</p>
          <ul>
            <li><strong>Dólar ↓</strong> rinde menos tenerlo.</li>
            <li><strong>Oro ↑</strong> gana atractivo frente al dólar.</li>
            <li><strong>USDCLP ↓</strong> el peso chileno se fortalece.</li>
          </ul>
        </div>
      </div>
      <p>Son relaciones típicas, no leyes. Por eso no basta con el dato: hay que ver si los demás activos lo confirman.</p>

      <h2 id="activos">Los activos que miro</h2>
      <ul>
        <li><strong>Oro (XAUUSD):</strong> uno de los dos activos que opero. Se mueve al revés de las tasas y del dólar.</li>
        <li><strong>Plata (XAGUSD):</strong> la hermana del oro. Si el oro sube y la plata lo acompaña, el movimiento es sano; si la plata se queda atrás, desconfío.</li>
        <li><strong>Cobre:</strong> Chile es el mayor productor de cobre del mundo, y el cobre es su principal exportación. Cuando el cobre sube, entran más dólares a Chile y el peso se fortalece: <strong>cobre ↑, USDCLP ↓</strong>. Cuando cae, pasa lo contrario.</li>
        <li><strong>USDCLP:</strong> el otro activo que opero. Junta las dos lecturas: el dólar global (las tasas de la Fed) y el cobre.</li>
        <li><strong>USDMXN:</strong> el peso mexicano es la moneda latinoamericana más operada. Si USDMXN y USDCLP suben juntos, el movimiento es del dólar contra toda la región, no algo solo de Chile.</li>
      </ul>

      <h2 id="juntos">¿Se mueven juntos o se separan?</h2>
      <p>Aquí está el centro de mi método: <strong>reconocer si los mercados aceleran juntos o se detienen juntos</strong>. Cuando varios activos dicen lo mismo, la dirección tiene convicción. Cuando uno se separa del resto, la lectura pierde fuerza.</p>
      <figure class="figura vidrio">
        <div class="comparar">
            {par("Cobre", graf("cobre_cae", 10, 34, 0.55, False))}
            {par("USDCLP", graf("clp_sube", 10, 34, 0.55, False))}
        </div>
        <figcaption>El cobre cae y USDCLP sube: se mueven al revés, como se espera. Cada rebote del cobre coincide con un retroceso de USDCLP. Las dos lecturas dicen lo mismo.</figcaption>
      </figure>
      <p>Lo contrario es una <strong>separación</strong>. Por ejemplo, el oro marca un máximo más alto, pero la plata no lo acompaña y se queda con un máximo más bajo. Es la misma idea que la divergencia del RSI del nivel 04, pero entre dos activos: la subida no tiene apoyo.</p>
      <figure class="figura vidrio">
        <div class="comparar">
            {par("Oro", graf("oro_div", 3, 26, 0.55, False, marcas="5:h:Máx:neutra; 16:h:Máx ↑:alza"))}
            {par("Plata", graf("plata_div", 3, 26, 0.55, False, marcas="5:h:Máx:neutra; 14:h:Máx ↓:baja"))}
        </div>
        <figcaption>El oro hace un máximo más alto y la plata no. La plata avisó primero: poco después el oro también cae.</figcaption>
      </figure>
      <div class="clave vidrio">
        <p><strong>Regla práctica:</strong> si los activos se separan, la lectura pierde fuerza. Antes de operar, espero a que vuelvan a decir lo mismo.</p>
      </div>

      <h2 id="ejemplo">Un ejemplo real: USDCLP</h2>
      <p>Este es un tipo de operación que me ha dado buenas entradas últimamente. Las cifras y los gráficos son ilustrativos; la lectura es la que hago.</p>
      <ol>
        <li><strong>El dato:</strong> la inflación de Estados Unidos sale al alza, sobre lo esperado.</li>
        <li><strong>La ruta de las tasas:</strong> en la CME sube la probabilidad de que la Fed suba las tasas. El dólar se vuelve más atractivo.</li>
        <li><strong>La confirmación:</strong> el cobre viene cayendo. El peso chileno pierde por los dos lados: dólar fuerte y cobre débil.</li>
        <li><strong>La dirección:</strong> busco compras en USDCLP, solo compras, durante el día (intradía).</li>
        <li><strong>La entrada:</strong> la marcan los niveles. Espero que el precio retroceda a un soporte y compro ahí, con el stop bajo la zona.</li>
      </ol>
      <figure class="figura vidrio">
        {mini("Cobre · contexto", graf("cobre_cae", 10, 34, 150))}
        {mini("USDCLP · 5 min · entrada", graf("clp_ej", 0, 24, 280, zonas="941.4:942.1:Soporte:sop", orden="compra:15:1:940.9:946.5"))}
        <figcaption>Con el cobre cayendo y el dato a favor del dólar, el sesgo es comprador. La entrada llega cuando USDCLP retrocede al soporte y reacciona.</figcaption>
      </figure>

      <h2 id="errores">Errores comunes</h2>
      <p>El error principal es creer que la lectura intermercado es una señal de entrada. No lo es: te dice de qué lado jugar, no dónde. En cada ejemplo, a la izquierda el error y a la derecha cómo hacerlo bien.</p>
      <div class="casos">
        {errores}
      </div>

      <h2 id="resumen">Resumen</h2>
      <ul>
        <li>Los datos de mayor impacto (inflación, empleo y los demás) marcan la ruta hacia la decisión de tasas.</li>
        <li>Las probabilidades de la CME muestran qué espera el mercado de la Fed; para USDCLP, mira también al Banco Central de Chile.</li>
        <li>Tasas al alza: dólar ↑, oro ↓, USDCLP ↑. Tasas a la baja: lo contrario.</li>
        <li>El cobre mueve al peso chileno: cobre ↓, USDCLP ↑. La plata confirma al oro y USDMXN confirma a USDCLP.</li>
        <li>Si los activos se mueven juntos, hay convicción. Si se separan, espera.</li>
        <li>El intermercado da la dirección; la entrada la dan los niveles.</li>
      </ul>

      <h2 id="preguntas">Preguntas frecuentes</h2>
      <div class="preguntas">
        <details class="vidrio"><summary>¿Opero justo cuando sale el dato?</summary><p>El dato me da la dirección del día. La entrada la busco después, en un nivel. Al momento de salir el dato, el precio se mueve rápido, el spread se abre y las velas tienen mucho ruido.</p></details>
        <details class="vidrio"><summary>¿Dónde veo los datos y las probabilidades de tasas?</summary><p>Los datos, en cualquier calendario económico: fíjate en los de impacto alto y en el valor esperado. Las probabilidades de tasas, en la herramienta FedWatch de la CME.</p></details>
        <details class="vidrio"><summary>¿Y si los datos se contradicen?</summary><p>Pasa seguido: inflación alta y empleo débil, por ejemplo. Ahí la ruta de las tasas no está clara, y lo mejor es mirar cómo reaccionan los activos. Si no se mueven juntos, no hay una lectura limpia.</p></details>
        <details class="vidrio"><summary>¿Sirve para otros activos?</summary><p>Sí, la lógica es la misma: busca qué mueve a ese activo (tasas, materias primas, otra moneda parecida) y si se mueven juntos. Yo lo aplico al oro y a USDCLP porque son los que opero.</p></details>
      </div>
'''

s = base
s = cambiar(s, r"<title>.*?</title>", "<title>Análisis intermercado: guía completa — Bravo Trading</title>", True)
s = cambiar(s, r'<meta name="description" content=".*?">',
            '<meta name="description" content="Aprende a leer el mercado como un sistema: cómo los datos de inflación y empleo marcan la ruta de las tasas, y cómo se relacionan el oro, el dólar, el cobre, la plata, USDCLP y USDMXN.">', True)
s = cambiar(s, "Indicadores técnicos</p>", "Intermercado</p>")
s = cambiar(s, r'<svg class="insignia insignia--grande".*?</svg>',
            '<svg class="insignia insignia--grande" viewBox="0 0 64 64" aria-hidden="true"><use href="#escudo" fill="url(#g-violeta)"/><g stroke="#fff" stroke-width="2.5" fill="#fff"><line x1="32" y1="20" x2="20" y2="38"/><line x1="32" y1="20" x2="44" y2="38"/><line x1="20" y1="38" x2="44" y2="38"/><circle cx="32" cy="20" r="4.5"/><circle cx="20" cy="38" r="4.5"/><circle cx="44" cy="38" r="4.5"/></g></svg>', True)
s = cambiar(s, "// Nivel 04 · Intermedio", "// Nivel 05 · Avanzado")
s = cambiar(s, r"<h1>.*?</h1>", '<h1>Intermercado: <span class="degradado">el mercado se lee como un sistema</span></h1>', True)
s = cambiar(s, r'<p class="hero__bajada">.*?</p>',
            '<p class="hero__bajada">Cómo los datos de inflación y empleo marcan la ruta de las tasas, y cómo esa ruta mueve al dólar, al oro, al cobre y al peso chileno. La dirección te la da el intermercado; la entrada, los niveles.</p>', True)
s = cambiar(s, r'<div class="guia-meta">.*?</div>',
            '<div class="guia-meta"><span class="vidrio">13 min de lectura</span><span class="vidrio">12 gráficos animados</span><span class="vidrio">Gratis</span></div>', True)
s = cambiar(s, r"<ol>\s*<li><a href=\"#que-es\">.*?</ol>", """<ol>
        <li><a href="#que-es">Qué es el intermercado</a></li>
        <li><a href="#datos">Los datos y las tasas</a></li>
        <li><a href="#ruta">Dos rutas: dólar u oro</a></li>
        <li><a href="#activos">Los activos que miro</a></li>
        <li><a href="#juntos">¿Juntos o separados?</a></li>
        <li><a href="#ejemplo">Un ejemplo real</a></li>
        <li><a href="#errores">Errores comunes</a></li>
        <li><a href="#resumen">Resumen</a></li>
        <li><a href="#preguntas">Preguntas frecuentes</a></li>
      </ol>""", True)
a = s.index('<article class="articulo">') + len('<article class="articulo">')
b = s.index('      <div class="completado vidrio">')
s = s[:a] + articulo + s[b:]
s = cambiar(s, "<small>NIVEL 04 COMPLETADO</small>", "<small>NIVEL 05 COMPLETADO</small>")
s = cambiar(s, "<b>Ya sabes usar los indicadores sin que te engañen.</b>", "<b>Ya sabes leer de qué lado jugar antes de mirar el gráfico.</b>")
s = cambiar(s, "Siguiente: <strong>Nivel 05 · Intermercado</strong> (próximamente). Suscríbete y te aviso cuando salga.",
            "Siguiente: <strong>Nivel 06 · Gestión de riesgo</strong> (próximamente). Suscríbete y te aviso cuando salga.")
s = re.sub(r'\?v=\d+', V, s)
(raiz / "guias/intermercado.html").write_text(s, encoding="utf-8")

# guía 04: el siguiente nivel ya existe
p4 = raiz / "guias/indicadores-tecnicos.html"
s4 = p4.read_text(encoding="utf-8")
if "intermercado.html" not in s4:
    s4 = cambiar(s4, "Siguiente: <strong>Nivel 05 · Intermercado</strong> (próximamente). Suscríbete y te aviso cuando salga.",
                 'Siguiente: <a href="intermercado.html"><strong>Nivel 05 · Intermercado →</strong></a>')
p4.write_text(re.sub(r'\?v=\d+', V, s4), encoding="utf-8")
for nombre in ["guias/soportes-y-resistencias.html", "guias/tendencia-y-estructura.html", "guias/velas-japonesas.html"]:
    p = raiz / nombre
    p.write_text(re.sub(r'\?v=\d+', V, p.read_text(encoding="utf-8")), encoding="utf-8")

# portada: nivel 05 disponible, mapa con los activos de Bravo
pi = raiz / "index.html"
si = pi.read_text(encoding="utf-8")
if "guias/intermercado.html" not in si:
    viejo = re.search(r'<div class="nivel nivel--bloqueado vidrio revelar retraso-1" style="--tinte:rgba\(139,92,246,.22\)">\s*<div class="nivel__cab">\s*<div><span class="nivel__num">NIVEL 05.*?</div>\s*</div>\s*(?=<div class="nivel)', si, re.S)
    assert viejo
    bloque = viejo.group(0)
    nuevo = (bloque.replace('<div class="nivel nivel--bloqueado vidrio revelar retraso-1"', '<a class="nivel vidrio revelar retraso-1" href="guias/intermercado.html"', 1)
             .replace("NIVEL 05 · EN PREPARACIÓN", "NIVEL 05 · DISPONIBLE")
             .replace("Leer el oro, el dólar, las tasas y los índices como un solo sistema.",
                      "Datos, tasas, dólar, oro y cobre: de qué lado jugar antes de mirar el gráfico.")
             .replace("<span>🔒 En preparación</span><span>pronto</span>", "<span>Leer guía →</span><span>6 activos</span>")
             .replace('<i style="--p:5%"></i>', '<i style="--p:100%"></i>'))
    nuevo = nuevo.rstrip()
    assert nuevo.endswith("</div>")
    nuevo = nuevo[: -len("</div>")] + "</a>\n        "
    si = si.replace(bloque, nuevo, 1)

MAPA = '''<svg viewBox="0 0 600 420" id="mapa" role="img" aria-label="Mapa de cómo se relacionan las tasas, el dólar, el oro, la plata, el cobre, USDCLP y USDMXN">
            <path class="linea linea--pos" data-rel="juntos" d="M300 70 L300 215"/>
            <path class="linea linea--neg" data-rel="reves" d="M300 70 L120 140"/>
            <path class="linea linea--neg" data-rel="reves" d="M300 215 L120 140"/>
            <path class="linea linea--pos" data-rel="juntos" d="M120 140 L120 360"/>
            <path class="linea linea--pos" data-rel="juntos" d="M300 215 L480 215"/>
            <path class="linea linea--neg" data-rel="reves" d="M480 70 L480 215"/>
            <path class="linea linea--pos" data-rel="juntos" d="M480 360 L480 215"/>
            <g id="correlaciones"></g>
            <g class="nodo" style="color:#b79cff"><circle class="halo" cx="300" cy="70" r="46"/><circle class="cuerpo" cx="300" cy="70" r="34"/><text x="300" y="68">Tasas</text><text class="sub" x="300" y="85">FED</text></g>
            <g class="nodo" style="color:#2dd4bf"><circle class="halo" cx="300" cy="215" r="46"/><circle class="cuerpo" cx="300" cy="215" r="34"/><text x="300" y="213">Dólar</text><text class="sub" x="300" y="230">DXY</text></g>
            <g class="nodo" style="color:#f5c044"><circle class="halo" cx="120" cy="140" r="46"/><circle class="cuerpo" cx="120" cy="140" r="34"/><text x="120" y="138">Oro</text><text class="sub" x="120" y="155">XAUUSD</text></g>
            <g class="nodo" style="color:#cbd5e1"><circle class="halo" cx="120" cy="360" r="46"/><circle class="cuerpo" cx="120" cy="360" r="34"/><text x="120" y="358">Plata</text><text class="sub" x="120" y="375">XAGUSD</text></g>
            <g class="nodo" style="color:#ff7a1a"><circle class="halo" cx="480" cy="70" r="46"/><circle class="cuerpo" cx="480" cy="70" r="34"/><text x="480" y="68">Cobre</text><text class="sub" x="480" y="85">HG</text></g>
            <g class="nodo" style="color:#60a5fa"><circle class="halo" cx="480" cy="215" r="46"/><circle class="cuerpo" cx="480" cy="215" r="34"/><text x="480" y="213" style="font-size:13px">USDCLP</text><text class="sub" x="480" y="230">Chile</text></g>
            <g class="nodo" style="color:#4ade80"><circle class="halo" cx="480" cy="360" r="46"/><circle class="cuerpo" cx="480" cy="360" r="34"/><text x="480" y="358" style="font-size:13px">USDMXN</text><text class="sub" x="480" y="375">México</text></g>
          </svg>'''
si = cambiar(si, r'<svg viewBox="0 0 600 420" id="mapa".*?</svg>', MAPA, True)
si = cambiar(si, r'<div class="mapa__lado">.*?<div class="leyenda">', '''<div class="mapa__lado">
          <div class="lectura vidrio revelar retraso-1">
            <h3>Datos → Tasas</h3>
            <p>La inflación y el empleo marcan la ruta de la Fed. La CME muestra qué espera el mercado.</p>
          </div>
          <div class="lectura vidrio revelar retraso-2">
            <h3>Tasas ↑ → Dólar ↑, Oro ↓</h3>
            <p>Con tasas altas, el dólar rinde más y el oro, que no paga intereses, pierde atractivo. La plata confirma al oro.</p>
          </div>
          <div class="lectura vidrio revelar retraso-3">
            <h3>Cobre ↓ → USDCLP ↑</h3>
            <p>El cobre es la principal exportación de Chile: si cae, el peso se debilita. USDMXN confirma si el movimiento es de toda la región.</p>
          </div>
          <div class="leyenda">''', True)
si = cambiar(si, "Antes de mirar un gráfico, miro cómo se empujan los activos entre sí. Si las tasas suben, el dólar se fortalece y el oro sufre. Esa lectura es la base de todo lo que enseño.",
             "Antes de mirar un gráfico, sigo los datos que marcan la ruta de las tasas y miro cómo se empujan los activos entre sí. Opero oro y USDCLP, y los leo junto al cobre, la plata y el peso mexicano.")
si = cambiar(si, "cómo se mueven entre sí el oro, el dólar, las tasas y los índices.",
             "cómo se mueven entre sí las tasas, el dólar, el oro y el cobre.")
si = re.sub(r'\?v=\d+', V, si)
pi.write_text(si, encoding="utf-8")

# v2.js: las etiquetas del mapa salen de cada línea (data-rel) y van en su punto medio
pj = raiz / "assets/v2.js"
sj = pj.read_text(encoding="utf-8")
if "data-rel" not in sj:
    sj = cambiar(sj, r"    const pares = \[.*?\];\n", """    const pares = [...document.querySelectorAll("#mapa .linea[data-rel]")].map(l => {
      const [x1, y1, x2, y2] = l.getAttribute("d").match(/[\\d.]+/g).map(Number);
      return { x: (x1 + x2) / 2, y: (y1 + y2) / 2, juntos: l.dataset.rel === "juntos" };
    });
""", True)
    pj.write_text(sj, encoding="utf-8")

# estilos nuevos
pc = raiz / "assets/v2.css"
sc = pc.read_text(encoding="utf-8")
if ".lado--par" not in sc:
    sc += """
/* guía 05: pares de activos, rutas y gráficos chicos */
.lado--par { background: rgba(255,255,255,.03); border-color: var(--vidrio-borde); }
.lado--par .lado__tag { color: var(--texto); background: rgba(255,255,255,.08); }
.lado--par p { font-size: .9rem; margin: 8px 0 0; }
.mini__nombre { display: block; font: 600 .72rem var(--mono); color: var(--suave); margin: 6px 0 2px; }
.rutas { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin: 18px 0; }
.ruta { padding: 18px 20px; border-radius: 16px; }
.ruta h3 { margin: 0 0 4px; }
.ruta__por { color: var(--suave); font-size: .9rem; margin: 0 0 8px; }
.ruta ul { margin: 0; padding-left: 18px; }
@media (max-width: 760px) { .rutas { grid-template-columns: 1fr; } }
"""
    pc.write_text(sc, encoding="utf-8")

if "--prueba" in sys.argv:
    prueba = s.replace('class="revelar', 'class="visible revelar').replace('href="../', 'href="').replace('src="../', 'src="')
    (raiz / "_prueba.html").write_text(prueba, encoding="utf-8")
print("ok")
