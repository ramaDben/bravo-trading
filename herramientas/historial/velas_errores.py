import re, pathlib, sys
raiz = pathlib.Path(__file__).resolve().parents[2]
p = raiz / "guias/velas-japonesas.html"
s = p.read_text(encoding="utf-8")

def v(lista):
    return "; ".join(",".join(f"{x:g}" for x in c) for c in lista)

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

def g(attrs, velas):
    return f'<svg class="velas" data-alto="220" {attrs} data-velas="{v(velas)}"></svg>'

# 1. operar la vela antes de que cierre
CTX1 = [(70,71,65,66),(66,67,61,62),(62,63,57,58),(58,59,54,55)]
NO1 = CTX1 + [(55,55.5,50.5,51,0),(51,51.5,46,47),(47,48,44,45)]
SI1 = CTX1 + [(55,56,50.5,55.8),(55.8,59,55,58.5),(58.5,62.5,58,62)]
Z1 = 'data-zonas="50:51.5:Soporte:sop"'

# 2. ver patrones en todas partes
Z2 = 'data-zonas="60.5:62:Resistencia:res; 49:50.5:Soporte:sop"'
NO2 = [(55,57,53,54),(54,56,52.5,55.5),(55.5,57,54,54.5),(54.5,55,53,53.5),(53.5,56.5,53,56.2),(56.2,56.5,53,53.5),(53.5,54,51.5,52)]
SI2 = [(62,63,58,58.5),(58.5,59,54,55),(55,56,51,52),(52,52.5,50,50.5),(50.5,55.5,50,55.2),(55.2,58,55,57.5),(57.5,61,57,60.5)]

# 3. el patrón contra la tendencia
ALZA = [(50,53,49,52.5),(52.5,56,52,55.5),(55.5,58,55,57.5),(57.5,58,54,54.5),(54.5,55,52.5,53.5),
        (53.5,58,53,57.5),(57.5,62,57,61.5),(61.5,63.5,61,62)]
NO3 = ALZA + [(62,65.5,61.8,62.3),(62.3,66.5,62,66),(66,69,65.5,68.5)]
SI3 = ALZA + [(62,62.5,58.5,59),(59,59.6,56.5,59.4),(59.4,63,59,62.5),(62.5,67,62,66.5)]

# 4. entrar sin stop loss
V4 = [(62,63,58,58.5),(58.5,59,55,55.5),(55.5,56,52,52.5),(52.5,53,49,52.6),(52.6,53,49.5,50),
      (50,50.5,46,46.5),(46.5,47,42,42.5),(42.5,43,38,38.5)]
Z4 = 'data-zonas="49:50.5:Soporte:sop"'

errores = "\n        ".join([
    caso("Operar la vela antes de que cierre",
         (g(f'{Z1} data-orden="compra:4:0.62:50"', NO1),
          "A mitad de vela parece un martillo sobre el soporte y compras. Pero la vela no había terminado: cierra abajo, como una vela bajista fuerte, y <strong>toca tu stop</strong>."),
         (g(f'{Z1} data-orden="compra:4:1:50:61.5"', SI1),
          "Esperas el cierre: ahora sí es un martillo, con el cierre arriba y la mecha larga abajo. Compras y el precio llega al <strong>objetivo</strong>.")),
    caso("Ver patrones en todas partes",
         (g(f'{Z2} data-marcas="4:h:Envolvente:neutra" data-orden="compra:4:1:52.6"', NO2),
          "Una envolvente alcista, pero en medio de la nada: lejos del soporte y de la resistencia. No hay motivo para que el precio gire ahí, y <strong>toca tu stop</strong>."),
         (g(f'{Z2} data-marcas="4:h:Envolvente:alza" data-orden="compra:4:1:49.4:60.5"', SI2),
          "La misma envolvente, pero sobre el soporte y después de una caída. Compras con el objetivo en la resistencia y lo <strong>alcanzas</strong>.")),
    caso("Operar el patrón contra la tendencia",
         (g('data-marcas="8:l:Estrella fugaz:baja" data-orden="venta:8:1:66"', NO3),
          "Ves una estrella fugaz y vendes, pero la tendencia es claramente alcista (nivel 02). Una sola vela no la da vuelta: el precio sigue subiendo y <strong>toca tu stop</strong>."),
         (g('data-marcas="9:l:Martillo:alza" data-orden="compra:9:1:56:66"', SI3),
          "Usas las velas a favor de la tendencia: esperas un retroceso y compras con el martillo que lo termina. El precio llega al <strong>objetivo</strong>.")),
    caso("Entrar sin stop loss",
         (g(f'{Z4} data-marcas="3:l:Martillo:neutra" data-orden="compra:3:1:::-Sin stop, la pérdida sigue creciendo"', V4),
          "El martillo falla y el soporte se rompe. Sin stop loss, cada vela te cuesta más y la pregunta pasa a ser «¿cuándo salgo?», justo cuando peor decides."),
         (g(f'{Z4} data-marcas="3:l:Martillo:neutra" data-orden="compra:3:1:48.5::+Stop tocado, pérdida pequeña"', V4),
          "El mismo martillo falla igual, pero tu stop bajo la mecha te saca con una <strong>pérdida pequeña y decidida de antemano</strong>. Ningún patrón acierta siempre.")),
])

nuevo = ('<h2 id="errores">Errores comunes</h2>\n'
         '      <p>En cada ejemplo, a la izquierda el error y a la derecha cómo hacerlo bien.</p>\n'
         '      <div class="casos">\n        ' + errores + '\n      </div>\n\n      ')
s, n = re.subn(r'<h2 id="errores">Errores comunes</h2>.*?(?=<h2 id="resumen">)', lambda m: nuevo, s, count=1, flags=re.S)
assert n == 1

# la temporalidad sale de los errores y pasa a las preguntas de contexto
viejo = '<li><strong>¿Hay confirmación?</strong>'
assert viejo in s
s = s.replace(viejo, '<li><strong>¿En qué temporalidad?</strong> Un patrón en el gráfico diario pesa mucho más que uno en el de 1 minuto.</li>\n        ' + viejo, 1)
s = s.replace("hazte tres preguntas", "hazte cuatro preguntas", 1)

p.write_text(s, encoding="utf-8")
if "--prueba" in sys.argv:
    prueba = s.replace('class="revelar', 'class="visible revelar').replace('href="../', 'href="').replace('src="../', 'src="')
    (raiz / "_prueba.html").write_text(prueba, encoding="utf-8")
print("ok")
