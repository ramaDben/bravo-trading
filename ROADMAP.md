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
- [ ] Quitar los candados cuando estén las 6 guías
- [ ] Un PDF o lista de chequeo por guía como opción para dejar el correo

## Datos de Bravo
- [ ] Foto vertical para «Sobre mí»
- [ ] Confirmar si la acreditación es «CAMV» o «CMV»

## Publicación
- [x] `git init` y repo en GitHub (cuenta ramaDben)
- [x] GitHub Pages
- [ ] Formulario de correo real (Formspree o Google Forms)
- [x] Validar el correo del formulario: hoy acepta `algo@algo` sin dominio; exigir un dominio válido con punto y extensión (aviso de Kenno, 2026-11-28) — hecho en la rama `validar-correo` (2026-11-29); falta repetir la validación en el servicio real cuando se conecte
- [ ] Dominio `bravotrading.me` (GitHub Student Pack): falta configurar el DNS donde está registrado
- [ ] Correo `contacto@bravotrading.me`: el enlace «Contacto» del pie ya apunta ahí (2026-11-29); al activar el dominio, crear el reenvío gratis de Namecheap hacia el correo de Bravo y probar que llegue. Hasta entonces el enlace rebota
- [ ] Ordenar `assets/js/velas.js` (CodeScene 8,52: Bumpy Road y Complex Method en `preparar.cuadro`, `calcular`, `indicadores`) y `assets/js/sitio.js` (8,9: `pintarRuta`, `dibujar`, `latir`, `dibujarVela` con 5 argumentos) hasta dejarlos sobre 9, en una rama aparte tras mergear el PR #6; verificar gráficos y progreso iguales antes y después. CodeScene (proyecto 88466) revisa cada PR desde el 2026-11-29
- [x] SEO: sitemap, robots.txt, URL canónica, vista previa al compartir (Open Graph) y datos estructurados — rama `seo` (2026-11-29); Lighthouse SEO 100
- [ ] Google Search Console: Bravo entra con su cuenta de Google y verifica el sitio; conviene hacerlo con el dominio ya listo (`herramientas/seo.py --base`)
- [ ] Etiquetas de los gráficos de velas en celular: el texto dentro del SVG (precios de orden, «Stop loss tocado», Máx/Mín) se escala con el gráfico y en pantallas de ~390 px queda en 5-6 px; agrandarlo en `velas.js` según el ancho real
- [ ] Contraste de textos chicos sobre los brillos de fondo (Lighthouse accesibilidad 92-96): miga, «Trading» del logo, etiquetas naranjas; decidir con Bravo porque toca el diseño

## Orden del proyecto
- [x] Estructurar los directorios: separar `assets/` en `css/`, `js/` e `img/`; renombrar `v2.css` y `v2.js` con nombres que no dependan de la versión; traer al repo los scripts que generan las guías (hoy viven fuera, en una carpeta temporal) en `herramientas/`; agregar un `README.md` (pedido de Kenno, 2026-11-28) — hecho en el PR de la rama `ordenar-estructura` (2026-11-29)
