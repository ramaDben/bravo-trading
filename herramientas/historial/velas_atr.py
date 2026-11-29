"""velas.js: canal ATR sobre una EMA (data-canal="13:14:1.5" = EMA 13 ± 1,5 × ATR 14)."""
import pathlib
p = pathlib.Path(__file__).resolve().parents[2] / "assets" / "velas.js"
s = p.read_text(encoding="utf-8")


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)


rep("""  function preparar(svg) {""",
"""  function atrF(hl, cs, n) {   // ATR de Wilder; hl = [[máx, mín], ...]
    const r = cs.map(() => null);
    const tr = hl.map(([h, l], i) => i ? Math.max(h - l, Math.abs(h - cs[i - 1]), Math.abs(l - cs[i - 1])) : h - l);
    if (tr.length < n) return r;
    let a = tr.slice(0, n).reduce((x, y) => x + y, 0) / n;
    r[n - 1] = a;
    for (let i = n; i < tr.length; i++) { a = (a * (n - 1) + tr[i]) / n; r[i] = a; }
    return r;
  }

  function preparar(svg) {""")
rep("""    const previas = velas.splice(0, Number(svg.dataset.calentar || 0)).map(v => v[3]);""",
"""    const previasV = velas.splice(0, Number(svg.dataset.calentar || 0));
    const previas = previasV.map(v => v[3]);""")
rep("""    const hayInd = !!(medias.length || bandas || panel);
    function calcular(cierres) {""",
"""    // canal ATR: data-canal="ema:atr:veces"
    const canal = svg.dataset.canal ? svg.dataset.canal.split(":").map(Number) : null;
    const hayInd = !!(medias.length || bandas || panel || canal);
    function calcular(cierres, hl) {""")
rep("""      if (panel && panel.tipo === "rsi") r.panel""",
"""      if (canal) {
        const [ne, na, k] = canal, e = ema(cierres, ne), a = atrF(hl, cierres, na);
        r.canal = [e.map((x, i) => a[i] === null ? null : x + k * a[i]), e.map((x, i) => a[i] === null ? null : x - k * a[i])];
      }
      if (panel && panel.tipo === "rsi") r.panel""")
rep("""    const final = hayInd ? calcular(previas.concat(velas.map(v => v[3]))) : null;""",
"""    const final = hayInd ? calcular(previas.concat(velas.map(v => v[3])), previasV.concat(velas).map(v => [v[1], v[2]])) : null;""")
rep("""    const lineasInd = final ? [...final.medias, ...(final.bandas || [])].flatMap(visibles) : [];""",
"""    const lineasInd = final ? [...final.medias, ...(final.bandas || []), ...(final.canal || [])].flatMap(visibles) : [];""")
rep("""    const ind = { medias: [], bandas: [], panel: [], hist: [] };""",
"""    const ind = { medias: [], bandas: [], canal: [], panel: [], hist: [] };""")
rep("""      ind.medias = medias.map((_, k) =>""",
"""      if (canal) ind.canal = [0, 1].map(() => { const l = el("polyline", { class: "ind ind-canal" }); svg.appendChild(l); return l; });
      ind.medias = medias.map((_, k) =>""")
rep("""    function indicadores(k, precio) {
      if (!hayInd) return;
      const cierres = previas.concat(velas.slice(0, k).map(v => v[3]));
      if (k < velas.length && precio !== null) cierres.push(precio);
      const r = calcular(cierres), n = cierres.length - N0;""",
"""    function indicadores(k, actual) {
      if (!hayInd) return;
      const hechas = previasV.concat(velas.slice(0, k));
      const cierres = hechas.map(v => v[3]), hl = hechas.map(v => [v[1], v[2]]);
      if (k < velas.length && actual) { cierres.push(actual.precio); hl.push([actual.hi, actual.lo]); }
      const r = calcular(cierres, hl), n = cierres.length - N0;""")
rep("""      ind.bandas.forEach((l, j) => l.setAttribute("points", puntos(r.bandas[j], y)));""",
"""      ind.bandas.forEach((l, j) => l.setAttribute("points", puntos(r.bandas[j], y)));
      ind.canal.forEach((l, j) => l.setAttribute("points", puntos(r.canal[j], y)));""")
rep("""      let acum = 0, k = 0, precio = null;""", """      let acum = 0, k = 0, actual = null;""")
rep("""          if (t < 1) { k = i; precio = estado(v, t).precio; } else { k = i + 1; precio = null; }""",
"""          if (t < 1) { k = i; actual = estado(v, t); } else { k = i + 1; actual = null; }""")
rep("""      indicadores(k, precio);""", """      indicadores(k, actual);""")
p.write_text(s, encoding="utf-8")

css = pathlib.Path(__file__).resolve().parents[2] / "assets" / "v2.css"
c = css.read_text(encoding="utf-8")
if "ind-canal" not in c:
    c = c.replace(".velas .ind-banda {", ".velas .ind-canal { stroke: #fbbf24; stroke-width: 1.4; stroke-dasharray: 6 4; opacity: .9; }\n.velas .ind-banda {")
    c = c.replace(".ley--banda { color: #93c5fd; }", ".ley--banda { color: #93c5fd; } .ley--canal { color: #fbbf24; }")
    css.write_text(c, encoding="utf-8")
print("ok")
