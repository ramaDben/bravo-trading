// Dibuja gráficos de velas japonesas a partir de datos y los anima: cada vela se forma
// recorriendo apertura → un extremo → el otro → cierre, como en el mercado.
// Uso: <svg class="velas" data-velas="o,h,l,c; o,h,l,c; ..." data-resalte="2"></svg>
//   data-resalte: cuántas velas finales se enmarcan (el patrón).
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const quieto = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const T_CONTEXTO = 420, T_PATRON = 1800, PAUSA = 3200;
  // Los gráficos de una comparación (.lado: «Así no / Así sí», oro / plata) se ven siempre enteros, sin
  // deslizarse, para poder compararlos de un vistazo. Como el dibujo se achica, sus textos crecen en proporción
  // (G.texto) hasta leerse a ~9 px en pantalla.
  const TEXTO_PANTALLA = 0.9, TEXTO_MAX = 3.2;

  function el(tag, attrs) {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    return n;
  }

  // --- indicadores: se calculan sobre los cierres ---
  function ema(xs, n) {
    const k = 2 / (n + 1), r = [];
    xs.forEach((x, i) => r.push(i ? x * k + r[i - 1] * (1 - k) : x));
    return r;
  }
  function sma(xs, n) {
    return xs.map((_, i) => i < n - 1 ? null : xs.slice(i - n + 1, i + 1).reduce((a, b) => a + b, 0) / n);
  }
  function desv(xs, n) {
    return xs.map((_, i) => {
      if (i < n - 1) return null;
      const v = xs.slice(i - n + 1, i + 1), m = v.reduce((a, b) => a + b, 0) / n;
      return Math.sqrt(v.reduce((a, b) => a + (b - m) ** 2, 0) / n);
    });
  }
  function rsi(xs, n) {   // RSI de Wilder
    const r = xs.map(() => null);
    if (xs.length <= n) return r;
    let g = 0, p = 0;
    for (let i = 1; i <= n; i++) { const d = xs[i] - xs[i - 1]; if (d > 0) g += d; else p -= d; }
    g /= n; p /= n;
    r[n] = p === 0 ? 100 : 100 - 100 / (1 + g / p);
    for (let i = n + 1; i < xs.length; i++) {
      const d = xs[i] - xs[i - 1];
      g = (g * (n - 1) + Math.max(d, 0)) / n; p = (p * (n - 1) + Math.max(-d, 0)) / n;
      r[i] = p === 0 ? 100 : 100 - 100 / (1 + g / p);
    }
    return r;
  }

  function atrF(hl, cs, n) {   // ATR de Wilder; hl = [[máx, mín], ...]
    const r = cs.map(() => null);
    const tr = hl.map(([h, l], i) => i ? Math.max(h - l, Math.abs(h - cs[i - 1]), Math.abs(l - cs[i - 1])) : h - l);
    if (tr.length < n) return r;
    let a = tr.slice(0, n).reduce((x, y) => x + y, 0) / n;
    r[n - 1] = a;
    for (let i = n; i < tr.length; i++) { a = (a * (n - 1) + tr[i]) / n; r[i] = a; }
    return r;
  }

  // indicadores pedidos en el gráfico: medias, bandas de Bollinger, canal ATR y panel (RSI o MACD)
  function bandasDe([n, d], cierres) {
    const mid = sma(cierres, n), sd = desv(cierres, n);
    return [mid.map((m, i) => m === null ? null : m + d * sd[i]), mid, mid.map((m, i) => m === null ? null : m - d * sd[i])];
  }
  function canalDe([ne, na, k], cierres, hl) {
    const e = ema(cierres, ne), a = atrF(hl, cierres, na);
    return [e.map((x, i) => a[i] === null ? null : x + k * a[i]), e.map((x, i) => a[i] === null ? null : x - k * a[i])];
  }
  const PANELES = {
    rsi: (p, cierres) => [rsi(cierres, p[0] || 14)],
    macd: (p, cierres) => {
      const [a = 12, b = 26, c = 9] = p, ea = ema(cierres, a), eb = ema(cierres, b);
      const m = ea.map((x, i) => x - eb[i]), s = ema(m, c);
      return [m, s, m.map((x, i) => x - s[i])];
    }
  };
  function calcularIndicadores(cfg, cierres, hl) {
    const r = { medias: cfg.medias.map(m => (m.tipo === "sma" ? sma : ema)(cierres, m.n)) };
    if (cfg.bandas) r.bandas = bandasDe(cfg.bandas, cierres);
    if (cfg.canal) r.canal = canalDe(cfg.canal, cierres, hl);
    if (cfg.panel && PANELES[cfg.panel.tipo]) r.panel = PANELES[cfg.panel.tipo](cfg.panel.p, cierres);
    return r;
  }

  // --- lectura de los data-* del gráfico ---
  // «a:b; c:d» → una entrada por cada parte separada por «;», ya cortada en «:»
  function lista(texto, f) {
    return (texto || "").split(";").map(s => s.trim()).filter(Boolean).map((s, k) => f(s.split(":"), k));
  }
  const numeros = texto => texto ? texto.split(":").map(Number) : null;
  function leerPanel(texto) {
    if (!texto) return null;
    const [tipo, ...p] = texto.split(":");
    return { tipo, p: p.map(Number) };
  }
  // orden simulada: data-orden="venta|compra:vela:momento:sl:tp:texto"
  //   vela: índice de la vela donde se entra; momento: 0 a 1 dentro de esa vela (1 = al cierre)
  //   sl y tp pueden ir vacíos; texto (opcional) reemplaza el aviso final: «+…» en verde, «-…» en rojo
  function leerOrden(texto) {
    if (!texto) return null;
    const [lado, vela, momento, sl, tp, aviso] = texto.split(":");
    return { venta: lado === "venta", vela: +vela, momento: +momento,
             sl: sl ? +sl : null, tp: tp ? +tp : null, texto: aviso || "" };
  }
  function leerDatos(svg) {
    const ds = svg.dataset;
    const velas = ds.velas.split(";").map(s => s.trim()).filter(Boolean).map(s => s.split(",").map(Number));
    const cfg = {
      // medias: data-medias="ema:20; ema:50" (tercer campo opcional: color 1-3)
      medias: lista(ds.medias, ([tipo, n, c], k) => ({ tipo, n: +n, c: c || k + 1 })),
      bandas: numeros(ds.bandas),   // bandas de Bollinger: data-bandas="20:2"
      panel: leerPanel(ds.panel),   // panel inferior: data-panel="rsi:14" o "macd:12:26:9" (alto con data-panel-alto)
      canal: numeros(ds.canal)      // canal ATR: data-canal="ema:atr:veces"
    };
    return {
      svg, velas, cfg,
      // data-calentar="N": las N primeras velas solo sirven para calcular los indicadores (no se dibujan)
      previasV: velas.splice(0, Number(ds.calentar || 0)),
      hayInd: [cfg.medias.length, cfg.bandas, cfg.panel, cfg.canal].some(Boolean),
      altoPanel: cfg.panel ? Number(ds.panelAlto || 100) : 0,
      resalte: Number(ds.resalte || 0),
      alto: Number(ds.alto || 170),
      compacto: !!svg.closest(".lado"),
      paso: Number(ds.paso || 34),
      orden: leerOrden(ds.orden),
      // marcas sobre máximos o mínimos: data-marcas="vela:h|l:Texto:alza|baja|neutra; ..."
      marcas: lista(ds.marcas, ([i, lado, t, k]) => ({ i: +i, arriba: lado === "h", t, k: k || "neutra" })),
      // líneas de tendencia: data-lineas="vela1:precio1:vela2:precio2:alza|baja|mal:Texto; ..."
      lineas: lista(ds.lineas, ([i1, p1, i2, p2, k, t]) => ({ i1: +i1, p1: +p1, i2: +i2, p2: +p2, k: k || "alza", t: t || "" })),
      // zonas: data-zonas="desde:hasta:Etiqueta:tipo; ..." (tipo: sop | res | rol)
      zonas: lista(ds.zonas, ([a, b, t, k]) => ({ a: +a, b: +b, t, k: k || "sop" }))
    };
  }

  // --- medidas: ancho, márgenes y escala de precios ---
  // espacio a la derecha: etiquetas de la orden, nombres de las medias o números del panel
  // escala del texto: cuánto se achica el dibujo de un gráfico compacto al caber en su caja (ancho y alto máximo)
  function escalaTexto(G, base, extra) {
    const caja = G.svg.parentElement.clientWidth;
    if (!G.compacto || !caja) return 1;
    const maxAlto = parseFloat(getComputedStyle(G.svg).maxHeight) || Infinity;
    let k = 1;
    for (let vuelta = 0; vuelta < 2; vuelta++) {
      const esc = Math.min(caja / (base + extra * k), maxAlto / (G.alto + G.altoPanel));
      k = Math.min(TEXTO_MAX, Math.max(1, TEXTO_PANTALLA / esc));
    }
    return k;
  }
  function anchoExtra(G) {
    if (G.orden) return 80;
    if (G.conNombres) return 62;
    return G.cfg.panel ? 30 : 0;
  }
  function espacios(G) {
    const conOrden = !!G.orden, conMarcas = G.marcas.length > 0;
    G.margen = 14;
    G.anchoVela = G.paso * 0.62;
    // nombre de cada media al final de su línea (si hay orden, sus etiquetas ocupan ese lado y basta la leyenda)
    G.conNombres = !conOrden && (G.cfg.medias.length > 0 || !!G.cfg.canal);
    const base = G.margen * 2 + G.paso * G.velas.length;
    G.texto = escalaTexto(G, base, anchoExtra(G));  // escala de los textos dentro del dibujo
    G.svg.style.setProperty("--t", G.texto.toFixed(2));
    G.extra = anchoExtra(G) * G.texto;
    G.sup = ((conOrden ? 24 : 0) + (conMarcas ? 12 : 0)) * G.texto;  // espacio arriba (resultado, marcas)
    G.inf = conMarcas ? 12 * G.texto : 0;
    G.ancho = base + G.extra;
  }
  function escalar(G) {
    espacios(G);
    const { velas, orden, zonas, alto, paso, N0 } = G;
    G.visibles = a => a.slice(N0).filter(x => x !== null);
    const todas = G.previasV.concat(velas), f = G.hayInd
      ? calcularIndicadores(G.cfg, todas.map(v => v[3]), todas.map(v => [v[1], v[2]])) : null;
    G.final = f;
    const niveles = orden ? [orden.sl, orden.tp].filter(n => n !== null) : [];
    const lineasInd = f ? [...f.medias, ...(f.bandas || []), ...(f.canal || [])].flatMap(G.visibles) : [];
    const max = Math.max(...velas.map(v => v[1]), ...zonas.map(z => z.b + 1), ...niveles.map(n => n + 0.5), ...lineasInd);
    const min = Math.min(...velas.map(v => v[2]), ...zonas.map(z => z.a - 1), ...niveles.map(n => n - 0.5), ...lineasInd);
    const rango = (max - min) || 1;
    G.y = p => G.margen + G.sup + (max - p) / rango * (alto - G.margen * 2 - G.sup - G.inf);
    G.cx = i => G.margen + i * paso + paso / 2;
  }

  // --- piezas fijas del gráfico ---
  function rotular(G) {
    const { svg } = G;
    svg.setAttribute("viewBox", `0 0 ${G.ancho} ${G.alto + G.altoPanel}`);
    svg.setAttribute("role", "img");
    if (svg.hasAttribute("aria-label")) return;
    // texto alternativo: etiqueta del lado (si es una comparación) + pie de la figura
    const lado = svg.closest(".lado"), fig = svg.closest("figure");
    const tag = lado && lado.querySelector(".lado__tag, .mini__nombre");
    const pie = fig && fig.querySelector("figcaption");
    const partes = [tag && tag.textContent.trim(), pie && pie.textContent.trim()].filter(Boolean);
    svg.setAttribute("aria-label", "Gráfico de velas de ejemplo" + (partes.length ? ". " + partes.join(". ") : ""));
  }
  function dibujarFondo(G) {
    const { svg, alto, ancho, margen, y } = G;
    if (svg.dataset.rejilla !== "no") {
      for (let i = 1; i < 4; i++) {
        const yy = margen + i * (alto - margen * 2) / 4;
        svg.appendChild(el("line", { x1: 0, x2: ancho, y1: yy, y2: yy, class: "rejilla-linea" }));
      }
    }
    G.zonas.forEach(z => {
      svg.appendChild(el("rect", { x: 0, y: y(z.b), width: ancho, height: Math.max(y(z.a) - y(z.b), 2), class: "zona zona--" + z.k }));
    });
  }
  // marco de las velas finales (el patrón)
  function crearMarco(G) {
    const { velas, resalte, paso, margen, y } = G;
    G.desde = velas.length - resalte;
    if (!(resalte > 0)) return null;
    const sub = velas.slice(G.desde);
    const top = y(Math.max(...sub.map(v => v[1]))) - 8;
    const bot = y(Math.min(...sub.map(v => v[2]))) + 8;
    const marco = el("rect", {
      x: margen + G.desde * paso + 2, y: top, width: paso * resalte - 4, height: bot - top,
      rx: 8, class: "resalte"
    });
    G.svg.appendChild(marco);
    return marco;
  }
  // ruta del precio: la vela alcista suele marcar primero el mínimo; la bajista, el máximo.
  // Un quinto valor la fuerza: 1 = primero el máximo, 0 = primero el mínimo.
  function rutaDe([o, h, l, c, primero]) {
    if (primero === 1) return [o, h, l, c];
    if (primero === 0) return [o, l, h, c];
    return c >= o ? [o, l, h, c] : [o, h, l, c];
  }
  function crearPiezas(G) {
    const { svg, anchoVela, desde, resalte } = G;
    return G.velas.map((v, i) => {
      const [o, h, l, c] = v, cx = G.cx(i);
      const mecha = el("line", { x1: cx, x2: cx, "stroke-width": 1.6 });
      const cuerpo = el("rect", { x: cx - anchoVela / 2, width: anchoVela, rx: 1.5 });
      svg.append(mecha, cuerpo);
      return { o, h, l, c, mecha, cuerpo, ruta: rutaDe(v), patron: i >= desde && resalte > 0 };
    });
  }

  // indicadores: medias y bandas sobre el precio; RSI o MACD en el panel inferior
  function escalaPanel(G) {
    const { final, visibles } = G, panel = G.cfg.panel;
    if (panel.tipo === "rsi") {
      const vs = visibles(final.panel[0]);   // escala ajustada: siempre muestra 30 y 70
      return { lo: Math.min(20, Math.min(...vs) - 5), hi: Math.max(80, Math.max(...vs) + 5), nombre: "RSI " + (panel.p[0] || 14) };
    }
    const vs = final.panel.flatMap(visibles), m = Math.max(...vs.map(Math.abs)) || 1;
    return { lo: Math.min(0, ...vs) - m * .12, hi: Math.max(0, ...vs) + m * .12,
             nombre: "MACD " + [panel.p[0] || 12, panel.p[1] || 26, panel.p[2] || 9].join(" ") };
  }
  function crearPanel(G, ind, linea) {
    const { svg, alto, ancho, extra, margen } = G, rsiPanel = G.cfg.panel.tipo === "rsi";
    const top = alto + 6, bot = alto + G.altoPanel - 6;
    svg.appendChild(el("line", { x1: 0, x2: ancho, y1: alto, y2: alto, class: "panel-borde" }));
    const k = G.texto, titulo = el("text", { x: margen, y: top + 11 * k, class: "panel-titulo" });
    const { lo, hi, nombre } = escalaPanel(G);
    titulo.textContent = nombre;
    const yP = G.yP = v => top + 16 * k + (hi - v) / (hi - lo) * (bot - top - 16 * k);
    const nivel = (v, cls, txt) => {
      svg.appendChild(el("line", { x1: 0, x2: ancho - extra, y1: yP(v), y2: yP(v), class: "panel-nivel panel-nivel--" + cls }));
      // el número va a la derecha, fuera del dibujo, para que la línea del RSI no lo tape
      if (txt) { const t = el("text", { x: ancho - extra + 6 * k, y: yP(v) + 3.5 * k, class: "panel-texto panel-texto--" + cls }); t.textContent = txt; svg.appendChild(t); }
    };
    // zona sombreada sobre 70 (sobrecompra) y bajo 30 (sobreventa)
    const zona = (a, b, cls, txt) => {
      svg.appendChild(el("rect", { x: 0, width: ancho - extra, y: yP(a), height: yP(b) - yP(a), class: "panel-zona panel-zona--" + cls }));
      const t = el("text", { x: ancho - extra - 6 * k, y: (yP(a) + yP(b)) / 2 + 3.5 * k, "text-anchor": "end", class: "panel-texto panel-texto--" + cls });
      t.textContent = txt;
      svg.appendChild(t);
    };
    if (rsiPanel) {
      zona(hi, 70, "res", "Sobrecompra"); zona(30, lo, "sop", "Sobreventa");
      nivel(70, "res", "70"); nivel(50, "medio", "50"); nivel(30, "sop", "30");
      titulo.classList.add("panel-titulo--rsi");
    }
    else {
      nivel(0, "medio", "0");
      ind.hist = G.velas.map((_, i) => { const r = el("rect", { x: G.cx(i) - G.anchoVela / 2, width: G.anchoVela, class: "ind-hist" }); svg.appendChild(r); return r; });
    }
    svg.appendChild(titulo);
    ind.panel = (rsiPanel ? ["ind-rsi"] : ["ind-macd", "ind-senal"]).map(c => linea("ind " + c));
  }
  function crearIndicadores(G) {
    const ind = { medias: [], bandas: [], canal: [], panel: [], hist: [], nombres: [] };
    G.yP = null;
    if (!G.hayInd) return ind;
    const { svg, cfg } = G;
    // cada línea lleva debajo un borde oscuro (ind-fondo) para que se separe de las velas
    const linea = cls => {
      const fondo = el("polyline", { class: "ind-fondo" }), l = el("polyline", { class: cls });
      svg.append(fondo, l);
      l.fondo = fondo;
      return l;
    };
    if (cfg.bandas) ind.bandas = [0, 1, 2].map(k => linea("ind ind-banda" + (k === 1 ? " ind-banda--media" : "")));
    if (cfg.canal) ind.canal = [0, 1].map(() => linea("ind ind-canal"));
    ind.medias = cfg.medias.map(m => linea("ind ind-media ind-media--" + m.c));
    if (cfg.panel) crearPanel(G, ind, linea);
    ind.nombres = crearNombres(G);
    return ind;
  }
  // nombre al final de cada media («EMA 8») y del canal; sigue a la línea mientras se dibuja
  function crearNombres(G) {
    if (!G.conNombres) return [];
    const nombre = (texto, cls, serie) => {
      const t = el("text", { class: "ind-nombre " + cls });
      t.textContent = texto;
      G.svg.appendChild(t);
      return { t, serie };
    };
    const todos = G.cfg.medias.map((m, j) => nombre(m.tipo.toUpperCase() + " " + m.n, "ind-nombre--" + m.c, ["medias", j]));
    if (G.cfg.canal) todos.push(nombre("Canal ATR", "ind-nombre--canal", ["canal", 0]));
    return todos;
  }
  function moverNombres(G, nombres, r, n) {
    if (!nombres.length) return;
    // con menos de 3 velas todavía no hay línea que nombrar
    nombres.forEach(o => { o.t.style.opacity = n < 3 ? 0 : 1; });
    if (n < 3) return;
    const k = G.texto, x = G.cx(n - 1) + G.anchoVela / 2 + 5 * k;
    const pos = nombres.map(o => ({ o, v: r[o.serie[0]][o.serie[1]][G.N0 + n - 1] }))
      .filter(p => p.v !== null && p.v !== undefined)
      .map(p => ({ o: p.o, y: G.y(p.v) + 3.5 * k })).sort((a, b) => a.y - b.y);
    // si dos nombres quedan encima uno del otro, se separan 11 px (en la escala del texto)
    pos.forEach((p, i) => { if (i && p.y - pos[i - 1].y < 11 * k) p.y = pos[i - 1].y + 11 * k; });
    pos.forEach(p => { p.o.t.setAttribute("x", x); p.o.t.setAttribute("y", p.y.toFixed(1)); });
  }
  // líneas en el panel entre dos velas (divergencias): data-panel-lineas="vela1:vela2:alza|baja"
  function crearLineasPanel(G) {
    return lista(G.svg.dataset.panelLineas, ([i1, i2, k]) => {
      const v = G.final.panel[0], yP = G.yP;
      const l = el("line", { x1: G.cx(+i1), y1: yP(v[G.N0 + +i1]), x2: G.cx(+i2), y2: yP(v[G.N0 + +i2]), class: "panel-linea directriz--" + (k || "baja") });
      G.svg.appendChild(l);
      return { g: l, desde: Math.max(+i1, +i2) };
    });
  }
  // redibuja los indicadores con el precio en curso de la vela k
  function puntos(G, arr, yy, n) {
    let p = "";
    for (let i = 0; i < n; i++) { const v = arr[G.N0 + i]; if (v !== null && v !== undefined) p += G.cx(i) + "," + yy(v).toFixed(1) + " "; }
    return p;
  }
  function pintarHist(G, hist, r, n) {
    const yP = G.yP;
    hist.forEach((rc, i) => {
      const v = i < n ? r.panel[2][G.N0 + i] : null;
      if (v === null || v === undefined) { rc.style.opacity = 0; return; }
      rc.style.opacity = 1;
      rc.setAttribute("y", Math.min(yP(v), yP(0)));
      rc.setAttribute("height", Math.max(Math.abs(yP(v) - yP(0)), 1));
      rc.setAttribute("class", "ind-hist " + (v >= 0 ? "ind-hist--alza" : "ind-hist--baja"));
    });
  }
  function actualizarIndicadores(G, ind, k, actual) {
    if (!G.hayInd) return;
    const hechas = G.previasV.concat(G.velas.slice(0, k));
    const cierres = hechas.map(v => v[3]), hl = hechas.map(v => [v[1], v[2]]);
    if (k < G.velas.length && actual) { cierres.push(actual.precio); hl.push([actual.hi, actual.lo]); }
    const r = calcularIndicadores(G.cfg, cierres, hl), n = cierres.length - G.N0;
    const trazar = (lineas, datos, yy) => lineas.forEach((l, j) => {
      const p = puntos(G, datos[j], yy, n);
      l.setAttribute("points", p);
      l.fondo.setAttribute("points", p);
    });
    trazar(ind.medias, r.medias, G.y);
    trazar(ind.bandas, r.bandas, G.y);
    trazar(ind.canal, r.canal, G.y);
    trazar(ind.panel, r.panel, G.yP);
    pintarHist(G, ind.hist, r, n);
    moverNombres(G, ind.nombres, r, n);
  }

  // nombres de las zonas, encima de las velas y con fondo para que siempre se lean
  // (una zona sin nombre no lleva etiqueta; si el gráfico está oculto, el ancho se mide al mostrarlo)
  function crearEtiquetas(G) {
    const { svg, y } = G, k = G.texto, etiquetas = [];
    G.zonas.filter(z => z.t).forEach(z => {
      const g = el("g", { class: "zona__etiqueta" });
      const fondo = el("rect", { rx: 4, class: "zona__fondo" });
      const t = el("text", { x: 5 + 5 * k, y: (y(z.a) + y(z.b)) / 2 + 3.5 * k, class: "zona__texto zona__texto--" + z.k });
      t.textContent = z.t;
      g.append(fondo, t);
      svg.appendChild(g);
      fondo.setAttribute("x", 5); fondo.setAttribute("y", (y(z.a) + y(z.b)) / 2 - 8 * k);
      fondo.setAttribute("height", 16 * k);
      etiquetas.push({ z, t, fondo });
    });
    return () => etiquetas.forEach(({ z, t, fondo }) => {
      const largo = (t.getComputedTextLength && t.getComputedTextLength()) || z.t.length * 6.2 * k;
      fondo.setAttribute("width", largo + 10 * k);
    });
  }
  // líneas de tendencia: pasan por dos puntos y se prolongan hasta el borde derecho
  function crearTrazos(G) {
    const { svg, y, cx } = G;
    return G.lineas.map(l => {
      const pend = (l.p2 - l.p1) / (l.i2 - l.i1);
      const iFin = G.velas.length - 0.5;
      const g = el("g", { class: "directriz directriz--" + l.k });
      g.appendChild(el("line", { x1: cx(l.i1), y1: y(l.p1), x2: cx(iFin), y2: y(l.p1 + pend * (iFin - l.i1)) }));
      if (l.t) {
        // el nombre va entre los dos puntos, del lado libre de la línea (debajo si sube, encima si baja)
        const iMed = (l.i1 + l.i2) / 2;
        const t = el("text", { x: cx(iMed), y: y(l.p1 + pend * (iMed - l.i1)) + (pend >= 0 ? 15 : -8) * G.texto, "text-anchor": "middle", class: "directriz__texto" });
        t.textContent = l.t;
        g.appendChild(t);
      }
      svg.appendChild(g);
      return { g, desde: Math.max(l.i1, l.i2) };
    });
  }
  // marcas de estructura sobre los máximos o bajo los mínimos
  function crearRotulos(G) {
    return G.marcas.map(m => {
      const [, h, l] = G.velas[m.i];
      const t = el("text", { x: G.cx(m.i), y: m.arriba ? G.y(h) - 6 * G.texto : G.y(l) + 13 * G.texto, "text-anchor": "middle", class: "marca marca--" + m.k });
      t.textContent = m.t;
      G.svg.appendChild(t);
      return { t, i: m.i };
    });
  }

  // --- formación de cada vela ---
  // precio, máximo y mínimo de una vela en el punto t (0 a 1) de su formación
  function estado(v, t) {
    let precio = v.o, hi = v.o, lo = v.o;
    const tramos = 3, pos = Math.min(t, 1) * tramos;
    for (let k = 0; k < tramos; k++) {
      const a = v.ruta[k], b = v.ruta[k + 1];
      const u = Math.max(0, Math.min(1, pos - k));
      const s = u * u * (3 - 2 * u);
      const p = a + (b - a) * s;
      if (pos >= k) { hi = Math.max(hi, p); lo = Math.min(lo, p); precio = p; }
    }
    if (t >= 1) { precio = v.c; hi = v.h; lo = v.l; }
    return { precio, hi, lo };
  }
  // dibuja una vela en el punto t de su formación
  function pintarVela(v, t, y) {
    const { precio, hi, lo } = estado(v, t);
    const cls = precio >= v.o ? "up" : "down";
    v.mecha.setAttribute("class", "mecha " + cls);
    v.mecha.setAttribute("y1", y(hi)); v.mecha.setAttribute("y2", y(lo));
    v.cuerpo.setAttribute("class", cls + (t < 1 ? " formando" : ""));
    v.cuerpo.setAttribute("y", y(Math.max(v.o, precio)));
    v.cuerpo.setAttribute("height", Math.max(Math.abs(y(v.o) - y(precio)), 1.6));
    v.mecha.style.opacity = v.cuerpo.style.opacity = 1;
  }
  function ocultar(v) { v.mecha.style.opacity = v.cuerpo.style.opacity = 0; }
  // pinta las velas en el instante ms; devuelve la vela en curso (k) y su estado
  function avanzar(piezas, tiempos, ms, y) {
    let acum = 0, k = 0, actual = null;
    piezas.forEach((v, i) => {
      const t = (ms - acum) / tiempos[i];
      if (t <= 0) ocultar(v); else {
        pintarVela(v, t, y);
        if (t < 1) { k = i; actual = estado(v, t); } else { k = i + 1; actual = null; }
      }
      acum += tiempos[i];
    });
    return { k, actual };
  }
  const ver = (nodo, si) => { nodo.style.opacity = si ? 1 : 0; };

  // --- la orden: entrada, stop loss (SL) y objetivo (TP); se calcula de antemano si toca uno u otro ---
  const fmt = n => n.toFixed(1).replace(".", ",");
  function precioEn(piezas, tiempos, T) {
    let acc = 0;
    for (let i = 0; i < piezas.length; i++) {
      if (T < acc + tiempos[i] || i === piezas.length - 1)
        return { i, p: estado(piezas[i], Math.max(0, (T - acc) / tiempos[i])).precio };
      acc += tiempos[i];
    }
  }
  function toca(orden, p) {
    if (orden.sl !== null && (orden.venta ? p >= orden.sl : p <= orden.sl)) return "sl";
    if (orden.tp !== null && (orden.venta ? p <= orden.tp : p >= orden.tp)) return "tp";
    return null;
  }
  function buscarGolpe(orden, en, tE, total) {
    for (let T = tE + 4; T <= total; T += 4) {
      const { i, p } = en(T), tipo = toca(orden, p);
      if (tipo) return { T, i, p: orden[tipo], tipo };
    }
    return null;
  }
  function dibujarOrden(G, entrada) {
    const { orden, extra, y } = G, k = G.texto, xE = G.cx(orden.vela), xFin = G.ancho - extra + 4;
    const g = el("g", { class: "orden" });
    const linea = (p, tipo, texto) => {
      g.appendChild(el("line", { x1: xE, x2: xFin, y1: y(p), y2: y(p), class: "orden__linea orden__linea--" + tipo }));
      g.appendChild(el("rect", { x: xFin + 2, y: y(p) - 8 * k, width: extra - 8, height: 16 * k, rx: 4, class: "orden__fondo orden__fondo--" + tipo }));
      const t = el("text", { x: xFin + 2 + (extra - 8) / 2, y: y(p) + 3.5 * k, class: "orden__texto orden__texto--" + tipo, "text-anchor": "middle" });
      t.textContent = texto;
      g.appendChild(t);
    };
    if (orden.sl !== null) linea(orden.sl, "sl", "SL " + fmt(orden.sl));
    if (orden.tp !== null) linea(orden.tp, "tp", "TP " + fmt(orden.tp));
    linea(entrada, "entrada", (orden.venta ? "Venta " : "Compra ") + fmt(entrada));
    g.appendChild(el("circle", { cx: xE, cy: y(entrada), r: 4.5 * k, class: "orden__punto" }));
    G.svg.appendChild(g);
    return g;
  }
  // texto del aviso: el propio de la orden («+…» en verde, «-…» en rojo) o el del SL/TP tocado
  function textoAviso(orden, golpe) {
    if (orden.texto) {
      const verde = orden.texto[0] === "+";
      return { tipo: verde ? "tp" : "sl", texto: (verde ? "✓ " : "✕ ") + orden.texto.replace(/^[+-]/, "") };
    }
    return { tipo: golpe.tipo, texto: golpe.tipo === "tp" ? "✓ Objetivo alcanzado" : "✕ Stop loss tocado" };
  }
  // aviso del resultado: al tocar SL/TP, o al final si la orden no tocó nada y trae texto propio
  function crearAviso(G, golpe, total) {
    const { svg, margen, y } = G, k = G.texto;
    if (!golpe && !G.orden.texto) return { marca: null, aviso: null, tAviso: null };
    const { tipo, texto } = textoAviso(G.orden, golpe);
    let marca = null;
    if (golpe) {
      marca = el("circle", { cx: G.cx(golpe.i), cy: y(golpe.p), r: 6 * k, class: "orden__golpe orden__golpe--" + golpe.tipo });
      svg.appendChild(marca);
    }
    const aviso = el("g", { class: "orden__aviso" });
    const w = (texto.length * 6.6 + 18) * k;
    aviso.appendChild(el("rect", { x: margen, y: 3 * k, width: w, height: 19 * k, rx: 9.5 * k, class: "orden__fondo orden__fondo--" + tipo }));
    const t = el("text", { x: margen + w / 2, y: 16.5 * k, "text-anchor": "middle", class: "orden__texto orden__texto--" + tipo });
    t.textContent = texto;
    aviso.appendChild(t);
    svg.appendChild(aviso);
    return { marca, aviso, tAviso: golpe ? golpe.T : total };
  }
  function crearOrden(G, piezas, tiempos, total) {
    const { orden } = G, en = T => precioEn(piezas, tiempos, T);
    const tE = tiempos.slice(0, orden.vela).reduce((a, b) => a + b, 0) + orden.momento * tiempos[orden.vela];
    const entrada = en(tE).p;
    const golpe = buscarGolpe(orden, en, tE, total);
    const g = dibujarOrden(G, entrada);
    return { g, tE, ...crearAviso(G, golpe, total) };
  }
  function verOrden(ord, ms) {
    ver(ord.g, ms >= ord.tE);
    const listo = !!ord.aviso && ms >= ord.tAviso;
    if (ord.aviso) ver(ord.aviso, listo);
    if (ord.marca) ver(ord.marca, listo);
  }

  // anima solo mientras el gráfico está a la vista, y repite tras una pausa
  function animar(svg, cuadro, total, medir) {
    if (quieto) { cuadro(total); svg.addEventListener("repetir", medir); return; }
    cuadro(0);
    let visible = false, inicio = null, rafId = null;
    function bucle(ahora) {
      if (inicio === null) inicio = ahora;
      const ms = ahora - inicio;
      cuadro(Math.min(ms, total));
      if (ms >= total + PAUSA) inicio = ahora;
      rafId = visible ? requestAnimationFrame(bucle) : null;
    }
    new IntersectionObserver(([e]) => {
      visible = e.isIntersecting;
      if (visible && rafId === null) { inicio = null; rafId = requestAnimationFrame(bucle); }
    }, { threshold: 0.4 }).observe(svg.parentElement);  // el marco: en celular el gráfico es más ancho que la pantalla
    // «repetir»: vuelve a formar el gráfico desde la primera vela
    svg.addEventListener("repetir", () => { medir(); inicio = null; cuadro(0); });
  }

  // En celular los gráficos anchos no se achican hasta volverse ilegibles: mantienen un tamaño mínimo
  // (CSS, con --vb-ancho) y se deslizan de lado. Abren mostrando las últimas velas, donde está la acción.
  function enmarcar(G) {
    const { svg } = G;
    if (G.compacto) { svg.classList.add("velas--compacto"); return; }
    const marco = document.createElement("div");
    marco.className = "velas-marco";
    svg.style.setProperty("--vb-ancho", G.ancho);
    svg.replaceWith(marco);
    marco.appendChild(svg);
    const aviso = document.createElement("p");
    aviso.className = "velas-desliza";
    aviso.textContent = "← Desliza para ver las velas anteriores";
    marco.after(aviso);
    const alFinal = () => {
      const desborda = marco.scrollWidth > marco.clientWidth + 2;
      aviso.hidden = !desborda;
      if (desborda && !marco.dataset.movido) marco.scrollLeft = marco.scrollWidth;
    };
    marco.addEventListener("scroll", () => { if (marco.scrollLeft + marco.clientWidth < marco.scrollWidth - 2) marco.dataset.movido = "1"; }, { passive: true });
    addEventListener("resize", alFinal);
    new IntersectionObserver(([e]) => { if (e.isIntersecting) alFinal(); }).observe(marco);
    alFinal();
  }

  function preparar(svg) {
    const G = leerDatos(svg);
    G.N0 = G.previasV.length;
    escalar(G);
    rotular(G);
    enmarcar(G);
    dibujarFondo(G);
    const marco = crearMarco(G);
    const piezas = crearPiezas(G);
    const ind = crearIndicadores(G);
    const lineasPanel = crearLineasPanel(G);
    const medir = crearEtiquetas(G);
    medir();
    const trazos = crearTrazos(G);
    const rotulos = crearRotulos(G);

    const ritmo = Number(svg.dataset.ritmo || T_CONTEXTO);   // ms por vela de contexto
    const tiempos = piezas.map((v, i) => (v.patron || (G.orden && i >= G.orden.vela) ? T_PATRON : ritmo));
    const total = tiempos.reduce((a, b) => a + b, 0);
    const fin = [];   // momento en que termina cada vela
    tiempos.reduce((a, t, i) => (fin[i] = a + t), 0);
    const inicioMarco = total - tiempos.slice(G.desde).reduce((a, b) => a + b, 0);
    const ord = G.orden ? crearOrden(G, piezas, tiempos, total) : null;

    // marcas y líneas aparecen cuando termina de formarse la vela que las define
    const cuadro = ms => {
      const { k, actual } = avanzar(piezas, tiempos, ms, G.y);
      actualizarIndicadores(G, ind, k, actual);
      lineasPanel.forEach(r => ver(r.g, ms >= fin[r.desde]));
      if (marco) ver(marco, ms >= inicioMarco);
      rotulos.forEach(r => ver(r.t, ms >= fin[r.i]));
      trazos.forEach(r => ver(r.g, ms >= fin[r.desde]));
      if (ord) verOrden(ord, ms);
    };
    animar(svg, cuadro, total, medir);
  }

  document.querySelectorAll("svg[data-velas]").forEach(preparar);

  // Selector de estilos de la maqueta v1: cambia data-tema y lo recuerda entre páginas.
  const botones = document.querySelectorAll(".probador button");
  function marcar() {
    const actual = document.documentElement.dataset.tema || "";
    botones.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.tema === actual)));
  }
  botones.forEach(b => b.addEventListener("click", () => {
    const t = b.dataset.tema;
    if (t) document.documentElement.dataset.tema = t;
    else delete document.documentElement.dataset.tema;
    try { localStorage.setItem("bt-tema", t); } catch (e) {}
    marcar();
  }));
  marcar();

  // Formularios de la maqueta v1 (la v2 los maneja en sitio.js).
  if (!document.querySelector('script[src*="sitio.js"]')) {
    document.querySelectorAll("form[data-maqueta]").forEach(f => {
      f.addEventListener("submit", e => {
        e.preventDefault();
        const ok = f.parentElement.querySelector(".formulario__ok");
        if (ok) ok.style.display = "block";
      });
    });
  }
})();
