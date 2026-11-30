"""Genera la tarjeta «Antes de operar» en PDF (media hoja, A5 apaisado), la que recibe quien se suscribe.

Uso:
    python herramientas/tarjeta.py            # HTML + PDF en assets/pdf/
    python herramientas/tarjeta.py --solo-html

Son las mismas 7 preguntas y escalones de riesgo de antes-de-operar.html: si cambian ahí, se
ajustan aquí y se vuelve a correr. El PDF se imprime con Chrome sin ventana (--headless --print-to-pdf).
"""
import argparse
import html
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "assets" / "pdf" / "tarjeta-antes-de-operar.pdf"
TEMPORAL = RAIZ / "herramientas" / "tarjeta"
ENLACE = "bravotrading.me/antes-de-operar.html"

PREGUNTAS = [
    ("01", "¿El precio está en una <b>zona</b> que marqué en la temporalidad mayor?", "Un soporte o una resistencia marcados en el diario o en 4 horas, donde el precio ya reaccionó antes.", "Soportes y resistencias"),
    ("02", "¿Voy <b>a favor de la tendencia</b>?", "Compra si hace máximos y mínimos más altos; venta si los hace más bajos. Si está lateral, cuenta como no.", "Tendencia y estructura"),
    ("03", "¿Cerró una <b>vela que confirma</b> la entrada?", "La vela ya cerró y rechaza la zona en tu dirección: por ejemplo, un martillo o una envolvente alcista sobre un soporte.", "Velas japonesas"),
    ("04", "¿Las <b>medias y el RSI</b> acompañan la dirección de la operación?", "En una compra: precio sobre las medias, EMA 8 sobre la 13 y RSI sobre 50. En una venta, al revés.", "Indicadores técnicos"),
    ("05", "¿El <b>intermercado</b> apunta para el mismo lado hoy?", "Las tasas, el dólar y el cobre empujan hacia tu operación. Por ejemplo, tasas a la baja empujan el oro al alza.", "Intermercado"),
    ("06", "¿Tengo el <b>stop</b> donde la idea deja de valer y el <b>lote calculado</b>?", "En una compra, el stop va bajo el último mínimo más alto o bajo el soporte. El lote sale de la calculadora.", "Obligatoria"),
    ("07", "¿El <b>objetivo</b> está a 1,5 veces el riesgo o más?", "Si el stop está a 100 ticks, la siguiente zona en tu dirección está a 150 ticks o más.", "Obligatoria"),
]

ESCALONES = [
    ("Las 7 en sí", "hasta 2 %", ""),
    ("Falla 1 de las preguntas 1 a 5", "1 %", ""),
    ("Fallan 2 de las preguntas 1 a 5", "0,5 %", ""),
    ("Fallan 3 o más, o la 6 o la 7", "no operar", "no"),
]

LOGO = (
    '<svg width="30" height="30" viewBox="0 0 64 64" aria-hidden="true">'
    '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffb36b"/>'
    '<stop offset="1" stop-color="#ff6a00"/></linearGradient></defs>'
    '<path d="M32 3 L57 12 V31 C57 47 46 57 32 61 C18 57 7 47 7 31 V12 Z" fill="url(#g)"/>'
    '<g fill="#fff" stroke="#fff" stroke-width="2.5"><line x1="24" y1="20" x2="24" y2="44"/>'
    '<rect x="20.5" y="27" width="7" height="11" rx="1.5" stroke="none"/><line x1="40" y1="16" x2="40" y2="38"/>'
    '<rect x="36.5" y="20" width="7" height="12" rx="1.5" stroke="none"/></g></svg>'
)

ESTILO = """
@page { size: A5 landscape; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; }
body { font-family: Inter, system-ui, sans-serif; color: #1b1f27; font-size: 9pt; line-height: 1.3;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.hoja { width: 210mm; height: 148mm; padding: 8mm 10mm 6mm; display: flex; flex-direction: column; }
.cabeza { display: flex; align-items: center; justify-content: space-between; border-bottom: 1.6px solid #ff7a1a;
  padding-bottom: 2mm; }
.marca { display: flex; align-items: center; gap: 6px; font-family: Archivo, Inter, sans-serif; font-weight: 800;
  font-size: 11pt; letter-spacing: -.01em; }
.marca svg { width: 22px; height: 22px; }
.marca em { color: #ff6a00; font-style: italic; }
h1 { font-family: Archivo, Inter, sans-serif; font-weight: 800; font-size: 13pt; letter-spacing: -.01em; margin: 0; }
h1 span { color: #ff6a00; }
.cuerpo { flex: 1; display: grid; grid-template-columns: 1.55fr 1fr; gap: 7mm; margin-top: 3mm; min-height: 0; }
ol { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; justify-content: space-between; }
li { display: grid; grid-template-columns: 7mm 1fr; gap: 1.5mm; padding: 1.1mm 0; border-bottom: 1px solid #e6e8ec; }
li:last-child { border-bottom: 0; }
li .n { font-family: "JetBrains Mono", monospace; font-weight: 600; color: #ff6a00; font-size: 9pt; }
li p { margin: 0; font-size: 9.6pt; }
li p b { font-weight: 700; }
li .ayuda { display: block; color: #4b5260; font-size: 7.4pt; line-height: 1.25; margin-top: .4mm; }
.lado { display: flex; flex-direction: column; }
.uso { margin: 0 0 3mm; padding: 2.5mm 3mm; border-radius: 4px; background: #fff1e6; border-left: 2.5px solid #ff7a1a;
  font-size: 8.4pt; }
h2 { font-family: Archivo, Inter, sans-serif; font-size: 10pt; margin: 0 0 1.2mm; }
table { width: 100%; border-collapse: collapse; font-size: 8.6pt; }
td { padding: 1.2mm 1.5mm; border-bottom: 1px solid #e6e8ec; }
td + td { text-align: right; font-weight: 700; color: #15803d; white-space: nowrap; }
td.no { color: #be123c; }
tr:first-child td { border-top: 1px solid #e6e8ec; }
.espacio { flex: 1; }
.regla { margin: 3mm 0 0; padding: 2.5mm 3mm; border-radius: 4px; background: #14171f; color: #f3f4f6;
  font-size: 8.6pt; font-weight: 500; }
.regla b { color: #ffb36b; font-family: "JetBrains Mono", monospace; font-size: 7pt; letter-spacing: .06em;
  text-transform: uppercase; display: block; margin-bottom: .6mm; }
.pie { margin-top: 2.5mm; color: #7b8392; font-size: 6.6pt; line-height: 1.3; }
.pie a { color: #c25200; font-weight: 600; text-decoration: none; font-size: 7.6pt; white-space: nowrap; }
"""

FUENTES = ('<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wght@0,700;0,800;1,800'
           '&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@600&display=swap" rel="stylesheet">')


def pagina():
    preguntas = "".join(
        f'<li><span class="n">{n}</span><p>{texto}<span class="ayuda">{html.escape(ayuda)}</span></p></li>'
        for n, texto, ayuda, _guia in PREGUNTAS)
    escalones = "".join(f'<tr><td>{html.escape(a)}</td><td class="{c}">{html.escape(b)}</td></tr>'
                        for a, b, c in ESCALONES)
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Antes de operar · Bravo Trading</title>
{FUENTES}<style>{ESTILO}</style></head>
<body><main class="hoja">
  <header class="cabeza"><span class="marca">{LOGO} Bravo <em>Trading</em></span>
    <h1>Antes de operar: <span>7 preguntas</span></h1></header>
  <div class="cuerpo">
    <ol>{preguntas}</ol>
    <div class="lado">
      <p class="uso">Imprímela una vez y déjala a la vista. Antes de cada operación, recórrela con los ojos.</p>
      <h2>Mi regla de riesgo</h2>
      <table>{escalones}</table>
      <p class="regla"><b>Para recordar</b>Primero el stop, después el lote. Y nunca más del 2 % en una operación.</p>
      <div class="espacio"></div>
      <footer class="pie">Es la regla que uso yo: cuánto arriesgar lo decides tú. Contenido solo educativo, no es
        asesoría ni recomendación de inversión. Operar implica riesgo de pérdida.<br>
        Con calculadora de lote: <a href="https://{ENLACE}">{ENLACE}</a></footer>
    </div>
  </div>
</main></body></html>
"""


def buscar_chrome():
    for ruta in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                 r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"):
        if Path(ruta).exists():
            return ruta
    return shutil.which("chrome") or shutil.which("google-chrome") or shutil.which("chromium")


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--solo-html", action="store_true", help="deja el HTML en herramientas/tarjeta/ sin imprimir")
    args = p.parse_args()
    TEMPORAL.mkdir(exist_ok=True)
    fuente = TEMPORAL / "tarjeta-antes-de-operar.html"
    fuente.write_text(pagina(), encoding="utf-8")
    if args.solo_html:
        print(fuente.relative_to(RAIZ))
        return
    chrome = buscar_chrome()
    if not chrome:
        sys.exit("No encontré Chrome para imprimir el PDF.")
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--virtual-time-budget=8000", f"--print-to-pdf={SALIDA}", fuente.as_uri()],
                   check=True, capture_output=True)
    print(SALIDA.relative_to(RAIZ))


if __name__ == "__main__":
    main()
