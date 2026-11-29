import pathlib
raiz = pathlib.Path(__file__).resolve().parents[2]
p = raiz / "assets/velas.js"
s = p.read_text(encoding="utf-8")


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)


rep("""  function preparar(svg) {
    const velas = svg.dataset.velas.split(";").map(s => s.trim()).filter(Boolean)
      .map(s => s.split(",").map(Number));""",
"""  // --- indicadores: se calculan sobre los cierres ---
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

  function preparar(svg) {
    const velas = svg.dataset.velas.split(";").map(s => s.trim()).filter(Boolean)
      .map(s => s.split(",").map(Number));
    // data-calentar="N": las N primeras velas solo sirven para calcular los indicadores (no se dibujan)
    const previas = velas.splice(0, Number(svg.dataset.calentar || 0)).map(v => v[3]);
    const N0 = previas.length;
    // medias: data-medias="ema:20; ema:50"; bandas de Bollinger: data-bandas="20:2"
    // panel inferior: data-panel="rsi:14" o "macd:12:26:9" (alto con data-panel-alto)
    const medias = (svg.dataset.medias || "").split(";").map(s => s.trim()).filter(Boolean)
      .map(s => { const [tipo, n] = s.split(":"); return { tipo, n: +n }; });
    const bandas = svg.dataset.bandas ? svg.dataset.bandas.split(":").map(Number) : null;
    const panel = svg.dataset.panel ? (() => { const [tipo, ...p] = svg.dataset.panel.split(":"); return { tipo, p: p.map(Number) }; })() : null;
    const altoPanel = panel ? Number(svg.dataset.panelAlto || 100) : 0;
    const hayInd = !!(medias.length || bandas || panel);
    function calcular(cierres) {
      const r = { medias: medias.map(m => (m.tipo === "sma" ? sma : ema)(cierres, m.n)) };
      if (bandas) {
        const [n, d] = bandas, mid = sma(cierres, n), sd = desv(cierres, n);
        r.bandas = [mid.map((m, i) => m === null ? null : m + d * sd[i]), mid, mid.map((m, i) => m === null ? null : m - d * sd[i])];
      }
      if (panel && panel.tipo === "rsi") r.panel = [rsi(cierres, panel.p[0] || 14)];
      if (panel && panel.tipo === "macd") {
        const [a = 12, b = 26, c = 9] = panel.p, ea = ema(cierres, a), eb = ema(cierres, b);
        const m = ea.map((x, i) => x - eb[i]), s = ema(m, c);
        r.panel = [m, s, m.map((x, i) => x - s[i])];
      }
      return r;
    }
    const final = hayInd ? calcular(previas.concat(velas.map(v => v[3]))) : null;
    const visibles = a => a.slice(N0).filter(x => x !== null);""")

rep("""    const max = Math.max(...velas.map(v => v[1]), ...zonas.map(z => z.b + 1), ...niveles.map(n => n + 0.5));
    const min = Math.min(...velas.map(v => v[2]), ...zonas.map(z => z.a - 1), ...niveles.map(n => n - 0.5));""",
"""    const lineasInd = final ? [...final.medias, ...(final.bandas || [])].flatMap(visibles) : [];
    const max = Math.max(...velas.map(v => v[1]), ...zonas.map(z => z.b + 1), ...niveles.map(n => n + 0.5), ...lineasInd);
    const min = Math.min(...velas.map(v => v[2]), ...zonas.map(z => z.a - 1), ...niveles.map(n => n - 0.5), ...lineasInd);""")

rep("""    svg.setAttribute("viewBox", `0 0 ${ancho} ${alto}`);""",
"""    svg.setAttribute("viewBox", `0 0 ${ancho} ${alto + altoPanel}`);""")

rep("""    // nombres de las zonas, encima de las velas""",
"""    // indicadores: medias y bandas sobre el precio; RSI o MACD en el panel inferior
    const cxI = i => margen + i * paso + paso / 2;
    const ind = { medias: [], bandas: [], panel: [], hist: [] };
    let yP = null;
    if (hayInd) {
      if (bandas) ind.bandas = [0, 1, 2].map(k => { const l = el("polyline", { class: "ind ind-banda" + (k === 1 ? " ind-banda--media" : "") }); svg.appendChild(l); return l; });
      ind.medias = medias.map((_, k) => { const l = el("polyline", { class: "ind ind-media ind-media--" + (k + 1) }); svg.appendChild(l); return l; });
      if (panel) {
        const top = alto + 6, bot = alto + altoPanel - 6;
        svg.appendChild(el("line", { x1: 0, x2: ancho, y1: alto, y2: alto, class: "panel-borde" }));
        const titulo = el("text", { x: margen, y: top + 11, class: "panel-titulo" });
        let lo, hi;
        if (panel.tipo === "rsi") {
          lo = 0; hi = 100;
          titulo.textContent = "RSI " + (panel.p[0] || 14);
        } else {
          const m = Math.max(...final.panel.flatMap(visibles).map(Math.abs)) * 1.15 || 1;
          lo = -m; hi = m;
          titulo.textContent = "MACD " + [panel.p[0] || 12, panel.p[1] || 26, panel.p[2] || 9].join(" ");
        }
        yP = v => top + 16 + (hi - v) / (hi - lo) * (bot - top - 16);
        const nivel = (v, cls, txt) => {
          svg.appendChild(el("line", { x1: 0, x2: ancho - extra, y1: yP(v), y2: yP(v), class: "panel-nivel " + cls }));
          if (txt) { const t = el("text", { x: ancho - extra - 4, y: yP(v) - 3, "text-anchor": "end", class: "panel-texto" }); t.textContent = txt; svg.appendChild(t); }
        };
        if (panel.tipo === "rsi") { nivel(70, "panel-nivel--res", "70"); nivel(50, "", "50"); nivel(30, "panel-nivel--sop", "30"); }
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
    function indicadores(k, precio) {
      if (!hayInd) return;
      const cierres = previas.concat(velas.slice(0, k).map(v => v[3]));
      if (k < velas.length && precio !== null) cierres.push(precio);
      const r = calcular(cierres), n = cierres.length - N0;
      const puntos = (arr, yy) => {
        let p = "";
        for (let i = 0; i < n; i++) { const v = arr[N0 + i]; if (v !== null && v !== undefined) p += cxI(i) + "," + yy(v).toFixed(1) + " "; }
        return p;
      };
      ind.medias.forEach((l, j) => l.setAttribute("points", puntos(r.medias[j], y)));
      ind.bandas.forEach((l, j) => l.setAttribute("points", puntos(r.bandas[j], y)));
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

    // nombres de las zonas, encima de las velas""")

rep("""    const tiempos = piezas.map((v, i) => (v.patron || (orden && i >= orden.vela) ? T_PATRON : T_CONTEXTO));""",
"""    const ritmo = Number(svg.dataset.ritmo || T_CONTEXTO);   // ms por vela de contexto
    const tiempos = piezas.map((v, i) => (v.patron || (orden && i >= orden.vela) ? T_PATRON : ritmo));""")

rep("""    function cuadro(ms) {
      let acum = 0;
      piezas.forEach((v, i) => {
        const t = (ms - acum) / tiempos[i];
        if (t <= 0) ocultar(v); else pintar(v, t);
        acum += tiempos[i];
      });""",
"""    function cuadro(ms) {
      let acum = 0, k = 0, precio = null;
      piezas.forEach((v, i) => {
        const t = (ms - acum) / tiempos[i];
        if (t <= 0) ocultar(v); else {
          pintar(v, t);
          if (t < 1) { k = i; precio = estado(v, t).precio; } else { k = i + 1; precio = null; }
        }
        acum += tiempos[i];
      });
      indicadores(k, precio);
      lineasPanel.forEach(r => { r.g.style.opacity = ms >= fin[r.desde] ? 1 : 0; });""")
p.write_text(s, encoding="utf-8")

css = raiz / "assets/v2.css"
c = css.read_text(encoding="utf-8")
if "Indicadores: medias" not in c:
    c += """
/* Indicadores: medias, bandas y panel inferior (RSI, MACD) */
svg.velas--panel { max-height: 400px; }
.velas .ind { fill: none; stroke-width: 2; stroke-linejoin: round; stroke-linecap: round; }
.velas .ind-media--1 { stroke: var(--naranja); }
.velas .ind-media--2 { stroke: var(--turquesa); }
.velas .ind-media--3 { stroke: #a78bfa; }
.velas .ind-banda { stroke: #93c5fd; stroke-width: 1.4; opacity: .85; }
.velas .ind-banda--media { stroke-dasharray: 5 4; opacity: .6; }
.velas .panel-borde { stroke: rgba(255,255,255,.14); }
.velas .panel-nivel { stroke: rgba(255,255,255,.12); stroke-dasharray: 3 4; }
.velas .panel-nivel--res { stroke: rgba(244,63,94,.55); }
.velas .panel-nivel--sop { stroke: rgba(34,197,94,.55); }
.velas .panel-titulo { font: 700 10px var(--mono); fill: #cbd5e1; letter-spacing: .04em; }
.velas .panel-texto { font: 600 9px var(--mono); fill: var(--tenue); }
.velas .ind-rsi { stroke: #a78bfa; }
.velas .ind-macd { stroke: var(--turquesa); stroke-width: 1.8; }
.velas .ind-senal { stroke: var(--naranja); stroke-width: 1.6; }
.velas .ind-hist--alza { fill: rgba(34,197,94,.45); }
.velas .ind-hist--baja { fill: rgba(244,63,94,.45); }
.velas .panel-linea { stroke-width: 2; transition: opacity .35s; }
.velas .panel-linea.directriz--baja { stroke: var(--baja); }
.velas .panel-linea.directriz--alza { stroke: var(--alza); }
.leyenda { display: flex; flex-wrap: wrap; gap: 14px; margin: 0 0 10px; font: 600 .78rem var(--mono); color: var(--suave); }
.leyenda span::before { content: ""; display: inline-block; width: 16px; height: 3px; border-radius: 2px; margin-right: 6px; vertical-align: middle; background: currentColor; }
.ley--1 { color: var(--naranja); } .ley--2 { color: var(--turquesa); } .ley--3 { color: #a78bfa; } .ley--banda { color: #93c5fd; }
"""
    css.write_text(c, encoding="utf-8")
print("ok")
