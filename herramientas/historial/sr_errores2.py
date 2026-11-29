import re, pathlib
raiz = pathlib.Path(__file__).resolve().parents[2]
p = raiz / "guias/soportes-y-resistencias.html"
s = p.read_text(encoding="utf-8")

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

V1 = "58,59,53,54; 54,55,49.4,51; 51,56,50.5,55; 55,57,52,53; 53,54,50.6,51.2; 51.2,52,49,51.5; 51.5,57,51,56; 56,60,55,59"
V2 = "60,62,57,61; 61,66,60,65; 65,67.5,63,64; 64,65,58,59; 59,60,53,54; 54,55,50.2,53; 53,58,52,57; 57,63,56,62; 62,67.2,61,63; 63,64,56,57; 57,58,50.5,52; 52,57,51,56"
V4 = "60,61,55,56; 56,57,51,52; 52,57,51.2,56; 56,57,52,53; 53,54,50.4,51"

casos = [
    caso("Trazar líneas exactas",
         (f'<svg class="velas" data-zonas="50:50.15:Línea en 50:sop" data-velas="{V1}"></svg>',
          "Las mechas atraviesan la línea en cada toque. Parece que el nivel «falló» y te hace dudar o salir antes de tiempo."),
         (f'<svg class="velas" data-zonas="49:51:Zona de soporte:sop" data-velas="{V1}"></svg>',
          "Trazado como zona, los tres toques quedan dentro: el nivel funcionó todo el tiempo.")),
    caso("Llenar el gráfico de niveles",
         (f'<svg class="velas" data-zonas="52:52.4::res; 54.2:54.6::sop; 56:56.4::res; 58.4:58.8::sop; 60.6:61::res; 62.8:63.2::sop; 65:65.4::res" data-velas="{V2}"></svg>',
          "Con siete líneas, el precio siempre está «en un nivel». No sabes cuál importa ni dónde actuar."),
         (f'<svg class="velas" data-zonas="66:68:Resistencia:res; 49:51:Soporte:sop" data-velas="{V2}"></svg>',
          "Dos zonas claras, donde el precio reaccionó con fuerza. Ahora sabes dónde mirar.")),
    '''<div class="caso-error vidrio">
          <h3>Creer que un nivel aguanta para siempre</h3>
          <svg class="velas velas--ancho" data-alto="190" data-resalte="2" data-zonas="49:51:Soporte:sop" data-velas="62,63,57,58; 58,59,50.5,52; 52,60,51.5,59; 59,61,55,56; 56,57,50.4,51.5; 51.5,56,51,55; 55,56,51,51.8; 51.8,54,50.3,53; 53,54,50,50.8; 50.8,51,45,45.8; 45.8,48,44,47"></svg>
          <p>Cada rebote es más débil que el anterior, porque quedan menos compradores esperando. Al cuarto toque, el soporte cede.</p>
        </div>''',
    caso("Operar la ruptura antes del cierre",
         (f'<svg class="velas" data-resalte="1" data-zonas="49.5:51:Soporte:sop" data-velas="{V4}; 51,51.3,46,46.6"></svg>',
          "Vendes a mitad de vela porque parece que el soporte se rompió…"),
         (f'<svg class="velas" data-resalte="2" data-zonas="49.5:51:Soporte:sop" data-velas="{V4}; 51,51.3,46,52.2; 52.2,57,52,56.5"></svg>',
          "…pero si esperas el cierre, ves que la vela volvió arriba: era una falsa ruptura.")),
]

nuevo = ('<h2 id="errores">Errores comunes</h2>\n'
         '      <p>En cada ejemplo, a la izquierda el error y a la derecha cómo hacerlo bien.</p>\n'
         '      <div class="casos">\n        ' + "\n        ".join(casos) + '\n      </div>\n\n      ')
s, n = re.subn(r'<h2 id="errores">Errores comunes</h2>.*?(?=<h2 id="resumen">)', nuevo, s, count=1, flags=re.S)
assert n == 1
p.write_text(s, encoding="utf-8")

# vista de prueba (sin animación de aparición) para la captura
prueba = s.replace('class="revelar', 'class="visible revelar')
(raiz / "_prueba.html").write_text(prueba.replace('href="../', 'href="').replace('src="../', 'src="'), encoding="utf-8")
print("ok")
