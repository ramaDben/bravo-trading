import re, pathlib
raiz = pathlib.Path(__file__).resolve().parents[2]
base = (raiz / "guias/velas-japonesas.html").read_text(encoding="utf-8")
cuerpo = pathlib.Path(__file__).with_name("sr_articulo.html").read_text(encoding="utf-8")

def cambiar(s, viejo, nuevo, regex=False):
    n = re.subn(viejo, nuevo, s, count=1, flags=re.S) if regex else (s.replace(viejo, nuevo, 1), s.count(viejo))
    assert n[1] >= 1, viejo[:60]
    return n[0]

s = base
s = cambiar(s, r"<title>.*?</title>", "<title>Soportes y resistencias: guía completa — Bravo Trading</title>", True)
s = cambiar(s, r'<meta name="description" content=".*?">',
            '<meta name="description" content="Aprende a identificar soportes y resistencias: por qué funcionan, cómo trazarlos como zonas, el cambio de rol y cómo distinguir una ruptura real de una falsa.">', True)
s = cambiar(s, "Velas japonesas</p>", "Soportes y resistencias</p>")
s = cambiar(s, r'<svg class="insignia insignia--grande".*?</svg>',
            '<svg class="insignia insignia--grande" viewBox="0 0 64 64" aria-hidden="true"><use href="#escudo" fill="url(#g-turquesa)"/><g stroke="#fff" stroke-width="3" fill="none"><line x1="18" y1="22" x2="46" y2="22"/><line x1="18" y1="42" x2="46" y2="42"/><polyline points="18,40 25,26 31,38 38,24 46,32"/></g></svg>', True)
s = cambiar(s, "// Nivel 03 · Principiante", "// Nivel 01 · Principiante")
s = cambiar(s, r"<h1>.*?</h1>", '<h1>Soportes y resistencias: <span class="degradado">dónde reacciona el precio</span></h1>', True)
s = cambiar(s, r'<p class="hero__bajada">.*?</p>',
            '<p class="hero__bajada">Antes de cualquier indicador o patrón, hay una pregunta que lo ordena todo: ¿dónde están los pisos y los techos del mercado? Esta guía te enseña a encontrarlos y a usarlos.</p>', True)
s = cambiar(s, r'<div class="guia-meta">.*?</div>',
            '<div class="guia-meta"><span class="vidrio">10 min de lectura</span><span class="vidrio">4 gráficos animados</span><span class="vidrio">Gratis</span></div>', True)
s = cambiar(s, r"<ol>.*?</ol>", """<ol>
        <li><a href="#que-es">Qué son</a></li>
        <li><a href="#por-que">Por qué funcionan</a></li>
        <li><a href="#como-trazar">Cómo trazarlos</a></li>
        <li><a href="#cambio-de-rol">El cambio de rol</a></li>
        <li><a href="#rupturas">Rupturas reales y falsas</a></li>
        <li><a href="#como-usarlos">Cómo usarlos</a></li>
        <li><a href="#errores">Errores comunes</a></li>
        <li><a href="#resumen">Resumen</a></li>
        <li><a href="#preguntas">Preguntas frecuentes</a></li>
      </ol>""", True)
a = s.index('<article class="articulo">') + len('<article class="articulo">')
b = s.index('      <div class="completado vidrio">')
s = s[:a] + cuerpo + s[b:]
s = cambiar(s, "<small>NIVEL 03 COMPLETADO</small>", "<small>NIVEL 01 COMPLETADO</small>")
s = cambiar(s, "<b>Ya sabes leer una vela.</b>", "<b>Ya sabes dónde reacciona el precio.</b>")
s = cambiar(s, r"Siguiente: <strong>.*?</strong> \(próximamente\)\. Suscríbete y te aviso cuando salga\.",
            "Siguiente: <strong>Nivel 02 · Tendencia y estructura</strong> (próximamente). Suscríbete y te aviso cuando salga.", True)
s = cambiar(s, "Te mando esta guía en PDF", "te mando esta guía en PDF") if "Te mando esta guía en PDF" in s else s
(raiz / "guias/soportes-y-resistencias.html").write_text(s, encoding="utf-8")
print("ok")
