import re, pathlib
raiz = pathlib.Path(__file__).resolve().parents[2]
p = raiz / "index.html"
s = p.read_text(encoding="utf-8")

ins = {
 "sr": '<svg class="insignia" viewBox="0 0 64 64"><use href="#escudo" fill="url(#g-turquesa)"/><g stroke="#fff" stroke-width="3" fill="none"><line x1="18" y1="22" x2="46" y2="22"/><line x1="18" y1="42" x2="46" y2="42"/><polyline points="18,40 25,26 31,38 38,24 46,32"/></g></svg>',
 "te": '<svg class="insignia" viewBox="0 0 64 64"><use href="#escudo" fill="url(#g-violeta)"/><g stroke="#fff" stroke-width="3" fill="none"><polyline points="17,44 27,34 33,39 46,24"/><polyline points="38,24 46,24 46,32"/></g></svg>',
 "ve": '<svg class="insignia" viewBox="0 0 64 64"><use href="#escudo" fill="url(#g-naranja)"/><g fill="#fff" stroke="#fff" stroke-width="2.5"><line x1="25" y1="18" x2="25" y2="46"/><rect x="21" y="25" width="8" height="13" rx="1.5" stroke="none"/><line x1="39" y1="14" x2="39" y2="40"/><rect x="35" y="19" width="8" height="14" rx="1.5" stroke="none"/></g></svg>',
 "in": '<svg class="insignia" viewBox="0 0 64 64"><use href="#escudo" fill="url(#g-oro)"/><path d="M16 34 C21 20 26 20 31 32 S41 44 48 28" stroke="#fff" stroke-width="3" fill="none"/></svg>',
 "im": '<svg class="insignia" viewBox="0 0 64 64"><use href="#escudo" fill="url(#g-violeta)"/><g stroke="#fff" stroke-width="2.5" fill="#fff"><line x1="32" y1="20" x2="20" y2="38"/><line x1="32" y1="20" x2="44" y2="38"/><line x1="20" y1="38" x2="44" y2="38"/><circle cx="32" cy="20" r="4.5"/><circle cx="20" cy="38" r="4.5"/><circle cx="44" cy="38" r="4.5"/></g></svg>',
 "ri": '<svg class="insignia" viewBox="0 0 64 64"><use href="#escudo" fill="url(#g-naranja)"/><g stroke="#fff" stroke-width="3" fill="none"><circle cx="32" cy="31" r="12"/><circle cx="32" cy="31" r="5"/><line x1="32" y1="14" x2="32" y2="20"/><line x1="32" y1="42" x2="32" y2="48"/></g></svg>',
}
# (clave, título, texto, tinte, enlace o None, pie izquierdo, pie derecho, %)
niveles = [
 ("sr", "Soportes y resistencias", "Dónde reacciona el precio y por qué. Cómo trazar niveles que sirvan de verdad.", "rgba(45,212,191,.22)", "guias/soportes-y-resistencias.html", "Empieza aquí →", "5 claves", "100%"),
 ("te", "Tendencia y estructura", "Máximos, mínimos y quiebres de estructura: saber hacia dónde va el mercado antes de entrar.", "rgba(139,92,246,.22)", None, "", "", "15%"),
 ("ve", "Velas japonesas", "Qué dice cada vela, cómo leer cuerpos y mechas, y los 8 patrones que más se repiten.", "rgba(255,122,26,.25)", "guias/velas-japonesas.html", "Leer guía →", "8 patrones", "100%"),
 ("in", "Indicadores técnicos", "Medias móviles, RSI, MACD y Bollinger: para qué sirve cada uno y cuándo engaña.", "rgba(245,192,68,.2)", None, "", "", "10%"),
 ("im", "Intermercado", "Leer el oro, el dólar, las tasas y los índices como un solo sistema.", "rgba(139,92,246,.22)", None, "", "", "5%"),
 ("ri", "Gestión de riesgo", "El nivel final: stop loss, tamaño de posición y riesgo/beneficio. Lo que separa al que dura del que quema la cuenta.", "rgba(255,122,26,.2)", None, "", "", "5%"),
]
retrasos = ["", " retraso-1", " retraso-2"]
tarjetas = []
for i, (k, t, txt, tinte, href, izq, der, pct) in enumerate(niveles):
    n = f"{i+1:02d}"
    r = retrasos[i % 3]
    if href:
        tarjetas.append(f'''        <a class="nivel vidrio revelar{r}" href="{href}" style="--tinte:{tinte}">
          <div class="nivel__cab">
            <div><span class="nivel__num">NIVEL {n} · DISPONIBLE</span><h3>{t}</h3></div>
            {ins[k]}
          </div>
          <p>{txt}</p>
          <div class="progreso"><div class="progreso__fila"><span>{izq}</span><span>{der}</span></div><div class="progreso__barra"><i style="--p:{pct}"></i></div></div>
        </a>''')
    else:
        tarjetas.append(f'''        <div class="nivel nivel--bloqueado vidrio revelar{r}" style="--tinte:{tinte}">
          <div class="nivel__cab">
            <div><span class="nivel__num">NIVEL {n} · EN PREPARACIÓN</span><h3>{t}</h3></div>
            {ins[k]}
          </div>
          <p>{txt}</p>
          <div class="progreso"><div class="progreso__fila"><span>🔒 En preparación</span><span>pronto</span></div><div class="progreso__barra"><i style="--p:{pct}"></i></div></div>
        </div>''')

a = s.index('      <div class="niveles">')
b = s.index('  <!-- SOBRE MÍ -->')
nuevo = '      <div class="niveles">\n' + "\n".join(tarjetas) + '\n      </div>\n    </div>\n  </section>\n\n'
s = s[:a] + nuevo + s[b:]
s = s.replace('<p>Cada guía es un nivel. Desbloquea el siguiente cuando domines el anterior.</p>',
              '<p>Cada guía es un nivel y se apoya en la anterior. Síguelas en orden: primero dónde reacciona el precio, al final cómo proteger tu cuenta.</p>')
s = s.replace('href="guias/velas-japonesas.html">Empieza en el nivel 1 →', 'href="guias/soportes-y-resistencias.html">Empieza en el nivel 1 →')
s = s.replace('<span>Nivel 01</span></div>', '<span>Nivel 03</span></div>')
s = s.replace('<h2>Desbloquea cada nivel <span class="degradado">en tu correo</span></h2>', '<h2>Cada nivel nuevo, <span class="degradado">en tu correo</span></h2>')
p.write_text(s, encoding="utf-8")

g = raiz / "guias/velas-japonesas.html"
s = g.read_text(encoding="utf-8")
s = s.replace('// Nivel 01 · Principiante', '// Nivel 03 · Principiante')
s = s.replace('<small>NIVEL 01 COMPLETADO</small>', '<small>NIVEL 03 COMPLETADO</small>')
s = s.replace('Siguiente: <strong>Nivel 02 · Soportes y resistencias</strong> (próximamente).', 'Siguiente: <strong>Nivel 04 · Indicadores técnicos</strong> (próximamente).')
s = s.replace('<p>Los soportes, resistencias y tendencias se explican en las próximas guías de la serie. Juntos con las velas, son la base de todo el análisis técnico.</p>',
              '<p>Los soportes y resistencias (nivel 01) y la tendencia (nivel 02) son justamente ese contexto. Junto con las velas, son la base de todo el análisis técnico.</p>')
g.write_text(s, encoding="utf-8")
print("ok")
