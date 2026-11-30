"""SEO del sitio: URL canónica, vista previa al compartir (Open Graph / Twitter), datos
estructurados (JSON-LD), sitemap.xml y robots.txt.

Se puede correr las veces que haga falta: reemplaza el bloque entre <!-- seo --> y
<!-- /seo --> de cada página. Cuando cambie el dominio, cambiar BASE y volver a correrlo:

    python herramientas/seo.py
    python herramientas/seo.py --base https://bravotrading.me/
"""
import html, json, pathlib, re, subprocess, sys
from urllib.parse import urlparse

raiz = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://bravotrading.me/"
if "--base" in sys.argv:
    BASE = sys.argv[sys.argv.index("--base") + 1].rstrip("/") + "/"

AUTOR = {"@type": "Person", "name": "Benjamín Bravo", "url": BASE}
SITIO = "Bravo Trading"

# ruta → imagen de vista previa (assets/img/compartir/, se generan con compartir.html)
PAGINAS = {
    "index.html": "portada",
    "antes-de-operar.html": "antes-de-operar",
    "guias/soportes-y-resistencias.html": "soportes-y-resistencias",
    "guias/tendencia-y-estructura.html": "tendencia-y-estructura",
    "guias/velas-japonesas.html": "velas-japonesas",
    "guias/indicadores-tecnicos.html": "indicadores-tecnicos",
    "guias/intermercado.html": "intermercado",
    "guias/gestion-de-riesgo.html": "gestion-de-riesgo",
}


def fecha_git(ruta, primera):
    fechas = subprocess.run(["git", "log", "--format=%as", "--", ruta], cwd=raiz,
                            capture_output=True, text=True, encoding="utf-8").stdout.split()
    return (fechas[-1] if primera else fechas[0]) if fechas else None


def url_de(ruta):
    return BASE if ruta == "index.html" else BASE + ruta


def bloque(ruta, imagen, titulo, descripcion):
    url, img = url_de(ruta), f"{BASE}assets/img/compartir/{imagen}.png"
    esc = lambda s: html.escape(s, quote=True)
    titular = titulo.split(" — ")[0]
    if ruta == "index.html":
        datos = [
            {"@context": "https://schema.org", "@type": "WebSite", "name": SITIO, "url": BASE,
             "inLanguage": "es", "description": descripcion, "author": AUTOR},
        ]
        tipo = "website"
    else:
        datos = [
            {"@context": "https://schema.org", "@type": "Article", "headline": titular,
             "description": descripcion, "image": img, "url": url, "mainEntityOfPage": url,
             "inLanguage": "es", "isAccessibleForFree": True,
             "datePublished": fecha_git(ruta, True), "dateModified": fecha_git(ruta, False),
             "author": AUTOR, "publisher": AUTOR,
             "isPartOf": {"@type": "WebSite", "name": SITIO, "url": BASE}},
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": SITIO, "item": BASE},
                {"@type": "ListItem", "position": 2, "name": titular, "item": url}]},
        ]
        tipo = "article"
    ld = "\n".join(f'  <script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>' for d in datos)
    return f"""<!-- seo -->
  <link rel="canonical" href="{url}">
  <meta name="theme-color" content="#06070b">
  <meta property="og:type" content="{tipo}">
  <meta property="og:site_name" content="{SITIO}">
  <meta property="og:locale" content="es_CL">
  <meta property="og:title" content="{esc(titular)}">
  <meta property="og:description" content="{esc(descripcion)}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{img}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{esc(titular)} · {SITIO}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(titular)}">
  <meta name="twitter:description" content="{esc(descripcion)}">
  <meta name="twitter:image" content="{img}">
{ld}
  <!-- /seo -->"""


mapa = []
for ruta, imagen in PAGINAS.items():
    p = raiz / ruta
    t = p.read_text(encoding="utf-8")
    t = re.sub(r"\n  <!-- seo -->.*?<!-- /seo -->", "", t, flags=re.S)
    titulo = html.unescape(re.search(r"<title>(.*?)</title>", t).group(1))
    m = re.search(r'<meta name="description" content="(.*?)">', t)
    descripcion = html.unescape(m.group(1))
    t = t[:m.end()] + "\n  " + bloque(ruta, imagen, titulo, descripcion) + t[m.end():]
    p.write_text(t, encoding="utf-8")
    mapa.append((url_de(ruta), fecha_git(ruta, False)))
    print("ok", ruta)

urls = "\n".join(f"  <url><loc>{u}</loc>{f'<lastmod>{f}</lastmod>' if f else ''}</url>" for u, f in mapa)
(raiz / "sitemap.xml").write_text(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
    encoding="utf-8")
prefijo = urlparse(BASE).path  # "/bravo-trading/" en GitHub Pages, "/" con dominio propio
(raiz / "robots.txt").write_text(
    f"User-agent: *\nAllow: /\nDisallow: {prefijo}herramientas/\nDisallow: {prefijo}assets/pdf/\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
print("sitemap.xml y robots.txt con base", BASE)
