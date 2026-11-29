"""Genera la guía 04 Indicadores técnicos desde la guía 02 y abre el nivel en la portada."""
import re, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import datos_ind as d

raiz = pathlib.Path(__file__).resolve().parents[2]
base = (raiz / "guias/tendencia-y-estructura.html").read_text(encoding="utf-8")
CAL = d.CAL


def cambiar(s, viejo, nuevo, regex=False):
    if regex:
        r, n = re.subn(viejo, lambda m: nuevo, s, count=1, flags=re.S)
    else:
        n = s.count(viejo); r = s.replace(viejo, nuevo, 1)
    assert n >= 1, viejo[:70]
    return r


def graf(datos, cal=CAL, alto=230, ancho=True, panel=None, **attrs):
    """svg de velas; attrs extra van como data-* (guion bajo → guion)."""
    clases = "velas" + (" velas--ancho" if ancho else "") + (" velas--panel" if panel else "")
    a = [f'class="{clases}"', f'data-alto="{alto}"', f'data-calentar="{cal}"', 'data-ritmo="260"']
    if panel:
        a.append(f'data-panel="{panel}"')
    for k, v in attrs.items():
        a.append(f'data-{k.replace("_", "-")}="{v}"')
    a.append(f'data-velas="{d.texto(datos)}"')
    return f'<svg {" ".join(a)}></svg>'


def leyenda(*items):
    return '<div class="leyenda">' + "".join(f'<span class="ley--{k}">{t}</span>' for k, t in items) + "</div>"


EMAS = (("1", "EMA 8"), ("2", "EMA 13"))
EMAS3 = EMAS + (("3", "EMA 100"),)


def lado(tipo, svg, texto, ley=""):
    tag = "✕ Así no" if tipo == "mal" else "✓ Así sí"
    return f'''<div class="lado lado--{tipo}">
              <span class="lado__tag">{tag}</span>
              {ley}{svg}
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


# errores: se recortan las series para que quepan lado a lado (cal + desde)
def orden(lado_, vela, desde, sl="", tp="", texto=""):
    return f"{lado_}:{vela - desde}:1:{sl}:{tp}:{texto}".rstrip(":")


def ventana(clave, desde, hasta):
    """velas de la serie hasta la vela visible `hasta`, mostrando desde `desde`."""
    c = getattr(d, "CALS", {}).get(clave, CAL)
    return d.E[clave][:c + hasta + 1], c + desde


def gerr(clave, desde, hasta, panel=None, alto=300, **attrs):
    datos, cal = ventana(clave, desde, hasta)
    return graf(datos, cal, alto, False, panel, **attrs)


errores = "\n        ".join([
    caso("Vender solo porque el RSI pasó de 70",
         (gerr("rsi_tend", 5, 20, "rsi:14", panel_alto=150, orden=orden("venta", 11, 5, 105)),
          "«Está sobrecomprado, tiene que bajar»: vendes con el RSI sobre 70 en plena tendencia alcista. El precio retrocede un poco, sigue subiendo y <strong>toca tu stop</strong>."),
         (gerr("rsi_tend", 5, 20, "rsi:14", panel_alto=150, orden=orden("compra", 15, 5, 101.4, 105.6)),
          "En tendencia alcista, el RSI alto confirma fuerza. Esperas el retroceso: el RSI baja a la zona de 50, rebota y compras. La tendencia te lleva al <strong>objetivo</strong>.")),
    caso("Comprar el cruce de las EMA en un lateral",
         (gerr("ema_lat", 6, 23, medias="ema:8; ema:13", orden=orden("compra", 14, 6, 100.9)),
          "El mercado no tiene dirección, pero la EMA 8 cruza sobre la 13 y compras. En un lateral las medias se cruzan todo el tiempo: el precio vuelve a bajar y <strong>toca tu stop</strong>.", leyenda(*EMAS)),
         (gerr("ema100", 4, 22, medias="ema:8; ema:13; ema:100", orden=orden("compra", 17, 4, 99.8, 104.8)),
          "El precio retrocede hasta la EMA 100 y reacciona. Compras cuando la EMA 8 vuelve a cruzar sobre la 13, con el stop bajo la zona, y llegas al <strong>objetivo</strong>.", leyenda(*EMAS3))),
    caso("Comprar el cruce de las EMA contra la tendencia",
         (gerr("baj100", 3, 20, medias="ema:8; ema:13; ema:100", orden=orden("compra", 13, 3, 93.3)),
          "El precio está bajo la EMA 100 y viene haciendo máximos y mínimos más bajos. En un rebote, la EMA 8 cruza sobre la 13 y compras. Era solo un rebote: la caída sigue y <strong>toca tu stop</strong>.", leyenda(*EMAS3)),
         (gerr("baj100", 3, 20, medias="ema:8; ema:13; ema:100", orden=orden("venta", 15, 3, 95.5, 88.2)),
          "Esperas que termine el rebote: la EMA 8 vuelve a cruzar bajo la 13, a favor de la tendencia y bajo la EMA 100, y vendes con el stop sobre el rebote. La caída te lleva al <strong>objetivo</strong>.", leyenda(*EMAS3))),
])

articulo = f'''
      <h2 id="que-es">Qué es un indicador</h2>
      <p>Un <strong>indicador</strong> es un cálculo hecho con los precios pasados que se dibuja en el gráfico. No sabe nada que el precio no sepa: toma los últimos cierres y los resume en una línea o en un número.</p>
      <p>Por eso va siempre <strong>un paso detrás</strong> del precio. No predice; ordena lo que ya pasó para que lo veas más claro. Hay tres familias:</p>
      <ul>
        <li><strong>De tendencia</strong> (las medias móviles): te dicen hacia dónde va el mercado.</li>
        <li><strong>De impulso</strong> (el RSI): te dicen con cuánta fuerza se mueve y cuándo esa fuerza se agota.</li>
        <li><strong>De volatilidad</strong> (el ATR): te dicen cuánto se está moviendo el precio.</li>
      </ul>
      <div class="clave vidrio">
        <p><strong>Idea clave:</strong> el precio manda y el indicador confirma. Primero lees lo que aprendiste en los niveles 01 a 03 (zonas, tendencia y velas); el indicador viene después, para darte más o menos confianza.</p>
      </div>

      <h2 id="medias">Medias móviles exponenciales (EMA)</h2>
      <p>Una <strong>media móvil</strong> es el promedio de los últimos cierres, recalculado en cada vela. La <strong>exponencial (EMA)</strong> le da más peso a las velas recientes, así que reacciona antes que la media simple. Es la que uso siempre, y trabajo con tres:</p>
      <ul>
        <li><strong>EMA 8 y EMA 13:</strong> las rápidas. Siguen al precio de cerca y las uso para tres cosas:
          <ul>
            <li><strong>Medir el impulso:</strong> mientras la 8 va sobre la 13 y se separan, el movimiento tiene fuerza.</li>
            <li><strong>Reconocer un posible cambio:</strong> cuando se juntan y la 8 cruza a la 13, la tendencia se frena y puede darse vuelta.</li>
            <li><strong>Entrar:</strong> el cruce a favor de la tendencia es mi señal de entrada.</li>
          </ul>
        </li>
        <li><strong>EMA 100:</strong> la lenta. En el gráfico de 5 minutos la uso como <strong>zona importante de reacción</strong>: cuando el precio llega a ella, suele frenarse y rebotar, igual que en un soporte o una resistencia.</li>
      </ul>
      <figure class="figura vidrio">
        {leyenda(*EMAS)}
        {graf(d.E["ema_tend"], alto=250, medias="ema:8; ema:13")}
        <figcaption>Tendencia alcista: el precio va sobre la EMA 8 y la 13, y la 8 se mantiene sobre la 13. En cada retroceso se acercan, y al retomar la subida vuelven a abrirse.</figcaption>
      </figure>
      <h3>La EMA 100 como zona de reacción</h3>
      <p>La EMA 100 se mueve lento, así que funciona como un piso (o techo) que acompaña a la tendencia. No la trates como una línea exacta: es una <strong>zona</strong>. El precio puede pasarla un poco y volver.</p>
      <figure class="figura vidrio">
        {leyenda(*EMAS3)}
        {graf(d.E["ema100"], 120, alto=260, medias="ema:8; ema:13; ema:100", marcas="14:l:Reacción en EMA 100:alza; 17:h:8 cruza sobre 13:alza")}
        <figcaption>El precio retrocede hasta la EMA 100, la toca, reacciona y la EMA 8 vuelve a cruzar sobre la 13: la tendencia se retoma.</figcaption>
      </figure>
      <p>Para qué sirven, en resumen:</p>
      <ul>
        <li><strong>Leer la tendencia de un vistazo:</strong> precio sobre las medias y medias subiendo = alcista. Precio debajo y medias bajando = bajista.</li>
        <li><strong>Medir el impulso:</strong> la EMA 8 sobre la 13 y separándose = el movimiento tiene fuerza. Juntándose = se está cansando.</li>
        <li><strong>Encontrar zonas de entrada:</strong> los retrocesos a la EMA 100 son lugares donde esperar una reacción, igual que una zona del nivel 01.</li>
      </ul>
      <p><strong>Cuándo engañan:</strong> en un mercado lateral. Las medias se aplanan, se enredan, y la 8 cruza a la 13 una y otra vez. Cada cruce parece una señal y ninguna lo es.</p>
      <figure class="figura vidrio">
        {leyenda(*EMAS)}
        {graf(d.E["ema_lat"], alto=220, medias="ema:8; ema:13")}
        <figcaption>Lateral: la EMA 8 y la 13 se cruzan varias veces y el precio va de un lado a otro. Aquí los cruces no te dicen nada.</figcaption>
      </figure>

      <h2 id="rsi">RSI: la fuerza del movimiento</h2>
      <p>El <strong>RSI</strong> (índice de fuerza relativa) compara cuánto subió el precio con cuánto bajó en las últimas 14 velas, y lo resume en un número de 0 a 100. Se dibuja en un panel aparte, debajo del gráfico.</p>
      <ul>
        <li><strong>Sobre 50:</strong> mandan los compradores. <strong>Bajo 50:</strong> mandan los vendedores.</li>
        <li><strong>Sobre 70:</strong> zona de sobrecompra. El precio subió rápido.</li>
        <li><strong>Bajo 30:</strong> zona de sobreventa. El precio cayó rápido.</li>
      </ul>
      <p>El error más común es leer «sobrecompra» como «va a bajar». En una tendencia alcista fuerte el RSI <strong>vive</strong> entre 50 y 70 y toca 70 una y otra vez: eso es fuerza, no una señal de venta.</p>
      <figure class="figura vidrio">
        {graf(d.E["rsi_tend"], CAL + 4, alto=230, panel="rsi:14", panel_alto=140, marcas="5:h:Pasa de 70:neutra; 10:l:Vuelve a 50:alza; 18:l:Vuelve a 50:alza; 26:l:Vuelve a 50:alza")}
        <figcaption>Mientras el precio no tiene dirección, el RSI ronda los 50. Cuando empieza la subida pasa de 70, y en cada retroceso se apoya cerca de 50: esos retrocesos son los momentos de compra.</figcaption>
      </figure>
      <h3>La divergencia: cuando el impulso se agota</h3>
      <p>Una <strong>divergencia bajista</strong> aparece cuando el precio hace un máximo más alto, pero el RSI hace un máximo más bajo. El precio sube, pero cada vez con menos fuerza. Es un aviso, no una orden: la confirmación la da la estructura, igual que en el nivel 02.</p>
      <figure class="figura vidrio">
        {graf(d.E["rsi_div"], alto=230, panel="rsi:14", panel_alto=140, marcas="11:h:Máx:neutra; 28:h:Máx ↑:alza", panel_lineas="11:28:baja")}
        <figcaption>El precio marca un máximo más alto, pero el RSI no lo acompaña (línea roja). Poco después la subida se agota y el precio cae.</figcaption>
      </figure>

      <h2 id="atr">ATR: cuánto se mueve el mercado</h2>
      <p>El <strong>ATR</strong> (rango verdadero promedio) mide cuánto se mueve el precio por vela, en promedio, en las últimas 14 velas. No dice si sube o baja: dice si el mercado está tranquilo o agitado. Un ATR alto significa velas grandes; uno bajo, velas chicas.</p>
      <p>Una forma práctica de usarlo es el <strong>canal ATR</strong> (también se conoce como canal de Keltner): se dibuja una línea sobre la EMA 13 y otra bajo ella, a una distancia de una o dos veces el ATR. El canal se ensancha cuando el mercado se agita y se angosta cuando se calma.</p>
      <figure class="figura vidrio">
        {leyenda(("2", "EMA 13"), ("canal", "Canal ATR"))}
        {graf(d.E["ema_tend"], alto=250, medias="ema:13:2", canal="13:14:1.5")}
        <figcaption>Canal ATR sobre la EMA 13: acompaña al precio y su ancho cambia con la volatilidad. Los bordes muestran hasta dónde suele llegar el precio en condiciones normales.</figcaption>
      </figure>
      <ul>
        <li><strong>Niveles clave:</strong> los bordes del canal marcan hasta dónde se estira el precio normalmente. Un precio fuera del canal está estirado.</li>
        <li><strong>Dónde poner el stop:</strong> un stop dentro del ruido normal del mercado se toca por azar. El ATR te dice cuánto espacio necesita la operación.</li>
      </ul>
      <div class="clave vidrio">
        <p><strong>Cómo lo uso yo:</strong> sé usar los canales ATR y son una buena opción para marcar niveles o decidir el stop. Pero hoy mi operativa se basa en la <strong>estructura</strong>: los máximos y mínimos del nivel 02. El stop va donde la estructura dice que mi idea dejó de valer, no a una distancia fija.</p>
      </div>

      <h2 id="no-uso">Lo que no uso: MACD y Bollinger</h2>
      <p>Te los nombro porque los vas a ver en todas partes, pero no están en mi gráfico:</p>
      <ul>
        <li><strong>MACD:</strong> mide la distancia entre dos medias exponenciales y sus cruces. Lo usé, pero hoy el cruce de la EMA 8 con la 13 me muestra lo mismo directo sobre el precio.</li>
        <li><strong>Bandas de Bollinger:</strong> una media con dos bandas que se abren y cierran según la volatilidad. Para ver si el precio está estirado ya tengo el RSI, y en mi gráfico principal serían ruido visual. Ahí ya tengo la EMA 8, la 13 y la 100, los soportes y resistencias, los niveles clave y las velas.</li>
      </ul>

      <h2 id="combinar">Cómo combinarlos</h2>
      <p>Más indicadores no es más información. RSI, MACD y estocástico miden lo mismo (el impulso): si los pones juntos, solo ves tres veces la misma señal. Lo que funciona es <strong>uno de cada familia</strong>, sobre una lectura limpia del precio:</p>
      <ol>
        <li><strong>Tendencia con las EMA:</strong> ¿el precio está sobre o bajo las medias? ¿La EMA 8 va sobre la 13?</li>
        <li><strong>Zona con el precio:</strong> ¿el retroceso llega a un soporte, a la EMA 100 o al último mínimo más alto?</li>
        <li><strong>Impulso con el RSI:</strong> ¿se apoya en 50 en el retroceso? ¿Hay divergencia?</li>
        <li><strong>Entrada con una vela:</strong> la confirmación del nivel 03.</li>
      </ol>
      <p><strong>Así se ve mi gráfico:</strong> la EMA 8, la 13 y la 100 sobre el precio, las líneas de tendencia, el soporte y la resistencia clave, y abajo el RSI de 14 con sus niveles 70, 50 y 30. Nada más. Lo que manda es la estructura; las medias y el RSI la confirman.</p>
      <div class="clave vidrio">
        <p><strong>Regla práctica:</strong> si el precio y el indicador dicen cosas distintas, gana el precio. El indicador está hecho con precios pasados; el precio es lo que está pasando ahora.</p>
      </div>

      <h2 id="errores">Errores comunes</h2>
      <p>En cada ejemplo, a la izquierda el error y a la derecha cómo hacerlo bien.</p>
      <div class="casos">
        {errores}
      </div>

      <h2 id="resumen">Resumen</h2>
      <ul>
        <li>Un indicador resume precios pasados: confirma, no predice.</li>
        <li>La EMA 8 y la 13 miden el impulso; la EMA 100 en 5 minutos es una zona de reacción. En lateral, los cruces no sirven.</li>
        <li>El RSI sobre 70 en tendencia es fuerza, no venta. La divergencia avisa que el impulso se agota.</li>
        <li>El ATR mide la volatilidad; el canal ATR sobre la EMA 13 marca niveles y espacio para el stop.</li>
        <li>MACD y Bollinger repiten lo que ya dicen las EMA y el RSI.</li>
        <li>Uno de cada familia, y el precio siempre manda.</li>
      </ul>

      <h2 id="preguntas">Preguntas frecuentes</h2>
      <div class="preguntas">
        <details class="vidrio"><summary>¿Qué configuración uso?</summary><p>Uso la EMA 8, la 13 y la 100; RSI de 14 con tres niveles: 70, 50 y 30; ATR de 14 para el canal sobre la EMA 13. Cambiar los números buscando la configuración perfecta es perder el tiempo: lo que importa es cómo los lees.</p></details>
        <details class="vidrio"><summary>¿EMA o media simple?</summary><p>La EMA reacciona antes porque pesa más las velas recientes. La simple es más suave y más lenta. Para operar, prefiero la EMA; lo importante es usar siempre la misma.</p></details>
        <details class="vidrio"><summary>¿Puedo operar solo con indicadores?</summary><p>Se puede, pero vas a llegar tarde a todo. Los indicadores funcionan mucho mejor como confirmación de una lectura de precio: zona, tendencia y vela.</p></details>
        <details class="vidrio"><summary>¿En qué temporalidad funcionan?</summary><p>En todas, con la misma lógica. Igual que con la tendencia, mira primero la temporalidad mayor. En 5 minutos, la EMA 100 es la zona que más respeto.</p></details>
      </div>
'''

s = base
s = cambiar(s, r"<title>.*?</title>", "<title>Indicadores técnicos: guía completa — Bravo Trading</title>", True)
s = cambiar(s, r'<meta name="description" content=".*?">',
            '<meta name="description" content="Aprende a usar las medias móviles exponenciales (EMA 8, 13 y 100), el RSI y el ATR: para qué sirve cada uno, cómo combinarlos y cuándo engañan.">', True)
s = cambiar(s, "Tendencia y estructura</p>", "Indicadores técnicos</p>")
s = cambiar(s, r'<svg class="insignia insignia--grande".*?</svg>',
            '<svg class="insignia insignia--grande" viewBox="0 0 64 64" aria-hidden="true"><use href="#escudo" fill="url(#g-oro)"/><path d="M16 34 C21 20 26 20 31 32 S41 44 48 28" stroke="#fff" stroke-width="3" fill="none"/></svg>', True)
s = cambiar(s, "// Nivel 02 · Principiante", "// Nivel 04 · Intermedio")
s = cambiar(s, r"<h1>.*?</h1>", '<h1>Indicadores técnicos: <span class="degradado">el precio manda, el indicador confirma</span></h1>', True)
s = cambiar(s, r'<p class="hero__bajada">.*?</p>',
            '<p class="hero__bajada">Medias móviles, RSI y ATR: qué mide cada uno, cómo los uso y en qué momentos te mienten. Con lo que ya sabes de zonas, tendencia y velas, los indicadores dejan de ser adornos y pasan a ser una segunda opinión.</p>', True)
s = cambiar(s, r'<div class="guia-meta">.*?</div>',
            '<div class="guia-meta"><span class="vidrio">14 min de lectura</span><span class="vidrio">12 gráficos animados</span><span class="vidrio">Gratis</span></div>', True)
s = cambiar(s, r"<ol>\s*<li><a href=\"#que-es\">.*?</ol>", """<ol>
        <li><a href="#que-es">Qué es un indicador</a></li>
        <li><a href="#medias">Medias móviles (EMA)</a></li>
        <li><a href="#rsi">RSI</a></li>
        <li><a href="#atr">ATR</a></li>
        <li><a href="#no-uso">Lo que no uso</a></li>
        <li><a href="#combinar">Cómo combinarlos</a></li>
        <li><a href="#errores">Errores comunes</a></li>
        <li><a href="#resumen">Resumen</a></li>
        <li><a href="#preguntas">Preguntas frecuentes</a></li>
      </ol>""", True)
a = s.index('<article class="articulo">') + len('<article class="articulo">')
b = s.index('      <div class="completado vidrio">')
s = s[:a] + articulo + s[b:]
s = cambiar(s, "<small>NIVEL 02 COMPLETADO</small>", "<small>NIVEL 04 COMPLETADO</small>")
s = cambiar(s, "<b>Ya sabes leer hacia dónde va el mercado.</b>", "<b>Ya sabes usar los indicadores sin que te engañen.</b>")
s = cambiar(s, r'Siguiente: <a href="velas-japonesas.html"><strong>Nivel 03 · Velas japonesas →</strong></a>',
            "Siguiente: <strong>Nivel 05 · Intermercado</strong> (próximamente). Suscríbete y te aviso cuando salga.", True)
s = re.sub(r'\?v=\d+', '?v=10', s)
(raiz / "guias/indicadores-tecnicos.html").write_text(s, encoding="utf-8")

# guía 03: el siguiente nivel ya existe
p3 = raiz / "guias/velas-japonesas.html"
s3 = p3.read_text(encoding="utf-8")
if "indicadores-tecnicos.html" not in s3:
    s3 = cambiar(s3, "Siguiente: <strong>Nivel 04 · Indicadores técnicos</strong> (próximamente). Suscríbete y te aviso cuando salga.",
                 'Siguiente: <a href="indicadores-tecnicos.html"><strong>Nivel 04 · Indicadores técnicos →</strong></a>')
p3.write_text(re.sub(r'\?v=\d+', '?v=10', s3), encoding="utf-8")

# las otras páginas: subir la versión de los recursos
for nombre in ["guias/soportes-y-resistencias.html", "guias/tendencia-y-estructura.html"]:
    p = raiz / nombre
    p.write_text(re.sub(r'\?v=\d+', '?v=10', p.read_text(encoding="utf-8")), encoding="utf-8")

# portada: el nivel 04 pasa a disponible
pi = raiz / "index.html"
si = pi.read_text(encoding="utf-8")
if "guias/indicadores-tecnicos.html" not in si:
    viejo = re.search(r'<div class="nivel nivel--bloqueado vidrio revelar" style="--tinte:rgba\(245,192,68,.2\)">\s*<div class="nivel__cab">\s*<div><span class="nivel__num">NIVEL 04.*?</div>\s*</div>\s*(?=<div class="nivel)', si, re.S)
    assert viejo
    bloque = viejo.group(0)
    nuevo = (bloque.replace('<div class="nivel nivel--bloqueado vidrio revelar"', '<a class="nivel vidrio revelar" href="guias/indicadores-tecnicos.html"', 1)
             .replace("NIVEL 04 · EN PREPARACIÓN", "NIVEL 04 · DISPONIBLE")
             .replace("Medias móviles, RSI, MACD y Bollinger: para qué sirve cada uno y cuándo engaña.",
                      "EMAs, RSI y ATR: para qué sirve cada uno, cómo combinarlos y cuándo engañan.")
             .replace("<span>🔒 En preparación</span><span>pronto</span>", "<span>Leer guía →</span><span>3 indicadores</span>")
             .replace('<i style="--p:10%"></i>', '<i style="--p:100%"></i>'))
    nuevo = nuevo.rstrip()
    assert nuevo.endswith("</div>")
    nuevo = nuevo[: -len("</div>")] + "</a>\n        "
    si = si.replace(bloque, nuevo, 1)
si = re.sub(r'\?v=\d+', '?v=10', si)
pi.write_text(si, encoding="utf-8")

if "--prueba" in sys.argv:
    prueba = s.replace('class="revelar', 'class="visible revelar').replace('href="../', 'href="').replace('src="../', 'src="')
    (raiz / "_prueba.html").write_text(prueba, encoding="utf-8")
print("ok")
