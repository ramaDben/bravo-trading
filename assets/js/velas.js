// Dibuja gráficos de velas japonesas a partir de datos y los anima: cada vela se forma
// recorriendo apertura → un extremo → el otro → cierre, como en el mercado.
// Uso: <svg class="velas" data-velas="o,h,l,c; o,h,l,c; ..." data-resalte="2"></svg>
//   data-resalte: cuántas velas finales se enmarcan (el patrón).
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const quieto = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const T_CONTEXTO = 420, T_PATRON = 1800, PAUSA = 3200;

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

  function preparar(svg) {
    const velas = svg.dataset.velas.split(";").map(s => s.trim()).filter(Boolean)
      .map(s => s.split(",").map(Number));
    // data-calentar="N": las N primeras velas solo sirven para calcular los indicadores (no se dibujan)
    const previasV = velas.splice(0, Number(svg.dataset.calentar || 0));
    const previas = previasV.map(v => v[3]);
    const N0 = previas.length;
    // medias: data-medias="ema:20; ema:50"; bandas de Bollinger: data-bandas="20:2"
    // panel inferior: data-panel="rsi:14" o "macd:12:26:9" (alto con data-panel-alto)
    const medias = (svg.dataset.medias || "").split(";").map(s => s.trim()).filter(Boolean)
      .map((s, k) => { const [tipo, n, c] = s.split(":"); return { tipo, n: +n, c: c || k + 1 }; });   // tercer campo opcional: color 1-3
    const bandas = svg.dataset.bandas ? svg.dataset.bandas.split(":").map(Number) : null;
    const panel = svg.dataset.panel ? (() => { const [tipo, ...p] = svg.dataset.panel.split(":"); return { tipo, p: p.map(Number) }; })() : null;
    const altoPanel = panel ? Number(svg.dataset.panelAlto || 100) : 0;
    // canal ATR: data-canal="ema:atr:veces"
    const canal = svg.dataset.canal ? svg.dataset.canal.split(":").map(Number) : null;
    const hayInd = !!(medias.length || bandas || panel || canal);
    function calcular(cierres, hl) {
      const r = { medias: medias.map(m => (m.tipo === "sma" ? sma : ema)(cierres, m.n)) };
      if (bandas) {
        const [n, d] = bandas, mid = sma(cierres, n), sd = desv(cierres, n);
        r.bandas = [mid.map((m, i) => m === null ? null : m + d * sd[i]), mid, mid.map((m, i) => m === null ? null : m - d * sd[i])];
      }
      if (canal) {
        const [ne, na, k] = canal, e = ema(cierres, ne), a = atrF(hl, cierres, na);
        r.canal = [e.map((x, i) => a[i] === null ? null : x + k * a[i]), e.map((x, i) => a[i] === null ? null : x - k * a[i])];
      }
      if (panel && panel.tipo === "rsi") r.panel = [rsi(cierres, panel.p[0] || 14)];
      if (panel && panel.tipo === "macd") {
        const [a = 12, b = 26, c = 9] = panel.p, ea = ema(cierres, a), eb = ema(cierres, b);
        const m = ea.map((x, i) => x - eb[i]), s = ema(m, c);
        r.panel = [m, s, m.map((x, i) => x - s[i])];
      }
      return r;
    }
    const final = hayInd ? calcular(previas.concat(velas.map(v => v[3])), previasV.concat(velas).map(v => [v[1], v[2]])) : null;
    const visibles = a => a.slice(N0).filter(x => x !== null);
    const resalte = Number(svg.dataset.resalte || 0);
    const alto = Number(svg.dataset.alto || 170);
    const paso = Number(svg.dataset.paso || 34);
    const anchoVela = paso * 0.62;
    const margen = 14;

    // orden simulada opcional: data-orden="venta|compra:vela:momento:sl:tp:texto"
    //   vela: índice de la vela donde se entra; momento: 0 a 1 dentro de esa vela (1 = al cierre)
    //   sl y tp pueden ir vacíos; texto (opcional) reemplaza el aviso final: «+…» en verde, «-…» en rojo
    const orden = svg.dataset.orden ? (() => {
      const [lado, vela, momento, sl, tp, texto] = svg.dataset.orden.split(":");
      return { venta: lado === "venta", vela: +vela, momento: +momento,
               sl: sl ? +sl : null, tp: tp ? +tp : null, texto: texto || "" };
    })() : null;
    // marcas opcionales sobre máximos o mínimos: data-marcas="vela:h|l:Texto:alza|baja|neutra; ..."
    const marcas = (svg.dataset.marcas || "").split(";").map(s => s.trim()).filter(Boolean)
      .map(s => { const [i, lado, t, k] = s.split(":"); return { i: +i, arriba: lado === "h", t, k: k || "neutra" }; });
    // líneas de tendencia opcionales: data-lineas="vela1:precio1:vela2:precio2:alza|baja|mal:Texto; ..."
    const lineas = (svg.dataset.lineas || "").split(";").map(s => s.trim()).filter(Boolean)
      .map(s => { const [i1, p1, i2, p2, k, t] = s.split(":"); return { i1: +i1, p1: +p1, i2: +i2, p2: +p2, k: k || "alza", t: t || "" }; });
    const extra = orden ? 70 : 0;   // espacio a la derecha para las etiquetas de la orden
    const sup = (orden ? 24 : 0) + (marcas.length ? 12 : 0);  // espacio arriba (resultado, marcas)
    const inf = marcas.length ? 12 : 0;
    const ancho = margen * 2 + paso * velas.length + extra;

    // zonas opcionales: data-zonas="desde:hasta:Etiqueta:tipo; ..." (tipo: sop | res | rol)
    const zonas = (svg.dataset.zonas || "").split(";").map(s => s.trim()).filter(Boolean)
      .map(s => { const [a, b, t, k] = s.split(":"); return { a: +a, b: +b, t, k: k || "sop" }; });

    const niveles = orden ? [orden.sl, orden.tp].filter(n => n !== null) : [];
    const lineasInd = final ? [...final.medias, ...(final.bandas || []), ...(final.canal || [])].flatMap(visibles) : [];
    const max = Math.max(...velas.map(v => v[1]), ...zonas.map(z => z.b + 1), ...niveles.map(n => n + 0.5), ...lineasInd);
    const min = Math.min(...velas.map(v => v[2]), ...zonas.map(z => z.a - 1), ...niveles.map(n => n - 0.5), ...lineasInd);
    const rango = (max - min) || 1;
    const y = p => margen + sup + (max - p) / rango * (alto - margen * 2 - sup - inf);

    svg.setAttribute("viewBox", `0 0 ${ancho} ${alto + altoPanel}`);
    svg.setAttribute("role", "img");
    if (!svg.hasAttribute("aria-label")) {
      // texto alternativo: etiqueta del lado (si es una comparación) + pie de la figura
      const lado = svg.closest(".lado"), fig = svg.closest("figure");
      const tag = lado && lado.querySelector(".lado__tag, .mini__nombre");
      const pie = fig && fig.querySelector("figcaption");
      const partes = [tag && tag.textContent.trim(), pie && pie.textContent.trim()].filter(Boolean);
      svg.setAttribute("aria-label", "Gráfico de velas de ejemplo" + (partes.length ? ". " + partes.join(". ") : ""));
    }

    if (svg.dataset.rejilla !== "no") {
      for (let i = 1; i < 4; i++) {
        const yy = margen + i * (alto - margen * 2) / 4;
        svg.appendChild(el("line", { x1: 0, x2: ancho, y1: yy, y2: yy, class: "rejilla-linea" }));
      }
    }

    zonas.forEach(z => {
      svg.appendChild(el("rect", { x: 0, y: y(z.b), width: ancho, height: Math.max(y(z.a) - y(z.b), 2), class: "zona zona--" + z.k }));
    });

    let marco = null;
    const desde = velas.length - resalte;
    if (resalte > 0) {
      const sub = velas.slice(desde);
      const top = y(Math.max(...sub.map(v => v[1]))) - 8;
      const bot = y(Math.min(...sub.map(v => v[2]))) + 8;
      marco = el("rect", {
        x: margen + desde * paso + 2, y: top, width: paso * resalte - 4, height: bot - top,
        rx: 8, class: "resalte"
      });
      svg.appendChild(marco);
    }

    const piezas = velas.map(([o, h, l, c], i) => {
      const cx = margen + i * paso + paso / 2;
      const mecha = el("line", { x1: cx, x2: cx, "stroke-width": 1.6 });
      const cuerpo = el("rect", { x: cx - anchoVela / 2, width: anchoVela, rx: 1.5 });
      svg.append(mecha, cuerpo);
      // ruta del precio: la vela alcista suele marcar primero el mínimo; la bajista, el máximo.
      // Un quinto valor la fuerza: 1 = primero el máximo, 0 = primero el mínimo.
      const primero = velas[i][4];
      const ruta = primero === 1 ? [o, h, l, c] : primero === 0 ? [o, l, h, c] : c >= o ? [o, l, h, c] : [o, h, l, c];
      return { o, h, l, c, mecha, cuerpo, ruta, patron: i >= desde && resalte > 0 };
    });

    // indicadores: medias y bandas sobre el precio; RSI o MACD en el panel inferior
    const cxI = i => margen + i * paso + paso / 2;
    const ind = { medias: [], bandas: [], canal: [], panel: [], hist: [] };
    let yP = null;
    if (hayInd) {
      if (bandas) ind.bandas = [0, 1, 2].map(k => { const l = el("polyline", { class: "ind ind-banda" + (k === 1 ? " ind-banda--media" : "") }); svg.appendChild(l); return l; });
      if (canal) ind.canal = [0, 1].map(() => { const l = el("polyline", { class: "ind ind-canal" }); svg.appendChild(l); return l; });
      ind.medias = medias.map(m => { const l = el("polyline", { class: "ind ind-media ind-media--" + m.c }); svg.appendChild(l); return l; });
      if (panel) {
        const top = alto + 6, bot = alto + altoPanel - 6;
        svg.appendChild(el("line", { x1: 0, x2: ancho, y1: alto, y2: alto, class: "panel-borde" }));
        const titulo = el("text", { x: margen, y: top + 11, class: "panel-titulo" });
        let lo, hi;
        if (panel.tipo === "rsi") {
          const vs = visibles(final.panel[0]);   // escala ajustada: siempre muestra 30 y 70
          lo = Math.min(20, Math.min(...vs) - 5); hi = Math.max(80, Math.max(...vs) + 5);
          titulo.textContent = "RSI " + (panel.p[0] || 14);
        } else {
          const vs = final.panel.flatMap(visibles), m = Math.max(...vs.map(Math.abs)) || 1;
          lo = Math.min(0, ...vs) - m * .12; hi = Math.max(0, ...vs) + m * .12;
          titulo.textContent = "MACD " + [panel.p[0] || 12, panel.p[1] || 26, panel.p[2] || 9].join(" ");
        }
        yP = v => top + 16 + (hi - v) / (hi - lo) * (bot - top - 16);
        const nivel = (v, cls, txt) => {
          svg.appendChild(el("line", { x1: 0, x2: ancho - extra, y1: yP(v), y2: yP(v), class: "panel-nivel " + cls }));
          if (txt) { const t = el("text", { x: ancho - extra - 4, y: yP(v) - 3, "text-anchor": "end", class: "panel-texto" }); t.textContent = txt; svg.appendChild(t); }
        };
        if (panel.tipo === "rsi") { nivel(70, "panel-nivel--res", "70"); nivel(50, "panel-nivel--medio", "50"); nivel(30, "panel-nivel--sop", "30"); }
        else {
          nivel(0, "", "0");
          ind.hist = velas.map((_, i) => { const r = el("rect", { x: cxI(i) - anchoVela / 2, width: anchoVela, class: "ind-hist" }); svg.appendChild(r); return r; });
        }
        svg.appendChild(titulo);
        const clases = panel.tipo === "rsi" ? ["ind-rsi"] : ["ind-macd", "ind-senal"];
        ind.panel = clases.map(c => { const l = el("polyline", { class: "ind " + c }); svg.appendChild(l); return l; });
      }
    }
    // líneas en el panel entre dos velas (divergencias): data-panel-lineas="vela1:vela2:alza|baja"
    const lineasPanel = (svg.dataset.panelLineas || "").split(";").map(s => s.trim()).filter(Boolean).map(s => {
      const [i1, i2, k] = s.split(":");
      const v = final.panel[0];
      const l = el("line", { x1: cxI(+i1), y1: yP(v[N0 + +i1]), x2: cxI(+i2), y2: yP(v[N0 + +i2]), class: "panel-linea directriz--" + (k || "baja") });
      svg.appendChild(l);
      return { g: l, desde: Math.max(+i1, +i2) };
    });
    // redibuja los indicadores con el precio en curso de la vela k
    function indicadores(k, actual) {
      if (!hayInd) return;
      const hechas = previasV.concat(velas.slice(0, k));
      const cierres = hechas.map(v => v[3]), hl = hechas.map(v => [v[1], v[2]]);
      if (k < velas.length && actual) { cierres.push(actual.precio); hl.push([actual.hi, actual.lo]); }
      const r = calcular(cierres, hl), n = cierres.length - N0;
      const puntos = (arr, yy) => {
        let p = "";
        for (let i = 0; i < n; i++) { const v = arr[N0 + i]; if (v !== null && v !== undefined) p += cxI(i) + "," + yy(v).toFixed(1) + " "; }
        return p;
      };
      ind.medias.forEach((l, j) => l.setAttribute("points", puntos(r.medias[j], y)));
      ind.bandas.forEach((l, j) => l.setAttribute("points", puntos(r.bandas[j], y)));
      ind.canal.forEach((l, j) => l.setAttribute("points", puntos(r.canal[j], y)));
      ind.panel.forEach((l, j) => l.setAttribute("points", puntos(r.panel[j], yP)));
      ind.hist.forEach((rc, i) => {
        const v = i < n ? r.panel[2][N0 + i] : null;
        if (v === null || v === undefined) { rc.style.opacity = 0; return; }
        rc.style.opacity = 1;
        rc.setAttribute("y", Math.min(yP(v), yP(0)));
        rc.setAttribute("height", Math.max(Math.abs(yP(v) - yP(0)), 1));
        rc.setAttribute("class", "ind-hist " + (v >= 0 ? "ind-hist--alza" : "ind-hist--baja"));
      });
    }

    // nombres de las zonas, encima de las velas y con fondo para que siempre se lean
    // (una zona sin nombre no lleva etiqueta; si el gráfico está oculto, el ancho se mide al mostrarlo)
    const etiquetas = [];
    zonas.filter(z => z.t).forEach(z => {
      const g = el("g", { class: "zona__etiqueta" });
      const fondo = el("rect", { rx: 4, class: "zona__fondo" });
      const t = el("text", { x: 10, y: (y(z.a) + y(z.b)) / 2 + 3.5, class: "zona__texto zona__texto--" + z.k });
      t.textContent = z.t;
      g.append(fondo, t);
      svg.appendChild(g);
      fondo.setAttribute("x", 5); fondo.setAttribute("y", (y(z.a) + y(z.b)) / 2 - 8);
      fondo.setAttribute("height", 16);
      etiquetas.push({ z, t, fondo });
    });
    function medir() {
      etiquetas.forEach(({ z, t, fondo }) => {
        const largo = (t.getComputedTextLength && t.getComputedTextLength()) || z.t.length * 6.2;
        fondo.setAttribute("width", largo + 10);
      });
    }
    medir();

    // líneas de tendencia: pasan por dos puntos y se prolongan hasta el borde derecho
    const cxDe = i => margen + i * paso + paso / 2;
    const trazos = lineas.map(l => {
      const pend = (l.p2 - l.p1) / (l.i2 - l.i1);
      const iFin = velas.length - 0.5;
      const g = el("g", { class: "directriz directriz--" + l.k });
      g.appendChild(el("line", { x1: cxDe(l.i1), y1: y(l.p1), x2: cxDe(iFin), y2: y(l.p1 + pend * (iFin - l.i1)) }));
      if (l.t) {
        // el nombre va entre los dos puntos, del lado libre de la línea (debajo si sube, encima si baja)
        const iMed = (l.i1 + l.i2) / 2;
        const t = el("text", { x: cxDe(iMed), y: y(l.p1 + pend * (iMed - l.i1)) + (pend >= 0 ? 15 : -8), "text-anchor": "middle", class: "directriz__texto" });
        t.textContent = l.t;
        g.appendChild(t);
      }
      svg.appendChild(g);
      return { g, desde: Math.max(l.i1, l.i2) };
    });

    // marcas de estructura sobre los máximos o bajo los mínimos
    const rotulos = marcas.map(m => {
      const [, h, l] = velas[m.i];
      const t = el("text", { x: cxDe(m.i), y: m.arriba ? y(h) - 6 : y(l) + 13, "text-anchor": "middle", class: "marca marca--" + m.k });
      t.textContent = m.t;
      svg.appendChild(t);
      return { t, i: m.i };
    });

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
    function pintar(v, t) {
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

    const ritmo = Number(svg.dataset.ritmo || T_CONTEXTO);   // ms por vela de contexto
    const tiempos = piezas.map((v, i) => (v.patron || (orden && i >= orden.vela) ? T_PATRON : ritmo));
    const total = tiempos.reduce((a, b) => a + b, 0);
    const fin = [];   // momento en que termina cada vela
    tiempos.reduce((a, t, i) => (fin[i] = a + t), 0);

    // la orden: entrada, stop loss (SL) y objetivo (TP); se calcula de antemano si toca uno u otro
    let ord = null;
    if (orden) {
      const fmt = n => n.toFixed(1).replace(".", ",");
      const precioEn = T => {
        let acc = 0;
        for (let i = 0; i < piezas.length; i++) {
          if (T < acc + tiempos[i] || i === piezas.length - 1)
            return { i, p: estado(piezas[i], Math.max(0, (T - acc) / tiempos[i])).precio };
          acc += tiempos[i];
        }
      };
      const tE = tiempos.slice(0, orden.vela).reduce((a, b) => a + b, 0) + orden.momento * tiempos[orden.vela];
      const entrada = precioEn(tE).p;
      let golpe = null;
      for (let T = tE + 4; T <= total && !golpe; T += 4) {
        const { i, p } = precioEn(T);
        if (orden.sl !== null && (orden.venta ? p >= orden.sl : p <= orden.sl)) golpe = { T, i, p: orden.sl, tipo: "sl" };
        else if (orden.tp !== null && (orden.venta ? p <= orden.tp : p >= orden.tp)) golpe = { T, i, p: orden.tp, tipo: "tp" };
      }
      const xE = cxDe(orden.vela), xFin = ancho - extra + 4;
      const g = el("g", { class: "orden" });
      const linea = (p, tipo, texto) => {
        g.appendChild(el("line", { x1: xE, x2: xFin, y1: y(p), y2: y(p), class: "orden__linea orden__linea--" + tipo }));
        g.appendChild(el("rect", { x: xFin + 2, y: y(p) - 8, width: extra - 8, height: 16, rx: 4, class: "orden__fondo orden__fondo--" + tipo }));
        const t = el("text", { x: xFin + 2 + (extra - 8) / 2, y: y(p) + 3.5, class: "orden__texto orden__texto--" + tipo, "text-anchor": "middle" });
        t.textContent = texto;
        g.appendChild(t);
      };
      if (orden.sl !== null) linea(orden.sl, "sl", "SL " + fmt(orden.sl));
      if (orden.tp !== null) linea(orden.tp, "tp", "TP " + fmt(orden.tp));
      linea(entrada, "entrada", (orden.venta ? "Venta " : "Compra ") + fmt(entrada));
      g.appendChild(el("circle", { cx: xE, cy: y(entrada), r: 4.5, class: "orden__punto" }));
      svg.appendChild(g);

      // aviso del resultado: al tocar SL/TP, o al final si la orden no tocó nada y trae texto propio
      let marca = null, aviso = null, tAviso = null;
      if (golpe || orden.texto) {
        let tipo = golpe ? golpe.tipo : "sl";
        let texto = golpe ? (golpe.tipo === "tp" ? "✓ Objetivo alcanzado" : "✕ Stop loss tocado") : "";
        if (orden.texto) {
          const verde = orden.texto[0] === "+";
          tipo = verde ? "tp" : "sl";
          texto = (verde ? "✓ " : "✕ ") + orden.texto.replace(/^[+-]/, "");
        }
        if (golpe) {
          marca = el("circle", { cx: cxDe(golpe.i), cy: y(golpe.p), r: 6, class: "orden__golpe orden__golpe--" + golpe.tipo });
          svg.appendChild(marca);
        }
        aviso = el("g", { class: "orden__aviso" });
        const w = texto.length * 6.6 + 18;
        aviso.appendChild(el("rect", { x: margen, y: 3, width: w, height: 19, rx: 9.5, class: "orden__fondo orden__fondo--" + tipo }));
        const t = el("text", { x: margen + w / 2, y: 16.5, "text-anchor": "middle", class: "orden__texto orden__texto--" + tipo });
        t.textContent = texto;
        aviso.appendChild(t);
        svg.appendChild(aviso);
        tAviso = golpe ? golpe.T : total;
      }
      ord = { g, tE, marca, aviso, tAviso };
    }

    function cuadro(ms) {
      let acum = 0, k = 0, actual = null;
      piezas.forEach((v, i) => {
        const t = (ms - acum) / tiempos[i];
        if (t <= 0) ocultar(v); else {
          pintar(v, t);
          if (t < 1) { k = i; actual = estado(v, t); } else { k = i + 1; actual = null; }
        }
        acum += tiempos[i];
      });
      indicadores(k, actual);
      lineasPanel.forEach(r => { r.g.style.opacity = ms >= fin[r.desde] ? 1 : 0; });
      if (marco) {
        const inicio = total - tiempos.slice(desde).reduce((a, b) => a + b, 0);
        marco.style.opacity = ms >= inicio ? 1 : 0;
      }
      // marcas y líneas aparecen cuando termina de formarse la vela que las define
      rotulos.forEach(r => { r.t.style.opacity = ms >= fin[r.i] ? 1 : 0; });
      trazos.forEach(r => { r.g.style.opacity = ms >= fin[r.desde] ? 1 : 0; });
      if (ord) {
        ord.g.style.opacity = ms >= ord.tE ? 1 : 0;
        const listo = ord.aviso && ms >= ord.tAviso;
        if (ord.aviso) ord.aviso.style.opacity = listo ? 1 : 0;
        if (ord.marca) ord.marca.style.opacity = listo ? 1 : 0;
      }
    }

    if (quieto) { cuadro(total); svg.addEventListener("repetir", medir); return; }
    cuadro(0);

    // anima solo mientras el gráfico está a la vista, y repite tras una pausa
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
    }, { threshold: 0.4 }).observe(svg);
    // «repetir»: vuelve a formar el gráfico desde la primera vela
    svg.addEventListener("repetir", () => { medir(); inicio = null; cuadro(0); });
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
