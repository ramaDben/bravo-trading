# Bravo Trading

Sitio estático con la ruta de 6 guías gratuitas de trading de Benjamín Bravo.
Publicado en GitHub Pages: https://ramadben.github.io/bravo-trading/

## Estructura

```
index.html            portada (ruta de niveles, mapa intermercado, suscripción)
guias/                las 6 guías, una por nivel
assets/css/sitio.css  estilos del sitio
assets/js/sitio.js    portada, menú, formularios, simulador de lote
assets/js/velas.js    gráficos de velas animados (zonas, órdenes, marcas, indicadores)
assets/img/           logo
herramientas/         scripts de Python usados para generar las guías (ver su README)
ROADMAP.md            tareas pendientes
```

## Ver el sitio en local

```
python -m http.server 8765 --bind 127.0.0.1
```

y abrir http://127.0.0.1:8765/

## Reglas

- **Cada cambio de CSS o JS sube el `?v=N`** en todas las páginas (`index.html` y `guias/*.html`);
  si no, el navegador sigue mostrando la versión vieja.
- Una guía nueva se arma copiando la anterior, se enlaza desde la guía previa («Siguiente guía»)
  y se abre su nivel en la portada.
- Los gráficos se declaran en el HTML con `data-velas` y las opciones de `velas.js`
  (`data-zonas`, `data-orden`, `data-marcas`, `data-medias`, `data-panel`...).
- Las capturas de MetaTrader de Bravo no se publican.
