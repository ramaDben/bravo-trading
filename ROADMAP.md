# Roadmap — Bravo Trading

Meta del lanzamiento: publicar con las 6 guías listas (orden decidido por Bravo, 2026-11-28).

## Guías (Bravo revisa cada una antes del lanzamiento)
- [x] 01 Soportes y resistencias — `guias/soportes-y-resistencias.html` (revisada por Bravo, 2026-11-28)
- [x] 02 Tendencia y estructura — `guias/tendencia-y-estructura.html` (revisada por Bravo, 2026-11-28)
- [x] 03 Velas japonesas — `guias/velas-japonesas.html` (revisada por Bravo, 2026-11-28)
- [x] 04 Indicadores técnicos (revisada por Bravo, 2026-11-28)
- [x] 05 Intermercado (revisada por Bravo, 2026-11-29)
- [x] 06 Gestión de riesgo (revisada por Bravo, 2026-11-29)

## Aprendizaje (idea tomada de Chart Academy, sin exigir cuenta)
- [x] Botón «Marcar nivel como completado» y barra «X de 6 niveles» en la portada (localStorage) — hecho en la rama `progreso-guias` (2026-11-29)
- [x] Quitar los candados cuando estén las 6 guías (ya no queda ninguno, 2026-11-29)
- [x] ~~Un PDF de chequeo por guía~~ reemplazado (2026-11-29, decisión de Bravo: 75 casillas eran demasiada carga) por la página `antes-de-operar.html`: 7 preguntas que dan el riesgo (2 %, 1 %, 0,5 % o no operar) y calculan el lote, abierta y sin correo. Quien se suscribe recibe la tarjeta imprimible `assets/pdf/tarjeta-antes-de-operar.pdf` (`herramientas/tarjeta.py`). La guía 06 pasó a los tres escalones de riesgo

## Datos de Bravo
- [ ] Foto vertical para «Sobre mí»
- [x] Acreditación: «Operador acreditado CAMV» (decidido por Bravo el 2026-11-30; en Chile la da el CAMV, no existe una «CMV»)

## Publicación
- [x] `git init` y repo en GitHub (cuenta ramaDben)
- [x] GitHub Pages
- [x] Formulario de correo real: Brevo (cuenta con el Google de Bravo, plan gratis). El formulario «Suscripción web bravotrading.me» guarda el correo en la lista «Suscriptores web» y manda la plantilla «Bienvenida: chequeos» desde contacto@bravotrading.me, con el dominio autenticado (DKIM y DMARC) (2026-11-29)
- [x] Validar el correo del formulario: hoy acepta `algo@algo` sin dominio; exigir un dominio válido con punto y extensión (aviso de Kenno, 2026-11-28) — hecho en la rama `validar-correo` (2026-11-29); falta repetir la validación en el servicio real cuando se conecte
- [x] Dominio `bravotrading.me` (GitHub Student Pack): registrado en Namecheap el 2026-11-29 (cuenta `bravotradingme`), Pages con HTTPS obligatorio (PR #8)
- [x] Certificado HTTPS de `www.bravotrading.me`: emitido el 2026-11-30 a las 00:07 para los dos dominios (vence 2027-02-27, GitHub lo renueva solo) y HTTPS obligatorio activado. Salió después de poner `www` como dominio principal unos 40 min y volver a `bravotrading.me`; quitar y volver a poner el mismo dominio no bastó
- [x] Correo `contacto@bravotrading.me`: reenvío de Namecheap al gmail de Bravo, con filtro a la etiqueta «Bravo Trading» (2026-11-29)
- [x] Ordenar `assets/js/velas.js` y `assets/js/sitio.js` según CodeScene (rama `ordenar-js`, 2026-11-29): funciones partidas sin cambiar lo que se ve; verificado con huellas del DOM y del lienzo cuadro a cuadro en las 7 páginas
- [x] SEO: sitemap, robots.txt, URL canónica, vista previa al compartir (Open Graph) y datos estructurados — rama `seo` (2026-11-29); Lighthouse SEO 100
- [x] Google Search Console: propiedad de dominio `bravotrading.me` verificada por DNS y sitemap enviado (7 páginas) (2026-11-29)
- [x] Bravo revisa las 7 preguntas de «Antes de operar» (aprobó el PR #9, 2026-11-29)
- [x] Google Analytics con aviso de cookies: cuenta «Bravo Trading», propiedad «bravotrading.me» (G-70E5W6MJNL), se carga solo si la persona acepta (`bt-cookies` en localStorage) y solo en bravotrading.me; botón «Cookies» en el pie para cambiar de opinión (rama `lanzamiento`)
- [x] Borrar la clave API temporal de Brevo «configuracion-inicial (borrar)» (borrada el 2026-11-29; Brevo entra con la cuenta de Google, así que la verificación en dos pasos es la de Google)
- [x] Gráficos de velas en celular: no bajan del 80 % de su tamaño de dibujo y se deslizan de lado, abriendo en las últimas velas, con el aviso «← Desliza…» (textos de 7-8 px en vez de 2-4 px; rama `lanzamiento`)
- [x] Contraste de textos chicos (2026-11-30, rama `contraste-indicadores`): `--suave` y `--tenue` más claros, `--naranja-texto` para etiquetas chicas, miga y rojos más claros, vidrio oscuro en la barra, la píldora y el gráfico de la portada; medido por píxeles en 4 páginas a 390 y 1280 px, todo sobre 4,5:1 salvo el logo (exento)
- [x] Indicadores fáciles de reconocer: nombre al final de cada línea («EMA 8», «Canal ATR»), líneas más gruesas con borde oscuro, RSI con zonas de sobrecompra y sobreventa sombreadas y los números 70/50/30 fuera del dibujo
- [x] Logo en celular: el botón tapaba la «g» de «Trading» entre 381 y 420 px
- [x] Comparaciones entre activos en celular (2026-11-30, rama `comparar-movil`): los pares de la guía intermercado (oro/plata, cobre/USDCLP) se ven enteros, uno sobre otro con la misma escala de tiempo y sin deslizarse; rótulos «Máx» legibles también en escritorio
- [x] Auditoría móvil (2026-11-30, rama `movil-flechas`): flechas ↑/↓ del texto en verde y rojo como en los gráficos; todas las comparaciones «Así no / Así sí» se ven enteras (antes se deslizaban y ocultaban la entrada) con sus textos agrandados en proporción; rótulos de la anatomía de la vela legibles; toques más cómodos en el pie y la miga
- [x] Gráficos enteros en celular (decisión de Bravo, 2026-11-30, rama `graficos-enteros`): ningún gráfico se desliza; todos caben a lo ancho con al menos 190 px de alto (+72 px de panel) y textos agrandados en proporción; marcas y avisos nunca se salen del dibujo. Reemplaza «no bajan del 80 % y se deslizan»

## Orden del proyecto
- [x] Estructurar los directorios: separar `assets/` en `css/`, `js/` e `img/`; renombrar `v2.css` y `v2.js` con nombres que no dependan de la versión; traer al repo los scripts que generan las guías (hoy viven fuera, en una carpeta temporal) en `herramientas/`; agregar un `README.md` (pedido de Kenno, 2026-11-28) — hecho en el PR de la rama `ordenar-estructura` (2026-11-29)
