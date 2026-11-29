import re, pathlib
raiz = pathlib.Path(__file__).resolve().parents[2]
p = raiz / "guias/soportes-y-resistencias.html"
s = p.read_text(encoding="utf-8")

viejo = "Precios como 2.000 o 2.500 dólares en el oro"
assert viejo in s
s = s.replace(viejo, "Precios como 3.000 o 3.500 dólares en el oro")

def alternar():
    return ('<div class="alternar" role="group" aria-label="Comparar">'
            '<button type="button" data-ver="mal" aria-pressed="true">✕ Así no</button>'
            '<button type="button" data-ver="bien" aria-pressed="false">✓ Así sí</button></div>')

nuevo = f'''<h2 id="errores">Errores comunes</h2>
      <p>Toca <strong>«Así no»</strong> y <strong>«Así sí»</strong> en cada ejemplo para comparar.</p>
      <div class="casos">
        <div class="caso-error vidrio">
          <h3>Trazar líneas exactas</h3>
          {alternar()}
          <div data-caso="mal">
            <svg class="velas" data-zonas="50:50.15:Línea en 50:sop" data-velas="58,59,53,54; 54,55,49.4,51; 51,56,50.5,55; 55,57,52,53; 53,54,50.6,51.2; 51.2,52,49,51.5; 51.5,57,51,56; 56,60,55,59"></svg>
            <p>Las mechas atraviesan la línea en cada toque. Parece que el nivel «falló», y te saca de la operación o te hace dudar.</p>
          </div>
          <div data-caso="bien" hidden>
            <svg class="velas" data-zonas="49:51:Zona de soporte:sop" data-velas="58,59,53,54; 54,55,49.4,51; 51,56,50.5,55; 55,57,52,53; 53,54,50.6,51.2; 51.2,52,49,51.5; 51.5,57,51,56; 56,60,55,59"></svg>
            <p>Trazado como zona, los tres toques quedan dentro: el nivel funcionó todo el tiempo.</p>
          </div>
        </div>
        <div class="caso-error vidrio">
          <h3>Llenar el gráfico de niveles</h3>
          {alternar()}
          <div data-caso="mal">
            <svg class="velas" data-zonas="52:52.4::res; 54.2:54.6::sop; 56:56.4::res; 58.4:58.8::sop; 60.6:61::res; 62.8:63.2::sop; 65:65.4::res" data-velas="60,62,57,61; 61,66,60,65; 65,67.5,63,64; 64,65,58,59; 59,60,53,54; 54,55,50.2,53; 53,58,52,57; 57,63,56,62; 62,67.2,61,63; 63,64,56,57; 57,58,50.5,52; 52,57,51,56"></svg>
            <p>Con siete líneas, el precio siempre está «en un nivel». No sabes cuál importa ni dónde actuar.</p>
          </div>
          <div data-caso="bien" hidden>
            <svg class="velas" data-zonas="66:68:Resistencia:res; 49:51:Soporte:sop" data-velas="60,62,57,61; 61,66,60,65; 65,67.5,63,64; 64,65,58,59; 59,60,53,54; 54,55,50.2,53; 53,58,52,57; 57,63,56,62; 62,67.2,61,63; 63,64,56,57; 57,58,50.5,52; 52,57,51,56"></svg>
            <p>Dos zonas claras: donde el precio reaccionó con fuerza. Ahora sabes dónde mirar.</p>
          </div>
        </div>
        <div class="caso-error vidrio">
          <h3>Creer que un nivel aguanta para siempre</h3>
          <button type="button" class="repetir" data-repetir>↻ Ver de nuevo</button>
          <svg class="velas" data-resalte="2" data-zonas="49:51:Soporte:sop" data-velas="62,63,57,58; 58,59,50.5,52; 52,60,51.5,59; 59,61,55,56; 56,57,50.4,51.5; 51.5,56,51,55; 55,56,51,51.8; 51.8,54,50.3,53; 53,54,50,50.8; 50.8,51,45,45.8; 45.8,48,44,47"></svg>
          <p>Cada rebote es más débil que el anterior: quedan menos compradores esperando. Al cuarto toque, el soporte cede.</p>
        </div>
        <div class="caso-error vidrio">
          <h3>Operar la ruptura antes del cierre</h3>
          {alternar()}
          <div data-caso="mal">
            <svg class="velas" data-resalte="1" data-zonas="49.5:51:Soporte:sop" data-velas="60,61,55,56; 56,57,51,52; 52,57,51.2,56; 56,57,52,53; 53,54,50.4,51; 51,51.3,46,46.6"></svg>
            <p>A mitad de vela parece que el soporte se rompió. Si vendes aquí, entras justo en el peor momento…</p>
          </div>
          <div data-caso="bien" hidden>
            <svg class="velas" data-resalte="2" data-zonas="49.5:51:Soporte:sop" data-velas="60,61,55,56; 56,57,51,52; 52,57,51.2,56; 56,57,52,53; 53,54,50.4,51; 51,51.3,46,52.2; 52.2,57,52,56.5"></svg>
            <p>…porque la vela cerró de vuelta arriba: era una falsa ruptura. Esperar el cierre te evitó entrar en contra.</p>
          </div>
        </div>
      </div>
'''
s, n = re.subn(r'<h2 id="errores">Errores comunes</h2>\s*<ul class="errores">.*?</ul>\n', nuevo, s, count=1, flags=re.S)
assert n == 1
p.write_text(s, encoding="utf-8")
print("ok")
