# Herramientas

Scripts de Python que se usaron para escribir y editar las guías. Antes vivían en una carpeta
temporal y se podían perder (issue #2).

## `seo.py` (se puede volver a correr)

Pone en cada página la URL canónica, la vista previa al compartir (Open Graph y Twitter) y los
datos estructurados (JSON-LD), y escribe `sitemap.xml` y `robots.txt`. Reemplaza su propio bloque
`<!-- seo --> … <!-- /seo -->`, así que correrlo de nuevo no duplica nada.

```
python herramientas/seo.py                                  # GitHub Pages
python herramientas/seo.py --base https://bravotrading.me/  # cuando esté el dominio
```

Una guía nueva se agrega en `PAGINAS` con su imagen.

## `tarjeta.py` (se puede volver a correr)

Escribe la tarjeta «Antes de operar» en PDF de media hoja (A5 apaisado, `assets/pdf/tarjeta-antes-de-operar.pdf`), sin casillas: se imprime una vez y queda a la vista. La recibe
quien se suscribe: las 7 preguntas y los escalones de riesgo (2 %, 1 %, 0,5 % o no operar). Son las
mismas de `antes-de-operar.html`; si cambian ahí, se ajustan en `PREGUNTAS` y `ESCALONES`. El PDF se
imprime con Chrome sin ventana y el HTML intermedio queda en `herramientas/tarjeta/`, que no se sube.

```
python herramientas/tarjeta.py              # HTML y PDF
python herramientas/tarjeta.py --solo-html  # solo HTML, para revisarlo en el navegador
```

## `compartir.html`

Plantilla de las imágenes de vista previa (1200×630) en `assets/img/compartir/`. Se abre en
el servidor local con `?n=03&t=Velas%20japonesas&s=<bajada>` (o `e=<etiqueta>` en vez de `n` para una página que no es guía) y se captura la ventana a 1200×630.

## `historial/`

Son **parches de una sola vez**: cada uno toma una página tal como estaba en ese momento, le
reemplaza textos y la guarda. Por eso **no se deben volver a correr tal cual**: las páginas ya
cambiaron y además usan los nombres viejos de los recursos (`assets/v2.css`, `assets/v2.js`,
`assets/velas.js`, `assets/logo.svg`, hoy en `assets/css/`, `assets/js/` e `assets/img/`).
Sirven como referencia y como plantilla para la próxima guía.

| Script | Qué hizo |
| --- | --- |
| `crear_sr.py`, `sr_errores.py`, `sr_errores2.py`, `sr_orden.py` | Guía 01 Soportes y resistencias |
| `crear_te.py` | Guía 02 Tendencia y estructura (a partir de la 01) |
| `portar_guia.py`, `velas_errores.py` | Guía 03 Velas japonesas |
| `crear_ind.py`, `datos_ind.py`, `cambios_emas.py`, `cambios_atr.py` | Guía 04 Indicadores técnicos |
| `velas_indicadores.py`, `velas_atr.py` | Indicadores en vivo de `velas.js` (medias, RSI, canal ATR) |
| `crear_inter.py`, `datos_inter.py` | Guía 05 Intermercado y mapa de la portada |
| `crear_riesgo.py`, `datos_riesgo.py` | Guía 06 Gestión de riesgo y simulador de lote |
| `reordenar.py`, `temas.py` | Orden de niveles en la portada y temas de color |
| `progreso.py` | Botón «Marcar como completado» y barra «X de 6» (localStorage `bt-progreso`) |

Los `datos_*.py` sí se pueden reutilizar: arman series de velas con
`serie(tramos, semilla, ...)` y `texto(velas)` las deja en el formato de `data-velas`.
`python datos_inter.py clp_ej` imprime una serie para revisarla.

Las rutas son relativas a la raíz del repo (`pathlib.Path(__file__).resolve().parents[2]`).
