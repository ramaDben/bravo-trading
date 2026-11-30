"""Genera la tarjeta «Antes de operar» en PDF, la que recibe quien se suscribe.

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
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; }
body { font-family: Inter, system-ui, sans-serif; color: #1b1f27; font-size: 12pt; line-height: 1.35;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.hoja { width: 210mm; height: 297mm; padding: 12mm 16mm 10mm; display: flex; flex-direction: column; }
.cabeza { display: flex; align-items: center; justify-content: space-between; border-bottom: 2px solid #ff7a1a;
  padding-bottom: 3.5mm; }
.marca { display: flex; align-items: center; gap: 8px; font-family: Archivo, Inter, sans-serif; font-weight: 800;
  font-size: 14pt; letter-spacing: -.01em; }
.marca em { color: #ff6a00; font-style: italic; }
.etiqueta { font-family: "JetBrains Mono", monospace; font-size: 8.5pt; font-weight: 600; color: #6b7383;
  letter-spacing: .06em; text-transform: uppercase; }
h1 { font-family: Archivo, Inter, sans-serif; font-weight: 800; font-size: 26pt; letter-spacing: -.02em;
  margin: 6mm 0 1.5mm; line-height: 1.05; }
h1 span { color: #ff6a00; }
.uso { color: #5a6270; font-size: 10.5pt; margin: 0 0 4mm; }
ol { list-style: none; margin: 0; padding: 0; }
li { display: grid; grid-template-columns: 11mm 1fr 8mm; align-items: center; gap: 4mm; padding: 1.7mm 0;
  border-bottom: 1px solid #e6e8ec; }
li .n { font-family: "JetBrains Mono", monospace; font-weight: 600; color: #ff6a00; font-size: 12pt; }
li p { margin: 0; font-size: 12.5pt; }
li p b { font-weight: 700; }
li .ayuda { display: block; color: #4b5260; font-size: 9pt; line-height: 1.3; margin-top: .8mm; }
li small { display: block; color: #7b8392; font-family: "JetBrains Mono", monospace; font-size: 7.6pt;
  text-transform: uppercase; letter-spacing: .05em; margin-top: .8mm; }
li .casilla { width: 7mm; height: 7mm; border: 1.6px solid #3a414d; border-radius: 1.5mm; }
h2 { font-family: Archivo, Inter, sans-serif; font-size: 13pt; margin: 4mm 0 1.5mm; }
table { width: 100%; border-collapse: collapse; font-size: 12pt; }
td { padding: 1.4mm 3mm; border-bottom: 1px solid #e6e8ec; }
td + td { text-align: right; font-weight: 700; color: #15803d; white-space: nowrap; }
td.no { color: #be123c; }
tr:first-child td { border-top: 1px solid #e6e8ec; }
.espacio { flex: 1; }
.regla { margin: 4mm 0 0; padding: 3mm 5mm; border-radius: 6px; background: #14171f; color: #f3f4f6;
  font-size: 11.5pt; font-weight: 500; }
.regla b { color: #ffb36b; font-family: "JetBrains Mono", monospace; font-size: 8.5pt; letter-spacing: .06em;
  text-transform: uppercase; display: block; margin-bottom: 1mm; }
.pie { margin-top: 4mm; display: flex; justify-content: space-between; gap: 6mm; color: #7b8392; font-size: 7.6pt;
  line-height: 1.3; }
.pie a { color: #c25200; font-weight: 600; text-decoration: none; white-space: nowrap; font-size: 8.8pt; }
"""

FUENTES = ('<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wght@0,700;0,800;1,800'
           '&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@600&display=swap" rel="stylesheet">')


def pagina():
    preguntas = "".join(
        f'<li><span class="n">{n}</span><p>{texto}<span class="ayuda">{html.escape(ayuda)}</span>'
        f'<small>{html.escape(guia)}</small></p><span class="casilla"></span></li>'
        for n, texto, ayuda, guia in PREGUNTAS)
    escalones = "".join(f'<tr><td>{html.escape(a)}</td><td class="{c}">{html.escape(b)}</td></tr>'
                        for a, b, c in ESCALONES)
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Antes de operar · Bravo Trading</title>
{FUENTES}<style>{ESTILO}</style></head>
<body><main class="hoja">
  <header class="cabeza"><span class="marca">{LOGO} Bravo <em>Trading</em></span>
    <span class="etiqueta">Tarjeta · Antes de operar</span></header>
  <h1>Antes de operar: <span>7 preguntas</span></h1>
  <p class="uso">Respóndelas antes de cada operación, con honestidad. Es la regla que uso yo: cuánto arriesgar lo decides tú.</p>
  <ol>{preguntas}</ol>
  <h2>Mi regla de riesgo</h2>
  <table>{escalones}</table>
  <div class="espacio"></div>
  <p class="regla"><b>Para recordar</b>Primero el stop, después el lote. Y nunca más del 2 % en una operación.</p>
  <footer class="pie"><span>Contenido solo educativo: no es asesoría ni recomendación de inversión.
    Operar implica riesgo de pérdida.</span><span>En línea, con calculadora de lote: <a href="https://{ENLACE}">{ENLACE}</a></span></footer>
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
