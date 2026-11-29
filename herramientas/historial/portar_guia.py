import re, pathlib
raiz = pathlib.Path(__file__).resolve().parents[2]
guia = (raiz / "guias/velas-japonesas.html").read_text(encoding="utf-8")
portada = (raiz / "index.html").read_text(encoding="utf-8")

cuerpo = guia[guia.index('<article class="articulo">') + len('<article class="articulo">'):guia.index('</article>')]
# quitar el cierre "Siguiente guía" (lo reemplaza la tarjeta de nivel completado)
cuerpo = re.sub(r'\s*<p class="suave" style="margin-top:32px">Siguiente guía.*?</p>', '', cuerpo, flags=re.S)
cuerpo = cuerpo.replace('<div class="clave">', '<div class="clave vidrio">')
cuerpo = cuerpo.replace('<div class="patron">', '<div class="patron vidrio">')
cuerpo = cuerpo.replace('<figure class="figura">', '<figure class="figura vidrio">')

defs = portada[portada.index('<!-- Piezas gráficas'):portada.index('</svg>', portada.index('<!-- Piezas gráficas')) + 6]
aviso = re.search(r'<p class="aviso vidrio">.*?</p>', portada, re.S).group(0)
logo = re.search(r'<a class="marca" href="index.html">\s*(<svg.*?</svg>)', portada, re.S).group(1)

indice = guia[guia.index('<ol>'):guia.index('</ol>') + 5]

html = f'''<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Velas japonesas: guía completa — Bravo Trading</title>
  <meta name="description" content="Aprende a leer velas japonesas: anatomía, cómo interpretar cuerpos y mechas, y los patrones más usados (doji, martillo, envolventes, estrellas).">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wght@0,600;0,700;0,800;1,700;1,800&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../assets/v2.css">
  <link rel="icon" href="../assets/logo.svg" type="image/svg+xml">
</head>
<body>

<div class="aurora" aria-hidden="true"><span></span><span></span><span></span></div>
<div class="lectura-barra" aria-hidden="true"><i id="lectura"></i></div>

{defs}

<header class="nav">
  <div class="contenedor">
    <div class="nav__barra vidrio">
      <a class="marca" href="../index.html">
        {logo}
        Bravo <em>Trading</em>
      </a>
      <nav class="nav__enlaces">
        <a href="../index.html#intermercado">Intermercado</a>
        <a href="../index.html#niveles">Guías</a>
        <a href="../index.html#sobre-mi">Sobre mí</a>
        <a class="boton boton--naranja" href="#suscribete">Suscríbete gratis</a>
      </nav>
    </div>
  </div>
</header>

<main>
  <section class="guia-cab">
    <div class="contenedor">
      <p class="miga"><a href="../index.html">Inicio</a> / <a href="../index.html#niveles">Guías</a> / Velas japonesas</p>
      <div class="guia-cab__fila">
        <svg class="insignia insignia--grande" viewBox="0 0 64 64" aria-hidden="true"><use href="#escudo" fill="url(#g-naranja)"/><g fill="#fff" stroke="#fff" stroke-width="2.5"><line x1="25" y1="18" x2="25" y2="46"/><rect x="20.5" y="25" width="9" height="14" rx="1.5" stroke="none"/><line x1="40" y1="14" x2="40" y2="40"/><rect x="35.5" y="19" width="9" height="13" rx="1.5" stroke="none"/></g></svg>
        <div>
          <span class="sobretitulo">// Nivel 01 · Principiante</span>
          <h1>Velas japonesas: <span class="degradado">aprende a leer el precio</span></h1>
        </div>
      </div>
      <p class="hero__bajada">Cada vela cuenta una pequeña historia de quién ganó la pelea entre compradores y vendedores. Cuando aprendes a leerla, el gráfico deja de ser un dibujo y empieza a hablarte.</p>
      <div class="guia-meta"><span class="vidrio">12 min de lectura</span><span class="vidrio">8 patrones con ejemplo</span><span class="vidrio">Gratis</span></div>
    </div>
  </section>

  <div class="contenedor guia">
    <aside class="indice vidrio">
      <strong>En esta guía</strong>
      {indice}
    </aside>

    <article class="articulo">{cuerpo}
      <div class="completado vidrio">
        <svg class="insignia" viewBox="0 0 64 64" aria-hidden="true"><use href="#escudo" fill="url(#g-oro)"/><path d="M21 33 L29 41 L44 24" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>
        <div>
          <small>NIVEL 01 COMPLETADO</small>
          <b>Ya sabes leer una vela.</b>
          <span class="suave">Siguiente: <strong>Nivel 02 · Soportes y resistencias</strong> (próximamente). Suscríbete y te aviso cuando salga.</span>
        </div>
      </div>
    </article>
  </div>

  <section class="seccion" id="suscribete">
    <div class="contenedor">
      <div class="suscribete vidrio">
        <span class="sobretitulo">// Llévate esta guía</span>
        <h2>Descarga la guía <span class="degradado">en PDF</span></h2>
        <p>Déjame tu correo y te mando esta guía en PDF, más un aviso cada vez que desbloquee un nivel nuevo.</p>
        <form class="formulario vidrio" data-maqueta>
          <input type="email" name="correo" placeholder="tu@correo.com" required aria-label="Tu correo">
          <button class="boton boton--naranja" type="submit">Enviarme el PDF</button>
        </form>
        <p class="formulario__ok">✓ (Maqueta) Aquí se enviaría el PDF.</p>
        <p class="formulario__nota">Tus datos no se comparten con nadie.</p>
      </div>
    </div>
  </section>
</main>

<footer class="pie">
  <div class="contenedor">
    <div class="pie__fila">
      <span class="marca">Bravo <em>Trading</em></span>
      <div class="pie__enlaces"><a href="../index.html#niveles">Guías</a><a href="../index.html#sobre-mi">Sobre mí</a><a href="mailto:contacto@bravotrading.cl">Contacto</a></div>
    </div>
    {aviso}
    <p style="margin-top:18px">© 2026 Bravo Trading</p>
  </div>
</footer>

<script src="../assets/velas.js"></script>
<script src="../assets/v2.js"></script>
</body>
</html>
'''
(raiz / "guias/velas-japonesas.html").write_text(html, encoding="utf-8")
print("ok", len(html))
