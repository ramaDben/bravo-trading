import re, pathlib, sys
raiz = pathlib.Path(__file__).resolve().parents[2]
p = raiz / "guias/soportes-y-resistencias.html"
s = p.read_text(encoding="utf-8")

V = ("60,61,55,56; 56,57,51,52; 52,57,51.2,56; 56,57,52,53; 53,54,50.4,51; "
     "51,52.6,46,52.2; 52.2,57,52,56.5; 56.5,60,55.5,59.5; 59.5,63,58.5,62")
nuevo = f'''<div class="caso-error vidrio">
          <h3>Operar la ruptura antes del cierre</h3>
          <div class="comparar">
            <div class="lado lado--mal">
              <span class="lado__tag">✕ Así no</span>
              <svg class="velas" data-alto="220" data-zonas="49.5:51:Soporte:sop" data-orden="venta:5:0.22:53" data-velas="{V}"></svg>
              <p>A mitad de vela parece que el soporte se rompió y vendes, con el stop loss sobre la zona. Pero la vela se da vuelta antes de cerrar y <strong>toca tu stop</strong>.</p>
            </div>
            <div class="lado lado--bien">
              <span class="lado__tag">✓ Así sí</span>
              <svg class="velas" data-alto="220" data-zonas="49.5:51:Soporte:sop" data-orden="compra:5:1:45.4:61" data-velas="{V}"></svg>
              <p>Esperas el cierre: la vela volvió sobre el soporte, era una <strong>falsa ruptura</strong>. Compras con el stop bajo la mecha y el precio llega a tu objetivo <strong>sin tocar el stop</strong>.</p>
            </div>
          </div>
        </div>'''
s, n = re.subn(r'<div class="caso-error vidrio">\s*<h3>Operar la ruptura antes del cierre</h3>.*?</div>\s*</div>\s*</div>\s*</div>',
               nuevo, s, count=1, flags=re.S)
assert n == 1
p.write_text(s, encoding="utf-8")
if "--prueba" in sys.argv:
    prueba = s.replace('class="revelar', 'class="visible revelar').replace('href="../', 'href="').replace('src="../', 'src="')
    (raiz / "_prueba.html").write_text(prueba, encoding="utf-8")
print("ok")
