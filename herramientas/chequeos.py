"""Genera los chequeos en PDF (una página por guía) que recibe quien se suscribe.

Uso:
    python herramientas/chequeos.py            # HTML + PDF en assets/pdf/
    python herramientas/chequeos.py --solo-html

El texto sale de las guías de guias/*.html; si cambia una guía, se ajusta aquí y se vuelve a correr.
Los PDF se imprimen con Chrome sin ventana (--headless --print-to-pdf). Después se les agregan
casillas y campos rellenables (pypdf) en las posiciones que Chrome midió en el mismo HTML
(--dump-dom), para que se puedan marcar en pantalla, sin imprimir.
"""
import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "assets" / "pdf"
TEMPORAL = RAIZ / "herramientas" / "chequeos"
SITIO = "bravotrading.me"

# Cada chequeo: título, la pregunta que responde, bloques de casillas y una regla para recordar.
CHEQUEOS = [
    {
        "nivel": "01", "archivo": "soportes-y-resistencias", "titulo": "Soportes y resistencias",
        "pregunta": "¿Dónde puede reaccionar el precio?",
        "bloques": [
            ("Antes de mirar el gráfico chico", [
                "Marqué las zonas en el diario o en 4 horas antes de bajar de temporalidad.",
                "Elegí puntos desde donde el precio salió con fuerza: máximos y mínimos obvios.",
                "Tengo solo dos o tres zonas arriba y abajo del precio actual.",
                "Las tracé como franjas, no como líneas exactas: las mechas pueden entrar.",
            ]),
            ("Cuando el precio llega a la zona", [
                "Espero una reacción (una vela de rechazo) antes de actuar.",
                "Si la zona ya tuvo tres o cuatro toques, la trato como más débil.",
                "Revisé si es un nivel roto que cambió de rol (resistencia que ahora es soporte).",
            ]),
            ("Rupturas", [
                "No doy por rota una zona hasta que una vela cierra fuera de ella.",
                "Si la vela perforó con mecha y cerró de vuelta adentro, la leo como falsa ruptura.",
                "Ideal: el precio vuelve a probar la zona rota y la respeta (retesteo).",
            ]),
            ("Al planificar la operación", [
                "El stop va más allá de la zona, no justo encima.",
                "El objetivo es la siguiente zona en la dirección de la operación.",
                "No compro justo debajo de una resistencia ni vendo justo encima de un soporte.",
            ]),
        ],
        "regla": "Un nivel importa porque otros lo están mirando. Si tu gráfico tiene diez líneas, no tiene ninguna.",
    },
    {
        "nivel": "02", "archivo": "tendencia-y-estructura", "titulo": "Tendencia y estructura",
        "pregunta": "¿Hacia dónde va el mercado?",
        "bloques": [
            ("Leer la estructura", [
                "Definí la tendencia en la temporalidad mayor (diario o 4 horas).",
                "Marqué solo los giros claros: varias velas en sentido contrario, no vaivenes.",
                "Máx ↑ y Mín ↑ = alcista · Máx ↓ y Mín ↓ = bajista · ni uno ni otro = lateral.",
                "Tengo identificado el último mínimo más alto (o el último máximo más bajo).",
            ]),
            ("Buscar la entrada", [
                "Voy a favor de la tendencia: compras en alcista, ventas en bajista.",
                "Entro en un retroceso (a un soporte, la línea de tendencia o el último mínimo más alto), no tras una subida vertical.",
                "La temporalidad menor va en la misma dirección que la mayor. Si se contradicen, espero.",
                "Espero una vela que confirme que el retroceso terminó (nivel 03).",
            ]),
            ("Línea de tendencia", [
                "Une mínimos (alcista) o máximos (bajista) sin cortar cuerpos de velas.",
                "Con dos toques es una hipótesis; el tercero la confirma.",
                "Si se rompe, es una advertencia, no un cambio de tendencia.",
            ]),
            ("¿Cambió la tendencia?", [
                "Apareció un máximo más bajo (primer cansancio).",
                "El precio rompió el último mínimo más alto (quiebre de estructura).",
                "Volvió a probar la zona rota desde abajo y fue rechazado.",
            ]),
        ],
        "regla": "Un retroceso no es un cambio. Mientras el precio respete el último mínimo más alto, la tendencia alcista sigue viva.",
    },
    {
        "nivel": "03", "archivo": "velas-japonesas", "titulo": "Velas japonesas",
        "pregunta": "¿Qué me dice esta vela?",
        "bloques": [
            ("Leer la vela", [
                "Esperé a que la vela cerrara antes de leerla.",
                "Miré el cuerpo: grande = un lado dominó; chico = pelea pareja.",
                "Miré las mechas: una mecha larga muestra rechazo de ese precio.",
                "No me quedé con el color: importa dónde cerró respecto de todo su recorrido.",
            ]),
            ("Las cuatro preguntas del contexto", [
                "¿Dónde aparece? Cerca de un soporte, una resistencia o un nivel respetado (nivel 01).",
                "¿Qué venía haciendo el precio? Un patrón de giro necesita una tendencia previa.",
                "¿En qué temporalidad? En el diario pesa mucho más que en el de 1 minuto.",
                "¿Hay confirmación? La vela siguiente va en la dirección que sugiere el patrón.",
            ]),
            ("Antes de operar el patrón", [
                "El patrón va a favor de la tendencia (nivel 02), no contra ella.",
                "Tengo el stop definido más allá de la mecha del patrón.",
                "Acepto que el patrón puede fallar: la pérdida ya está decidida.",
            ]),
        ],
        "tabla": ("Patrones de la guía", [
            ("Martillo · Envolvente alcista · Estrella de la mañana", "posible giro al alza"),
            ("Estrella fugaz · Envolvente bajista · Estrella de la tarde", "posible giro a la baja"),
            ("Doji", "indecisión"),
            ("Marubozu", "fuerza de un lado"),
        ]),
        "regla": "Un patrón aislado vale poco. El mismo martillo, sobre un soporte y tras una caída larga, dice mucho más.",
    },
    {
        "nivel": "04", "archivo": "indicadores-tecnicos", "titulo": "Indicadores técnicos",
        "pregunta": "¿Los indicadores confirman lo que dice el precio?",
        "bloques": [
            ("Primero el precio", [
                "Ya leí zonas, tendencia y velas (niveles 01 a 03) antes de mirar indicadores.",
                "Tengo uno de cada familia: tendencia (EMA), impulso (RSI), volatilidad (ATR).",
            ]),
            ("EMA 8, 13 y 100", [
                "Tendencia: ¿el precio está sobre o bajo las medias? ¿La EMA 8 va sobre la 13?",
                "Impulso: la 8 y la 13 se separan = fuerza; se juntan = cansancio.",
                "Zona: ¿el retroceso llega a la EMA 100 (en 5 minutos)? La trato como zona, no como línea.",
                "Entrada: el cruce de la 8 con la 13 va a favor de la tendencia, no contra ella.",
                "Si las medias están planas y enredadas (lateral), ignoro los cruces.",
            ]),
            ("RSI 14 (70 · 50 · 30)", [
                "Sobre 50 mandan los compradores; bajo 50, los vendedores.",
                "En tendencia alcista, el RSI sobre 70 es fuerza, no señal de venta.",
                "En el retroceso, ¿el RSI se apoya cerca de 50?",
                "¿Hay divergencia? Es un aviso: la confirmación la da la estructura.",
            ]),
            ("ATR", [
                "El stop queda fuera del ruido normal del mercado.",
                "Si el precio está fuera del canal ATR, está estirado: no persigo la entrada.",
            ]),
        ],
        "regla": "Si el precio y el indicador dicen cosas distintas, gana el precio.",
    },
    {
        "nivel": "05", "archivo": "intermercado", "titulo": "Intermercado",
        "pregunta": "¿De qué lado conviene jugar hoy?",
        "bloques": [
            ("Los datos y las tasas", [
                "Revisé el calendario: inflación (IPC, PCE), empleo (NFP, desempleo) y otros de alto impacto.",
                "Comparé cada dato con lo esperado: lo que mueve es la sorpresa.",
                "Miré cómo cambiaron las probabilidades de la CME (FedWatch) para la próxima reunión de la Fed.",
                "Para USDCLP, revisé también al Banco Central de Chile y la diferencia de tasas.",
            ]),
            ("La ruta", [
                "Tasas altas o al alza: dólar ↑ · oro ↓ · USDCLP ↑.",
                "Tasas a la baja: dólar ↓ · oro ↑ · USDCLP ↓.",
                "Cobre ↓ = USDCLP ↑ · cobre ↑ = USDCLP ↓.",
            ]),
            ("¿Se mueven juntos?", [
                "La plata acompaña al oro (máximos y mínimos en la misma dirección).",
                "El cobre confirma la lectura de USDCLP.",
                "USDMXN y USDCLP van en el mismo sentido: es el dólar contra la región.",
                "Si un activo se separa, la lectura pierde fuerza: espero a que vuelvan a decir lo mismo.",
            ]),
            ("De la lectura a la entrada", [
                "Tengo una dirección (solo compras o solo ventas) para el día.",
                "La entrada la marcan los niveles: espero el retroceso a una zona, no entro en la punta.",
            ]),
        ],
        "regla": "El intermercado te dice de qué lado jugar, no dónde entrar. Con una sola de las dos, operas a medias.",
    },
    {
        "nivel": "06", "archivo": "gestion-de-riesgo", "titulo": "Gestión de riesgo",
        "pregunta": "¿Cuánto puedo perder si me equivoco?",
        "bloques": [
            ("Antes de entrar", [
                "Sé cuánto puedo perder en dinero, antes de abrir la operación.",
                "Riesgo entre 0,5 % y 2 % del capital, según cuántas cosas juegan a favor. Nunca más del 2 %.",
                "Todo alineado (zona, tendencia, vela, indicadores e intermercado) → hacia el 2 %. Falta algo → hacia el 0,5 %.",
            ]),
            ("El stop y el lote, en ese orden", [
                "Primero el stop, donde la idea deja de valer: bajo el último mínimo más alto o bajo el soporte (al revés en ventas).",
                "Después el lote, con la calculadora: riesgo ÷ (ticks del stop × valor del tick).",
                "Usé el valor del tick real de mi cuenta y mi broker.",
                "No acerqué el stop para poder operar un lote más grande.",
            ]),
            ("Que valga la pena", [
                "El objetivo está a 1,5 veces el riesgo o más.",
                "Si la siguiente zona está más cerca que eso, no tomo la operación.",
            ]),
            ("Límites", [
                "Conozco mi pérdida máxima del día y la total (en fondeo suelen ser 5 % y 10 %).",
                "Si llego al límite del día, dejo de operar hasta mañana.",
            ]),
        ],
        "tabla": ("Lo que cuesta recuperar una pérdida", [
            ("Pierdes 10 %", "necesitas ganar 11 %"),
            ("Pierdes 20 %", "necesitas ganar 25 %"),
            ("Pierdes 50 %", "necesitas ganar 100 %"),
        ]),
        "regla": "Lo que te mantiene en el juego no es acertar, sino cuánto pierdes cuando te equivocas.",
    },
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
body { font-family: Inter, system-ui, sans-serif; color: #1b1f27; font-size: 10.4pt; line-height: 1.38;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.hoja { width: 210mm; height: 297mm; padding: 13mm 15mm 11mm; display: flex; flex-direction: column; }
.cabeza { display: flex; align-items: center; justify-content: space-between; border-bottom: 2px solid #ff7a1a;
  padding-bottom: 3.5mm; }
.marca { display: flex; align-items: center; gap: 8px; font-family: Archivo, Inter, sans-serif; font-weight: 800;
  font-size: 14pt; letter-spacing: -.01em; }
.marca em { color: #ff6a00; font-style: italic; }
.etiqueta { font-family: "JetBrains Mono", monospace; font-size: 8.5pt; font-weight: 600; color: #6b7383;
  letter-spacing: .06em; text-transform: uppercase; }
h1 { font-family: Archivo, Inter, sans-serif; font-weight: 800; font-size: 23pt; letter-spacing: -.02em;
  margin: 6mm 0 1mm; line-height: 1.05; }
.pregunta { color: #c25200; font-weight: 600; font-size: 12pt; margin: 0 0 1.5mm; }
.uso { color: #5a6270; font-size: 9.4pt; margin: 0 0 4mm; }
.bloques { columns: 2; column-gap: 8mm; }
.bloque { break-inside: avoid; margin: 0 0 4.2mm; }
h2 { font-family: Archivo, Inter, sans-serif; font-size: 11pt; font-weight: 700; margin: 0 0 1.8mm;
  padding: 1.2mm 2.5mm; background: #fff1e6; border-left: 3px solid #ff7a1a; border-radius: 0 4px 4px 0; }
ul { list-style: none; margin: 0; padding: 0; }
li { position: relative; padding-left: 6.5mm; margin: 0 0 1.6mm; }
.casilla { position: absolute; left: 0.5mm; top: .45mm; width: 3.6mm; height: 3.6mm;
  border: 1.4px solid #3a414d; border-radius: 1mm; background: #fff; }
table { width: 100%; border-collapse: collapse; font-size: 9.4pt; }
td { padding: 1.2mm 2.5mm; border-bottom: 1px solid #e6e8ec; }
td + td { color: #5a6270; text-align: right; }
.notas { flex: 1; display: flex; flex-direction: column; border: 1.4px dashed #c9ced6; border-radius: 6px;
  padding: 3mm 4.5mm 2mm; margin-top: 1mm; min-height: 30mm; }
.notas h2 { background: none; border: 0; padding: 0; margin: 0 0 1mm; }
.campos { flex: 1; display: grid; grid-template-columns: 1fr 1fr; column-gap: 8mm; align-content: space-evenly; }
.campo { border-bottom: 1px solid #c9ced6; padding: 3.2mm 0 1mm; color: #7b8392; font-size: 8.6pt;
  white-space: nowrap; }
.regla { margin: 3.5mm 0 0; padding: 3.5mm 4.5mm; border-radius: 6px; background: #14171f; color: #f3f4f6;
  font-size: 10.6pt; font-weight: 500; }
.regla b { color: #ffb36b; font-family: "JetBrains Mono", monospace; font-size: 8.5pt; letter-spacing: .06em;
  text-transform: uppercase; display: block; margin-bottom: 1mm; }
.pie { margin-top: 3.5mm; display: flex; justify-content: space-between; gap: 6mm; color: #7b8392; font-size: 7.4pt;
  line-height: 1.3; }
.pie a { color: #c25200; font-weight: 600; text-decoration: none; white-space: nowrap; font-size: 8.5pt; }
"""

FUENTES = ('<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wght@0,700;0,800;1,800'
           '&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@600&display=swap" rel="stylesheet">')


CAMPOS = "".join(f'<div class="campo"><span>{t}</span></div>' for t in (
    "Activo y temporalidad", "Fecha", "Dirección (compra / venta)", "Zona de entrada",
    "Stop", "Objetivo", "Riesgo (% y dinero)", "Lote"))

# Mide en el navegador dónde quedaron las casillas y los campos (en fracciones de la hoja) y lo deja
# en #medidas, que se lee con --dump-dom. En el PDF impreso no se ve.
MEDIR = """<script>
document.fonts.ready.then(() => {
  const h = document.querySelector(".hoja").getBoundingClientRect();
  const fr = (r, x0 = r.left, x1 = r.right) => [(x0 - h.left) / h.width, (r.top - h.top) / h.height,
    (x1 - h.left) / h.width, (r.bottom - h.top) / h.height];
  const casillas = [...document.querySelectorAll(".casilla")].map(e => fr(e.getBoundingClientRect()));
  const campos = [...document.querySelectorAll(".campo")].map(e => {
    const r = e.getBoundingClientRect(), t = e.firstElementChild.getBoundingClientRect();
    return fr(r, t.right + 4, r.right);
  });
  document.getElementById("medidas").textContent = "@@" + JSON.stringify({casillas, campos}) + "@@";
});
</script>"""


def bloque_html(titulo, items):
    lis = "".join(f'<li><span class="casilla"></span>{html.escape(i)}</li>' for i in items)
    return f'<section class="bloque"><h2>{html.escape(titulo)}</h2><ul>{lis}</ul></section>'


def tabla_html(titulo, filas):
    trs = "".join(f"<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td></tr>" for a, b in filas)
    return f'<section class="bloque"><h2>{html.escape(titulo)}</h2><table>{trs}</table></section>'


def pagina(c):
    partes = [bloque_html(t, i) for t, i in c["bloques"]]
    if "tabla" in c:
        partes.append(tabla_html(*c["tabla"]))
    enlace = f"{SITIO}/guias/{c['archivo']}.html"
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Chequeo nivel {c['nivel']} · {html.escape(c['titulo'])} · Bravo Trading</title>
{FUENTES}<style>{ESTILO}</style></head>
<body><main class="hoja">
  <header class="cabeza"><span class="marca">{LOGO} Bravo <em>Trading</em></span>
    <span class="etiqueta">Nivel {c['nivel']} · Chequeo</span></header>
  <h1>{html.escape(c['titulo'])}</h1>
  <p class="pregunta">{html.escape(c['pregunta'])}</p>
  <p class="uso">Márcalo en pantalla (las casillas y los campos se pueden llenar) o imprímelo. Repásalo antes de cada operación: si una casilla queda vacía, piénsalo dos veces.</p>
  <div class="bloques">{''.join(partes)}</div>
  <section class="notas"><h2>Mi operación</h2><div class="campos">{CAMPOS}</div></section>
  <p class="regla"><b>Para recordar</b>{html.escape(c['regla'])}</p>
  <footer class="pie"><span>Contenido solo educativo: no es asesoría ni recomendación de inversión.
    Operar implica riesgo de pérdida.</span><span>Guía completa, gratis: <a href="https://{enlace}">{enlace}</a></span></footer>
</main><pre id="medidas" hidden></pre>{MEDIR}</body></html>
"""


def buscar_chrome():
    for ruta in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                 r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"):
        if Path(ruta).exists():
            return ruta
    return shutil.which("chrome") or shutil.which("google-chrome") or shutil.which("chromium")


def medir(chrome, fuente):
    """Posiciones de casillas y campos, en fracciones de la hoja (x0, y0, x1, y1 desde arriba a la izquierda)."""
    r = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--window-size=794,1123",
                        "--virtual-time-budget=8000", "--dump-dom", fuente.as_uri()],
                       check=True, capture_output=True, text=True, encoding="utf-8")
    m = re.search(r"@@(.*?)@@", r.stdout, re.S)
    if not m:
        sys.exit(f"Chrome no midió {fuente.name}.")
    return json.loads(html.unescape(m.group(1)))


def apariencia(w, h, marcada):
    """Dibujo de la casilla: vacía (el cuadro ya está impreso en la hoja) o con un visto naranjo."""
    from pypdf.generic import ArrayObject, DecodedStreamObject, FloatObject, NameObject
    ap = DecodedStreamObject()
    ap.update({NameObject("/Type"): NameObject("/XObject"), NameObject("/Subtype"): NameObject("/Form"),
               NameObject("/BBox"): ArrayObject([FloatObject(0), FloatObject(0), FloatObject(w), FloatObject(h)])})
    if marcada:
        ap.set_data((f"q 1 0.416 0 RG 1.6 w 1 J 1 j {w*.2:.2f} {h*.52:.2f} m {w*.42:.2f} {h*.28:.2f} l "
                     f"{w*.82:.2f} {h*.78:.2f} l S Q").encode())
    return ap


def rellenable(pdf, medidas):
    """Agrega al PDF las casillas (botones de marcar) y los campos de texto en las posiciones medidas."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import (ArrayObject, BooleanObject, DictionaryObject, FloatObject, NameObject,
                               NumberObject, TextStringObject)
    escritor = PdfWriter(clone_from=PdfReader(pdf))
    hoja = escritor.pages[0]
    W, H = float(hoja.mediabox.width), float(hoja.mediabox.height)

    def rect(f):
        return ArrayObject([FloatObject(round(v, 2)) for v in (f[0] * W, H - f[3] * H, f[2] * W, H - f[1] * H)])

    def widget(nombre, f, **extra):
        d = DictionaryObject({
            NameObject("/Type"): NameObject("/Annot"), NameObject("/Subtype"): NameObject("/Widget"),
            NameObject("/T"): TextStringObject(nombre), NameObject("/Rect"): rect(f),
            NameObject("/F"): NumberObject(4), NameObject("/P"): hoja.indirect_reference})
        d.update({NameObject(f"/{k}"): v for k, v in extra.items()})
        return escritor._add_object(d)

    campos = ArrayObject()
    for n, f in enumerate(medidas["casillas"], 1):
        w, h = (f[2] - f[0]) * W, (f[3] - f[1]) * H
        campos.append(widget(
            f"casilla{n:02d}", f, FT=NameObject("/Btn"), V=NameObject("/Off"), AS=NameObject("/Off"),
            AP=DictionaryObject({NameObject("/N"): DictionaryObject({
                NameObject("/Si"): escritor._add_object(apariencia(w, h, True)),
                NameObject("/Off"): escritor._add_object(apariencia(w, h, False))})})))
    for n, f in enumerate(medidas["campos"], 1):
        campos.append(widget(f"campo{n}", f, FT=NameObject("/Tx"), V=TextStringObject(""),
                             DA=TextStringObject("/Helv 9 Tf 0.106 0.122 0.153 rg")))
    hoja[NameObject("/Annots")] = ArrayObject(campos)
    helv = escritor._add_object(DictionaryObject({
        NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"), NameObject("/Encoding"): NameObject("/WinAnsiEncoding")}))
    escritor._root_object[NameObject("/AcroForm")] = DictionaryObject({
        NameObject("/Fields"): campos, NameObject("/NeedAppearances"): BooleanObject(True),
        NameObject("/DA"): TextStringObject("/Helv 9 Tf 0 g"),
        NameObject("/DR"): DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/Helv"): helv})})})
    with open(pdf, "wb") as salida:
        escritor.write(salida)
    return len(medidas["casillas"]), len(medidas["campos"])


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--solo-html", action="store_true", help="deja los HTML en herramientas/chequeos/ sin imprimir")
    args = p.parse_args()
    TEMPORAL.mkdir(exist_ok=True)
    SALIDA.mkdir(parents=True, exist_ok=True)
    chrome = None if args.solo_html else buscar_chrome()
    if not args.solo_html and not chrome:
        sys.exit("No encontré Chrome para imprimir los PDF.")
    for c in CHEQUEOS:
        nombre = f"chequeo-{c['nivel']}-{c['archivo']}"
        fuente = TEMPORAL / f"{nombre}.html"
        fuente.write_text(pagina(c), encoding="utf-8")
        if chrome:
            pdf = SALIDA / f"{nombre}.pdf"
            subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                            "--virtual-time-budget=8000", f"--print-to-pdf={pdf}", fuente.as_uri()],
                           check=True, capture_output=True)
            casillas, campos = rellenable(pdf, medir(chrome, fuente))
            print(f"{pdf.relative_to(RAIZ)}: {casillas} casillas y {campos} campos")


if __name__ == "__main__":
    main()
