import re, pathlib, sys
raiz = pathlib.Path(__file__).resolve().parents[2]
base = (raiz / "guias/soportes-y-resistencias.html").read_text(encoding="utf-8")

def cambiar(s, viejo, nuevo, regex=False):
    if regex:
        r, n = re.subn(viejo, lambda m: nuevo, s, count=1, flags=re.S)
    else:
        n = s.count(viejo); r = s.replace(viejo, nuevo, 1)
    assert n >= 1, viejo[:70]
    return r

def v(lista):
    return "; ".join(",".join(f"{x:g}" for x in c) for c in lista)

# --- datos de los gráficos ---
ALZA = [(50,53,49,52.5),(52.5,56,52,55.5),(55.5,58,55,57.5),(57.5,58,54,54.5),(54.5,55,52.5,53.5),
        (53.5,58,53,57.5),(57.5,62,57,61.5),(61.5,63.5,61,62),(62,62.5,58.5,59),(59,59.5,57,58.5),
        (58.5,63,58,62.5),(62.5,67,62,66.5),(66.5,69,66,68)]
BAJA = [(120-o,120-l,120-h,120-c) for o,h,l,c in ALZA]
LATERAL = [(55,58,54,57.5),(57.5,60,57,59),(59,60.3,56,56.5),(56.5,57,52,52.5),(52.5,53,50,51),
           (51,55,50.5,54.5),(54.5,59,54,58.5),(58.5,60.2,57.5,58),(58,58.5,53,53.5),(53.5,54,50.2,52.5),
           (52.5,56,52,55.5)]
DIRECTRIZ = ALZA + [(68,68.5,64,64.5),(64.5,65,61.7,62.5),(62.5,67,62,66.5)]
QUIEBRE = [(50,53,49.5,52.5),(52.5,57,52,56.5),(56.5,58,55,55.5),(55.5,56,53,53.5),(53.5,58,53,57.5),
           (57.5,62,57,61.5),(61.5,62,57.5,58),(58,58.5,56,57),(57,60,56.5,59.5),(59.5,59.8,54.5,54.8),
           (54.8,57,54.5,56.5),(56.5,57,52,52.5)]
RETROCESO = ALZA[:12]

M_ALZA = "2:h:Máx:neutra; 4:l:Mín:neutra; 7:h:Máx ↑:alza; 9:l:Mín ↑:alza; 12:h:Máx ↑:alza"
M_BAJA = "2:l:Mín:neutra; 4:h:Máx:neutra; 7:l:Mín ↓:baja; 9:h:Máx ↓:baja; 12:l:Mín ↓:baja"
M_LAT = "2:h:Máx =:neutra; 4:l:Mín =:neutra; 7:h:Máx =:neutra; 9:l:Mín =:neutra"
M_QUI = "2:h:Máx:neutra; 3:l:Mín:neutra; 5:h:Máx ↑:alza; 7:l:Mín ↑:alza; 8:h:Máx ↓:baja; 9:l:Quiebre:baja; 11:l:Mín ↓:baja"

def lado(tipo, svg, texto):
    tag = "✕ Así no" if tipo == "mal" else "✓ Así sí"
    return f'''<div class="lado lado--{tipo}">
              <span class="lado__tag">{tag}</span>
              {svg}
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

errores = "\n        ".join([
    caso("Operar contra la tendencia",
         (f'<svg class="velas" data-alto="220" data-orden="venta:11:1:68.5" data-velas="{v(ALZA)}"></svg>',
          "«Ya subió mucho, tiene que bajar»: vendes en plena subida. El mercado sigue su camino y <strong>toca tu stop</strong>."),
         (f'<svg class="velas" data-alto="220" data-orden="compra:9:1:56.4:66" data-velas="{v(ALZA)}"></svg>',
          "Esperas un retroceso y compras cuando el precio hace un nuevo mínimo más alto, con el stop debajo. La tendencia te lleva al <strong>objetivo</strong>.")),
    caso("Forzar la línea de tendencia",
         (f'<svg class="velas" data-alto="200" data-lineas="1:52:10:60:mal:Forzada" data-velas="{v(DIRECTRIZ)}"></svg>',
          "La línea corta los cuerpos de las velas para que «calce». Así no te dice nada: el precio la cruza todo el tiempo."),
         (f'<svg class="velas" data-alto="200" data-lineas="4:52.5:9:57:alza:Directriz" data-velas="{v(DIRECTRIZ)}"></svg>',
          "La línea une dos mínimos claros y el precio la respeta en el tercer toque. Esa sí es una directriz útil.")),
    caso("Confundir un retroceso con un cambio de tendencia",
         (f'<svg class="velas" data-alto="220" data-orden="venta:8:1:64" data-velas="{v(RETROCESO)}"></svg>',
          "El precio baja un poco y vendes creyendo que la tendencia terminó. Era solo un retroceso: la subida sigue y <strong>toca tu stop</strong>."),
         (f'<svg class="velas" data-alto="220" data-orden="venta:10:1:60.5:52.5" data-velas="{v(QUIEBRE)}"></svg>',
          "Esperas que el precio rompa el último mínimo más alto (el quiebre) y vuelva a probarlo. Recién ahí vendes, y llegas al <strong>objetivo</strong>.")),
])

articulo = f'''
      <h2 id="que-es">Qué es una tendencia</h2>
      <p>Una <strong>tendencia</strong> es la dirección general del precio. No importa lo que haga una vela suelta, sino el camino que dibujan muchas velas juntas. Hay solo tres posibilidades:</p>
      <ul>
        <li><strong>Alcista:</strong> el precio sube haciendo escalones. Cada máximo es más alto que el anterior, y cada mínimo también.</li>
        <li><strong>Bajista:</strong> el precio baja en escalones. Cada máximo y cada mínimo son más bajos que los anteriores.</li>
        <li><strong>Lateral:</strong> el precio se mueve entre un piso y un techo sin ir a ningún lado: un rango, como el que viste en el nivel 01.</li>
      </ul>
      <figure class="figura vidrio">
        <svg class="velas velas--ancho" data-alto="220" data-marcas="{M_ALZA}" data-velas="{v(ALZA)}"></svg>
        <figcaption>Tendencia alcista: cada máximo supera al anterior (Máx ↑) y cada retroceso se frena más arriba que el anterior (Mín ↑).</figcaption>
      </figure>
      <div class="patrones">
        <div class="patron vidrio">
          <h3>Bajista <span class="senal senal--baja">Escalones hacia abajo</span></h3>
          <svg class="velas" data-marcas="{M_BAJA}" data-velas="{v(BAJA)}"></svg>
          <p>Máximos más bajos (Máx ↓) y mínimos más bajos (Mín ↓). Cada rebote se agota antes que el anterior.</p>
        </div>
        <div class="patron vidrio">
          <h3>Lateral <span class="senal senal--neutra">Sin dirección</span></h3>
          <svg class="velas" data-marcas="{M_LAT}" data-velas="{v(LATERAL)}"></svg>
          <p>Máximos y mínimos a la misma altura (=). Nadie gana: el precio va y vuelve entre soporte y resistencia.</p>
        </div>
      </div>

      <h2 id="estructura">Leer la estructura</h2>
      <p>La <strong>estructura</strong> es la secuencia de máximos y mínimos que va dejando el precio. Es la forma más objetiva de saber en qué tendencia estás, sin indicadores ni opiniones:</p>
      <ul>
        <li><strong>Máximo más alto + mínimo más alto</strong> (Máx ↑ y Mín ↑): tendencia alcista.</li>
        <li><strong>Máximo más bajo + mínimo más bajo</strong> (Máx ↓ y Mín ↓): tendencia bajista.</li>
        <li><strong>Ni una cosa ni la otra:</strong> lateral, o una tendencia que se está agotando.</li>
      </ul>
      <p>Para marcarlos, fíjate en los puntos donde el precio <strong>dio la vuelta con claridad</strong>: un máximo es la punta desde donde el precio cayó varias velas seguidas; un mínimo, el fondo desde donde subió. Los pequeños vaivenes de una o dos velas no cuentan.</p>
      <div class="clave vidrio">
        <p><strong>Idea clave:</strong> en una tendencia alcista, el dato más importante es el <em>último mínimo más alto</em>. Mientras el precio no lo pierda, la tendencia sigue viva. En una bajista, es el último máximo más bajo.</p>
      </div>

      <h2 id="directrices">Líneas de tendencia</h2>
      <p>Una <strong>línea de tendencia</strong> (o directriz) une los mínimos de una tendencia alcista, o los máximos de una bajista. Sirve para ver la pendiente de un vistazo y para anticipar dónde podría frenarse el próximo retroceso.</p>
      <figure class="figura vidrio">
        <svg class="velas velas--ancho" data-alto="220" data-lineas="4:52.5:9:57:alza:Directriz alcista" data-marcas="14:l:3.er toque:alza" data-velas="{v(DIRECTRIZ)}"></svg>
        <figcaption>Con dos mínimos se traza la línea; el tercer toque la confirma. Ahí el precio vuelve a encontrar compradores.</figcaption>
      </figure>
      <ul>
        <li><strong>Dos puntos la trazan, el tercero la confirma.</strong> Hasta el tercer toque es solo una hipótesis.</li>
        <li><strong>Únela por mechas o por cuerpos, pero sin cortar velas.</strong> Si tienes que atravesar cuerpos para que calce, no es una buena línea.</li>
        <li><strong>Romper la línea no es cambiar de tendencia.</strong> Es una advertencia: el precio pierde fuerza. El cambio lo confirma la estructura.</li>
      </ul>

      <h2 id="temporalidades">La tendencia depende de la temporalidad</h2>
      <p>El mismo activo puede estar alcista en el gráfico diario y bajista en el de 15 minutos, al mismo tiempo. No hay contradicción: el retroceso de una tendencia grande es una tendencia pequeña en sentido contrario.</p>
      <ul>
        <li><strong>Define la tendencia en la temporalidad mayor</strong> (diario o 4 horas). Esa es la corriente principal.</li>
        <li><strong>Busca tu entrada en la temporalidad menor,</strong> a favor de esa corriente.</li>
        <li>Si las dos van en la misma dirección, tienes viento a favor. Si se contradicen, la operación es más difícil o conviene esperar.</li>
      </ul>

      <h2 id="cambio">Cuándo cambia la tendencia</h2>
      <p>Las tendencias no terminan de golpe. Casi siempre avisan con una secuencia que se repite:</p>
      <ol>
        <li><strong>El precio no logra un máximo nuevo</strong> (aparece un Máx ↓). Primera señal de cansancio.</li>
        <li><strong>Rompe el último mínimo más alto.</strong> Es el <strong>quiebre de estructura</strong>: la tendencia alcista ya no cumple su definición.</li>
        <li><strong>Vuelve a probar la zona rota desde abajo y es rechazado.</strong> El antiguo piso se volvió techo, igual que en el cambio de rol del nivel 01.</li>
      </ol>
      <figure class="figura vidrio">
        <svg class="velas velas--ancho" data-alto="230" data-resalte="4" data-zonas="55.6:56.4:Último Mín ↑:rol" data-marcas="{M_QUI}" data-velas="{v(QUIEBRE)}"></svg>
        <figcaption>El precio deja un máximo más bajo, rompe el último mínimo más alto y, tras probarlo desde abajo, empieza a bajar en escalones.</figcaption>
      </figure>
      <div class="clave vidrio">
        <p><strong>Regla práctica:</strong> un retroceso no es un cambio de tendencia. Mientras el precio respete el último mínimo más alto, la tendencia alcista sigue en pie, aunque baje varias velas seguidas.</p>
      </div>

      <h2 id="como-usarla">Cómo usarla al operar</h2>
      <ul>
        <li><strong>Opera a favor:</strong> en tendencia alcista busca compras; en bajista, ventas. Es la decisión que más mejora tus probabilidades.</li>
        <li><strong>Entra en los retrocesos, no en los extremos:</strong> compra cuando el precio vuelve hacia un soporte, una línea de tendencia o el último mínimo más alto, no después de una subida vertical.</li>
        <li><strong>Usa la estructura para el stop loss:</strong> en una compra, debajo del último mínimo más alto. Si el precio lo pierde, la tendencia que justificaba tu operación ya no existe.</li>
        <li><strong>Confirma con una vela:</strong> en el nivel 03 vas a ver qué velas muestran que el retroceso terminó.</li>
      </ul>

      <h2 id="errores">Errores comunes</h2>
      <p>En cada ejemplo, a la izquierda el error y a la derecha cómo hacerlo bien.</p>
      <div class="casos">
        {errores}
      </div>

      <h2 id="resumen">Resumen</h2>
      <ul>
        <li>La tendencia es la dirección general: alcista, bajista o lateral.</li>
        <li>Se lee con la estructura: máximos y mínimos más altos (alcista) o más bajos (bajista).</li>
        <li>El último mínimo más alto es la línea que la tendencia alcista no debe perder.</li>
        <li>Define la tendencia en la temporalidad mayor y entra a su favor, en los retrocesos.</li>
        <li>Un retroceso no es un cambio: espera el quiebre de estructura y su confirmación.</li>
      </ul>

      <h2 id="preguntas">Preguntas frecuentes</h2>
      <div class="preguntas">
        <details class="vidrio"><summary>¿Cómo sé si un máximo o mínimo «cuenta»?</summary><p>Cuenta cuando el precio se alejó de él con claridad: varias velas en sentido contrario. Si dudas, mira una temporalidad mayor: los puntos importantes se ven a simple vista.</p></details>
        <details class="vidrio"><summary>¿Qué hago si el mercado está lateral?</summary><p>Dos opciones: operar el rango (comprar cerca del soporte y vender cerca de la resistencia, como en el nivel 01) o esperar a que rompa y forme una tendencia. Lo que no conviene es aplicar reglas de tendencia a un mercado sin dirección.</p></details>
        <details class="vidrio"><summary>¿Las líneas de tendencia o la estructura?</summary><p>La estructura manda. La línea de tendencia es una ayuda visual y se rompe a menudo sin que la tendencia cambie; el quiebre del último mínimo más alto, en cambio, sí cambia la definición.</p></details>
      </div>
'''

s = base
s = cambiar(s, r"<title>.*?</title>", "<title>Tendencia y estructura: guía completa — Bravo Trading</title>", True)
s = cambiar(s, r'<meta name="description" content=".*?">',
            '<meta name="description" content="Aprende a identificar la tendencia con la estructura de máximos y mínimos, a trazar líneas de tendencia y a reconocer cuándo una tendencia cambia.">', True)
s = cambiar(s, "Soportes y resistencias</p>", "Tendencia y estructura</p>")
s = cambiar(s, r'<svg class="insignia insignia--grande".*?</svg>',
            '<svg class="insignia insignia--grande" viewBox="0 0 64 64" aria-hidden="true"><use href="#escudo" fill="url(#g-violeta)"/><g stroke="#fff" stroke-width="3" fill="none"><polyline points="17,44 27,34 33,39 46,24"/><polyline points="38,24 46,24 46,32"/></g></svg>', True)
s = cambiar(s, "// Nivel 01 · Principiante", "// Nivel 02 · Principiante")
s = cambiar(s, r"<h1>.*?</h1>", '<h1>Tendencia y estructura: <span class="degradado">hacia dónde va el mercado</span></h1>', True)
s = cambiar(s, r'<p class="hero__bajada">.*?</p>',
            '<p class="hero__bajada">Ya sabes dónde reacciona el precio. Ahora la pregunta es hacia dónde va. Esta guía te enseña a leer la tendencia con sus máximos y mínimos, y a darte cuenta cuando cambia.</p>', True)
s = cambiar(s, r'<div class="guia-meta">.*?</div>',
            '<div class="guia-meta"><span class="vidrio">12 min de lectura</span><span class="vidrio">11 gráficos animados</span><span class="vidrio">Gratis</span></div>', True)
s = cambiar(s, r'(<nav class="indice[^>]*>.*?)<ol>.*?</ol>', None, True) if False else s
s = cambiar(s, r"<ol>\s*<li><a href=\"#que-es\">.*?</ol>", """<ol>
        <li><a href="#que-es">Qué es una tendencia</a></li>
        <li><a href="#estructura">Leer la estructura</a></li>
        <li><a href="#directrices">Líneas de tendencia</a></li>
        <li><a href="#temporalidades">Según la temporalidad</a></li>
        <li><a href="#cambio">Cuándo cambia</a></li>
        <li><a href="#como-usarla">Cómo usarla</a></li>
        <li><a href="#errores">Errores comunes</a></li>
        <li><a href="#resumen">Resumen</a></li>
        <li><a href="#preguntas">Preguntas frecuentes</a></li>
      </ol>""", True)
a = s.index('<article class="articulo">') + len('<article class="articulo">')
b = s.index('      <div class="completado vidrio">')
s = s[:a] + articulo + s[b:]
s = cambiar(s, "<small>NIVEL 01 COMPLETADO</small>", "<small>NIVEL 02 COMPLETADO</small>")
s = cambiar(s, "<b>Ya sabes dónde reacciona el precio.</b>", "<b>Ya sabes leer hacia dónde va el mercado.</b>")
s = cambiar(s, r"Siguiente: <strong>.*?</strong> \(próximamente\)\. Suscríbete y te aviso cuando salga\.",
            'Siguiente: <a href="velas-japonesas.html"><strong>Nivel 03 · Velas japonesas →</strong></a>', True)
(raiz / "guias/tendencia-y-estructura.html").write_text(s, encoding="utf-8")

# guía 01: el siguiente nivel ya existe
p1 = raiz / "guias/soportes-y-resistencias.html"
s1 = p1.read_text(encoding="utf-8")
s1 = cambiar(s1, r"Siguiente: <strong>Nivel 02 · Tendencia y estructura</strong> \(próximamente\)\. Suscríbete y te aviso cuando salga\.",
             'Siguiente: <a href="tendencia-y-estructura.html"><strong>Nivel 02 · Tendencia y estructura →</strong></a>', True)
p1.write_text(s1, encoding="utf-8")

# portada: el nivel 02 pasa a disponible
pi = raiz / "index.html"
si = pi.read_text(encoding="utf-8")
viejo = re.search(r'<div class="nivel nivel--bloqueado vidrio revelar retraso-1" style="--tinte:rgba\(139,92,246,.22\)">\s*<div class="nivel__cab">\s*<div><span class="nivel__num">NIVEL 02.*?</div>\s*</div>\s*(?=<a class="nivel)', si, re.S)
assert viejo
bloque = viejo.group(0)
nuevo = (bloque.replace('<div class="nivel nivel--bloqueado vidrio revelar retraso-1"', '<a class="nivel vidrio revelar retraso-1" href="guias/tendencia-y-estructura.html"', 1)
         .replace("NIVEL 02 · EN PREPARACIÓN", "NIVEL 02 · DISPONIBLE")
         .replace("<span>🔒 En preparación</span><span>pronto</span>", "<span>Leer guía →</span><span>3 tendencias</span>")
         .replace('<i style="--p:15%"></i>', '<i style="--p:100%"></i>'))
nuevo = nuevo.rstrip()
assert nuevo.endswith("</div>")
nuevo = nuevo[: -len("</div>")] + "</a>\n        "
si = si.replace(bloque, nuevo, 1)
pi.write_text(si, encoding="utf-8")

if "--prueba" in sys.argv:
    prueba = s.replace('class="revelar', 'class="visible revelar').replace('href="../', 'href="').replace('src="../', 'src="')
    (raiz / "_prueba.html").write_text(prueba, encoding="utf-8")
print("ok")
