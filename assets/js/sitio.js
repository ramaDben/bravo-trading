// Bravo Trading v2: demostración de una vela, mapa intermercado y apariciones.
(function () {
  const quieto = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Demostración: así se forma una vela ---------- */
  const lienzo = document.getElementById("grafico");
  if (lienzo) {
    const ctx = lienzo.getContext("2d");
    const fase = document.getElementById("fase");
    const HIST = 6, TICKS = 24, PAUSA = 2800, RITMO = 90;
    const azar = (a, b) => a + Math.random() * (b - a);

    function planear(o) {
      const sube = Math.random() < 0.55;
      const cuerpo = azar(1.2, 2.2);
      const c = sube ? o + cuerpo : o - cuerpo;
      const h = Math.max(o, c) + azar(0.5, 1.1);
      const l = Math.min(o, c) - azar(0.5, 1.1);
      const primeroMax = Math.random() < (sube ? 0.3 : 0.7);
      const ruta = primeroMax ? [o, h, l, c] : [o, l, h, c];
      return { o, h, l, c, sube, ruta, primeroMax };
    }

    // velas previas ya cerradas (contexto, en tono apagado)
    const historia = [];
    let p = 100;
    for (let i = 0; i < HIST; i++) {
      const v = planear(p);
      historia.push({ o: v.o, h: v.h, l: v.l, c: v.c });
      p = v.c;
    }

    let plan, vela, tramo, tick, cerrada, marcas;
    function decir(texto, clase) {
      if (!fase) return;
      fase.textContent = texto;
      fase.style.color = clase === "alza" ? "var(--alza)" : clase === "baja" ? "var(--baja)" : "";
    }
    function empezar() {
      plan = planear(historia[historia.length - 1].c);
      vela = { o: plan.o, h: plan.o, l: plan.o, c: plan.o };
      tramo = 0; tick = 0; cerrada = false; marcas = { max: false, min: false };
      decir("La vela abre: precio de apertura", "");
    }
    function ajustar() {
      const r = lienzo.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      lienzo.width = r.width * dpr; lienzo.height = r.height * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    // dibuja una vela en x con su ancho, la escala de precios y una opacidad
    function dibujarVela(v, { x, ancho, y, alfa }) {
      const color = v.c >= v.o ? "34,197,94" : "244,63,94";
      ctx.strokeStyle = "rgba(" + color + "," + alfa + ")";
      ctx.fillStyle = "rgba(" + color + "," + alfa + ")";
      ctx.lineWidth = ancho > 20 ? 2.5 : 1.5;
      ctx.beginPath(); ctx.moveTo(x, y(v.h)); ctx.lineTo(x, y(v.l)); ctx.stroke();
      const top = y(Math.max(v.o, v.c)), alto = Math.max(Math.abs(y(v.o) - y(v.c)), 2);
      ctx.fillRect(x - ancho / 2, top, ancho, alto);
    }
    function dibujarRejilla(w, h, pad) {
      ctx.strokeStyle = "rgba(255,255,255,.05)"; ctx.lineWidth = 1;
      for (let i = 1; i < 4; i++) {
        const yy = pad + i * (h - pad * 2) / 4;
        ctx.beginPath(); ctx.moveTo(0, yy); ctx.lineTo(w, yy); ctx.stroke();
      }
    }
    // etiquetas de las partes de la vela, separadas para que no se pisen y dentro del lienzo
    function colocarEtiquetas(y, h) {
      const etiquetas = [{ v: vela.o, t: "Apertura", c: "rgba(255,255,255,.85)" }];
      if (marcas.max) etiquetas.push({ v: vela.h, t: "Máximo", c: "#ffb36b" });
      if (marcas.min) etiquetas.push({ v: vela.l, t: "Mínimo", c: "#ffb36b" });
      etiquetas.push({ v: vela.c, t: cerrada ? "Cierre" : "Precio ahora", c: "#ff7a1a", vivo: !cerrada });
      etiquetas.forEach(e => { e.y = y(e.v); e.ly = e.y; });
      etiquetas.sort((a, b) => a.ly - b.ly);
      for (let i = 1; i < etiquetas.length; i++) etiquetas[i].ly = Math.max(etiquetas[i].ly, etiquetas[i - 1].ly + 20);
      const desborde = etiquetas[etiquetas.length - 1].ly - (h - 8);
      if (desborde > 0) etiquetas.forEach(e => { e.ly -= desborde; });
      return etiquetas;
    }
    function pintarEtiquetas(etiquetas, cx) {
      const lx = cx + 64;
      ctx.font = "600 12px Inter, system-ui, sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "middle";
      etiquetas.forEach(e => {
        ctx.strokeStyle = e.c; ctx.lineWidth = 1; ctx.setLineDash([3, 4]);
        ctx.beginPath(); ctx.moveTo(cx - 26, e.y); ctx.lineTo(cx + 40, e.y); ctx.lineTo(lx - 6, e.ly); ctx.stroke();
        ctx.setLineDash([]);
        if (e.vivo) { ctx.fillStyle = e.c; ctx.beginPath(); ctx.arc(cx - 26, e.y, 3.5, 0, Math.PI * 2); ctx.fill(); }
        ctx.fillStyle = e.c; ctx.fillText(e.t, lx, e.ly);
      });
    }
    function dibujar() {
      const w = lienzo.clientWidth, h = lienzo.clientHeight;
      ctx.clearRect(0, 0, w, h);
      const todos = historia.concat([{ h: plan.h, l: plan.l }]);
      const max = Math.max(...todos.map(v => v.h)), min = Math.min(...todos.map(v => v.l));
      const pad = 18, rango = (max - min) || 1;
      const y = q => pad + (max - q) / rango * (h - pad * 2);
      dibujarRejilla(w, h, pad);

      // contexto
      const cx = Math.round(w * 0.56), slot = Math.min(40, (cx - 40) / HIST);
      historia.forEach((v, i) => dibujarVela(v, { x: cx - 34 - (HIST - i) * slot + slot / 2, ancho: slot * 0.55, y, alfa: 0.3 }));

      // vela protagonista con brillo
      ctx.save();
      ctx.shadowColor = vela.c >= vela.o ? "rgba(34,197,94,.55)" : "rgba(244,63,94,.55)";
      ctx.shadowBlur = 18;
      dibujarVela(vela, { x: cx, ancho: 34, y, alfa: 1 });
      ctx.restore();

      pintarEtiquetas(colocarEtiquetas(y, h), cx);
    }
    // fin de un tramo de la ruta: la vela llega a un extremo o cierra
    function cerrarTramo(hasta) {
      vela.c = hasta; vela.h = Math.max(vela.h, hasta); vela.l = Math.min(vela.l, hasta);
      tick = 0; tramo++;
      if (tramo === 1 || tramo === 2) {
        const esMax = (tramo === 1) === plan.primeroMax;
        if (esMax) { marcas.max = true; decir("Marca su máximo: lo más alto que llegó", ""); }
        else { marcas.min = true; decir("Marca su mínimo: lo más bajo que llegó", ""); }
      }
      if (tramo === 3) {
        cerrada = true;
        decir(plan.sube ? "Cierra sobre la apertura: vela alcista" : "Cierra bajo la apertura: vela bajista", plan.sube ? "alza" : "baja");
        setTimeout(() => {
          historia.push({ o: vela.o, h: vela.h, l: vela.l, c: vela.c });
          historia.shift();
          empezar(); dibujar();
        }, PAUSA);
      }
    }
    function latir() {
      if (cerrada) return;
      const desde = plan.ruta[tramo], hasta = plan.ruta[tramo + 1];
      tick++;
      const t = tick / TICKS;
      const suave = t * t * (3 - 2 * t);
      const ruido = Math.sin(Math.PI * t) * azar(-0.35, 0.35);
      vela.c = Math.min(plan.h, Math.max(plan.l, desde + (hasta - desde) * suave + ruido));
      vela.h = Math.max(vela.h, vela.c); vela.l = Math.min(vela.l, vela.c);
      if (tick >= TICKS) cerrarTramo(hasta);
      dibujar();
    }

    empezar();
    if (quieto) { // sin animación: la vela completa con todas sus partes
      vela = { o: plan.o, h: plan.h, l: plan.l, c: plan.c };
      marcas = { max: true, min: true }; cerrada = true;
      decir(plan.sube ? "Vela alcista: apertura, máximo, mínimo y cierre" : "Vela bajista: apertura, máximo, mínimo y cierre", plan.sube ? "alza" : "baja");
    }
    ajustar(); dibujar();
    window.addEventListener("resize", () => { ajustar(); dibujar(); });
    if (!quieto) setInterval(() => { if (!document.hidden) latir(); }, RITMO);
  }

  /* ---------- Mapa intermercado: la relación de cada par, en palabras ---------- */
  const grupo = document.getElementById("correlaciones");
  if (grupo) {
    const pares = [...document.querySelectorAll("#mapa .linea[data-rel]")].map(l => {
      const [x1, y1, x2, y2] = l.getAttribute("d").match(/[\d.]+/g).map(Number);
      return { x: (x1 + x2) / 2, y: (y1 + y2) / 2, juntos: l.dataset.rel === "juntos" };
    });
    const NS = "http://www.w3.org/2000/svg";
    pares.forEach(p => {
      const r = document.createElementNS(NS, "rect");
      r.setAttribute("x", p.x - 42); r.setAttribute("y", p.y - 12);
      r.setAttribute("width", 84); r.setAttribute("height", 24);
      r.setAttribute("rx", 12); r.setAttribute("class", "corr-fondo");
      const t = document.createElementNS(NS, "text");
      t.setAttribute("x", p.x); t.setAttribute("y", p.y + 4); t.setAttribute("class", "corr");
      t.textContent = p.juntos ? "↑↑ juntos" : "↑↓ al revés";
      t.style.fill = p.juntos ? "#2dd4bf" : "#ff9a4d";
      grupo.append(r, t);
    });
    // En celular se recortan los márgenes del mapa y las letras crecen: el fondo de cada
    // etiqueta se ajusta al texto.
    const mapa = document.getElementById("mapa"), movil = matchMedia("(max-width: 640px)");
    const ajustar = () => {
      mapa.setAttribute("viewBox", movil.matches ? "62 16 476 400" : "0 0 600 420");
      grupo.querySelectorAll("text").forEach(t => {
        const b = t.getBBox(), r = t.previousElementSibling;
        if (!b.width) return;
        r.setAttribute("x", b.x - 9); r.setAttribute("y", b.y - 4);
        r.setAttribute("width", b.width + 18); r.setAttribute("height", b.height + 8);
        r.setAttribute("rx", (b.height + 8) / 2);
      });
    };
    ajustar();
    if (document.fonts) document.fonts.ready.then(ajustar);
    movil.addEventListener("change", ajustar);
  }

  /* ---------- Calculadora de lote (guía 06) ---------- */
  document.querySelectorAll("[data-calculadora]").forEach(c => {
    const num = n => parseFloat(c.querySelector(`[name="${n}"]`).value) || 0;
    const ver = (n, x) => { c.querySelector(`[data-ver="${n}"]`).textContent = x; };
    const es = (x, dec) => x.toLocaleString("es-CL", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    const capital = +c.dataset.capital, valor = +c.dataset.valor;
    const calcular = () => {
      const pct = num("pct"), ticks = num("ticks"), riesgo = capital * pct / 100;
      const lote = Math.floor(riesgo / (ticks * valor) * 100) / 100;
      ver("pct", es(pct, 2).replace(/,?0+$/, "") + " %");
      ver("stop", es(ticks, 0) + " ticks (" + es(ticks * 0.01, 1).replace(/,0$/, "") + " USD)");
      ver("riesgo", es(riesgo, 0) + " USD");
      ver("lote", es(lote, 2));
      ver("cuenta", `${es(riesgo, 0)} USD ÷ (${es(ticks, 0)} ticks × ${es(valor, 0)} USD) = ${es(lote, 2)} lotes`);
    };
    c.addEventListener("input", calcular);
    calcular();
  });

  /* ---------- Antes de operar: 7 preguntas y lote ---------- */
  // 7 en sí → 2 %; falla 1 de las preguntas 1-5 → 1 %; fallan 2 → 0,5 %; 3 o más, o la 6 o la 7 → no operar.
  const chequeo = document.querySelector("[data-chequeo]");
  const loteCalc = document.querySelector("[data-lote]");
  if (chequeo) {
    const caja = chequeo.querySelector("[data-veredicto]");
    const titulo = caja.querySelector("[data-veredicto-titulo]");
    const detalle = caja.querySelector("[data-veredicto-detalle]");
    const es = (x, dec) => x.toLocaleString("es-CL", { minimumFractionDigits: dec, maximumFractionDigits: dec });
    let riesgoPct = null;

    const decidir = respuestas => {
      const faltan = respuestas.filter(r => !r).length;
      if (respuestas[5] === "no" || respuestas[6] === "no") return ["no", "Mi regla: no operar", "Sin stop, sin lote o sin un objetivo que valga la pena, yo no entro."];
      const fallas = respuestas.slice(0, 5).filter(r => r === "no").length;
      if (fallas >= 3) return ["no", "Mi regla: no operar", `Fallan ${fallas} de las 5 primeras: la idea no tiene suficiente a favor. Yo esperaría la siguiente.`];
      if (faltan) return ["pendiente", `Te ${faltan === 1 ? "falta 1 pregunta" : `faltan ${faltan} preguntas`}`, "Las 6 y 7 son obligatorias: sin stop ni objetivo, no hay operación."];
      return [
        ["2", "Mi regla: hasta 2 %", "Todo alineado. Aun así, nunca más del 2 %."],
        ["1", "Mi regla: 1 %", "Falta una cosa a favor: el riesgo baja a la mitad."],
        ["0.5", "Mi regla: 0,5 %", "Faltan dos cosas a favor: la idea vale, pero con poca fuerza."],
      ][fallas];
    };

    const num = n => parseFloat(String(loteCalc.querySelector(`[name="${n}"]`).value).replace(",", ".")) || 0;
    const ver = (n, x) => { loteCalc.querySelector(`[data-ver="${n}"]`).textContent = x; };

    const loteVacio = () => {
      ver("pct", caja.dataset.veredicto === "no" ? "no operar" : "responde el chequeo");
      ver("riesgo", "—"); ver("lote", "—");
      ver("cuenta", "riesgo ÷ (ticks × valor del tick) = lote");
    };

    const loteCalculado = (capital, ticks, valor) => {
      const riesgo = capital * riesgoPct / 100;
      const lote = ticks && valor ? Math.floor(riesgo / (ticks * valor) * 100) / 100 : 0;
      ver("pct", es(riesgoPct, riesgoPct % 1 ? 1 : 0) + " %");
      ver("riesgo", es(riesgo, riesgo % 1 ? 2 : 0));
      ver("lote", es(lote, 2));
      ver("cuenta", `${es(riesgo, 2)} ÷ (${es(ticks, 0)} × ${es(valor, 2)}) = ${es(lote, 2)} lotes`);
    };

    const calcularLote = () => {
      if (!loteCalc) return;
      const capital = num("capital"), ticks = num("ticks"), valor = num("valor");
      try { localStorage.setItem("bt-lote", JSON.stringify({ capital, valor })); } catch (e) {}
      if (riesgoPct === null) loteVacio();
      else loteCalculado(capital, ticks, valor);
    };

    const actualizar = () => {
      const respuestas = [1, 2, 3, 4, 5, 6, 7].map(n => (chequeo.querySelector(`[name="p${n}"]:checked`) || {}).value);
      const [estado, t, d] = decidir(respuestas);
      caja.dataset.veredicto = estado;
      titulo.textContent = t;
      detalle.textContent = d;
      riesgoPct = estado === "no" || estado === "pendiente" ? null : parseFloat(estado);
      calcularLote();
    };

    if (loteCalc) {
      try {
        const g = JSON.parse(localStorage.getItem("bt-lote") || "null");
        if (g && g.capital) loteCalc.querySelector('[name="capital"]').value = g.capital;
        if (g && g.valor) loteCalc.querySelector('[name="valor"]').value = g.valor;
      } catch (e) {}
      loteCalc.addEventListener("input", calcularLote);
    }
    chequeo.addEventListener("change", actualizar);
    chequeo.addEventListener("reset", () => setTimeout(actualizar));
    actualizar();
  }

  /* ---------- Aparición al hacer scroll ---------- */
  const obs = "IntersectionObserver" in window ? new IntersectionObserver(entradas => {
    entradas.forEach(e => { if (e.isIntersecting) { e.target.classList.add("visible"); obs.unobserve(e.target); } });
  }, { threshold: 0.15 }) : null;
  document.querySelectorAll(".revelar").forEach(el => obs ? obs.observe(el) : el.classList.add("visible"));

  /* ---------- Guías: barra de lectura e índice activo ---------- */
  const barra = document.getElementById("lectura");
  const enlaces = [...document.querySelectorAll(".indice a")];
  if (barra || enlaces.length) {
    const titulos = enlaces.map(a => document.querySelector(a.getAttribute("href"))).filter(Boolean);
    const alMover = () => {
      const art = document.querySelector(".articulo");
      if (barra && art) {
        const r = art.getBoundingClientRect();
        const avance = Math.min(1, Math.max(0, -r.top / (r.height - innerHeight * 0.6)));
        barra.style.width = (avance * 100).toFixed(1) + "%";
      }
      let actual = titulos[0];
      titulos.forEach(t => { if (t.getBoundingClientRect().top < 140) actual = t; });
      enlaces.forEach(a => a.classList.toggle("activo", actual && a.getAttribute("href") === "#" + actual.id));
    };
    addEventListener("scroll", alMover, { passive: true });
    alMover();
  }

  /* ---------- Progreso de la ruta (se guarda solo en este navegador) ---------- */
  const CLAVE = "bt-progreso", TOTAL = 6;
  const leer = () => {
    try { const v = JSON.parse(localStorage.getItem(CLAVE) || "[]"); return Array.isArray(v) ? v : []; }
    catch (e) { return []; }
  };
  const guardar = v => { try { localStorage.setItem(CLAVE, JSON.stringify(v)); return true; } catch (e) { return false; } };

  // En la guía: el bloque de cierre se marca a mano
  document.querySelectorAll(".completado[data-nivel]").forEach(bloque => {
    const nivel = bloque.dataset.nivel, etiqueta = bloque.querySelector("small"), boton = bloque.querySelector("[data-marcar]");
    if (!boton) return;
    const pintar = () => {
      const hechos = leer(), hecho = hechos.includes(nivel);
      bloque.classList.toggle("completado--hecho", hecho);
      boton.textContent = hecho ? "✓ Completado · desmarcar" : "Marcar como completado";
      boton.setAttribute("aria-pressed", hecho ? "true" : "false");
      if (etiqueta) etiqueta.textContent = !hecho ? `NIVEL ${nivel} · AL TERMINAR, MÁRCALO`
        : hechos.length >= TOTAL ? `RUTA COMPLETA · ${TOTAL} DE ${TOTAL}`
        : `NIVEL ${nivel} COMPLETADO · ${hechos.length} DE ${TOTAL}`;
    };
    boton.addEventListener("click", () => {
      const hechos = leer(), i = hechos.indexOf(nivel);
      if (i >= 0) hechos.splice(i, 1); else hechos.push(nivel);
      if (!guardar(hechos.sort())) boton.textContent = "Tu navegador no deja guardar el progreso";
      else pintar();
    });
    pintar();
  });

  // En la portada: estado de cada nivel y barra general
  const tarjetas = document.querySelectorAll("a.nivel[data-nivel]");
  const ruta = document.querySelector("[data-ruta-progreso]");
  if (tarjetas.length && ruta) {
    // texto del enlace de cada tarjeta: repasar lo hecho, seguir por el primer nivel pendiente
    const textoFila = (hecho, esSiguiente, hayAvance) => {
      if (hecho) return "Repasar →";
      if (!esSiguiente) return "Leer guía →";
      return hayAvance ? "Sigue aquí →" : "Empieza aquí →";
    };
    const pintarTarjeta = (a, hecho, fila) => {
      const num = a.querySelector(".nivel__num"), span = a.querySelector(".progreso__fila span"), barra = a.querySelector(".progreso__barra i");
      a.classList.toggle("nivel--hecho", hecho);
      if (num) num.textContent = `NIVEL ${a.dataset.nivel} · ${hecho ? "✓ COMPLETADO" : "DISPONIBLE"}`;
      if (span) span.textContent = fila;
      if (barra) barra.style.setProperty("--p", hecho ? "100%" : "0%");
    };
    const pintarRuta = () => {
      const hechos = leer().filter(n => document.querySelector(`a.nivel[data-nivel="${n}"]`));
      const siguiente = [...tarjetas].find(a => !hechos.includes(a.dataset.nivel));
      tarjetas.forEach(a => {
        const hecho = hechos.includes(a.dataset.nivel);
        pintarTarjeta(a, hecho, textoFila(hecho, a === siguiente, hechos.length > 0));
      });
      ruta.hidden = false;
      ruta.querySelector("[data-ruta-texto]").textContent = hechos.length >= TOTAL
        ? `¡Ruta completa! ${TOTAL} de ${TOTAL} niveles` : `${hechos.length} de ${TOTAL} niveles completados`;
      ruta.querySelector(".progreso__barra i").style.setProperty("--p", `${Math.round(hechos.length / TOTAL * 100)}%`);
      ruta.querySelector("[data-borrar-progreso]").hidden = hechos.length === 0;
    };
    ruta.querySelector("[data-borrar-progreso]").addEventListener("click", () => { guardar([]); pintarRuta(); });
    addEventListener("pageshow", pintarRuta);  // al volver con «atrás» desde una guía
    pintarRuta();
  }

  /* ---------- Suscripción (formulario de Brevo «Suscripción web bravotrading.me») ---------- */
  // Brevo guarda el correo en la lista «Suscriptores web» y envía la plantilla «Bienvenida: tarjeta». Se prueba solo desde un navegador: un POST por curl responde success pero Brevo lo descarta.
  const BREVO = "https://4ea468fe.sibforms.com/serve/MUIFAAH1qEbFEi8oTJTfW4pAkVt5Vh9N4GeDWdqZTLIAZNhng8K-9x1QhLqYTdUtId8kM369PjcvRr4vmZ9R93wh3sLuL03IAVOfUicoI_AkiFFdjg0iK7K4bswo8LHPXU4hi6K_8K_qVhRqb0Q-r9XnKmcLSvFqhUBO_oocl5SAE3QrVtaEPvWodAlu_rQ-jcIQA9JACcoUxxX4Ew==";
  const AVISO_CORREO = "Revisa tu correo: debe verse como nombre@dominio.cl";
  const AVISO_FALLA = "No pude registrarte. Intenta de nuevo en un rato o escríbeme a contacto@bravotrading.me";
  // nombre@dominio.ext: sin espacios, una sola @ y una extensión de 2 letras o más
  const correoValido = v => /^[^@\s]+@[^@\s.]+(\.[^@\s.]+)*\.[a-z]{2,}$/i.test(v.trim());

  async function enviarSuscripcion(correo, trampa) {
    const datos = new FormData();
    datos.append("EMAIL", correo);
    datos.append("email_address_check", trampa);  // campo trampa: una persona lo deja vacío
    datos.append("locale", "es");
    const r = await fetch(BREVO + "?isAjax=1", { method: "POST", body: datos });
    const j = await r.json().catch(() => ({}));
    return r.ok && j.success !== false;
  }

  document.querySelectorAll("form[data-suscripcion]").forEach(f => {
    const campo = f.querySelector('input[type="email"]');
    const trampa = f.querySelector('input[name="email_address_check"]');
    const boton = f.querySelector('button[type="submit"]');
    const ok = f.parentElement.querySelector(".formulario__ok");
    const error = f.parentElement.querySelector(".formulario__error");
    const avisar = texto => {
      const mal = Boolean(texto);
      campo.setAttribute("aria-invalid", mal ? "true" : "false");
      f.classList.toggle("formulario--error", mal);
      if (error) { error.hidden = !mal; if (mal) error.textContent = texto; }
    };
    campo.addEventListener("input", () => { if (f.classList.contains("formulario--error") && correoValido(campo.value)) avisar(""); });
    f.addEventListener("submit", async e => {
      e.preventDefault();
      if (ok) ok.style.display = "none";
      if (!correoValido(campo.value)) { avisar(AVISO_CORREO); campo.focus(); return; }
      avisar("");
      const texto = boton.textContent;
      boton.disabled = true; boton.textContent = "Enviando…";
      let bien = false;
      try { bien = await enviarSuscripcion(campo.value.trim(), trampa ? trampa.value : ""); } catch { bien = false; }
      boton.disabled = false; boton.textContent = texto;
      if (!bien) { avisar(AVISO_FALLA); return; }
      f.reset();
      if (ok) ok.style.display = "block";
    });
  });
  /* ---------- Medición de visitas (Google Analytics 4, propiedad «bravotrading.me») ---------- */
  // Analytics solo se carga si la persona acepta; la respuesta queda en localStorage («bt-cookies»: si | no).
  const GA_ID = "G-70E5W6MJNL";
  const leerCookies = () => { try { return localStorage.getItem("bt-cookies"); } catch (e) { return null; } };
  const guardarCookies = v => { try { localStorage.setItem("bt-cookies", v); } catch (e) {} };
  let gaCargado = false;
  function cargarAnalytics() {
    if (gaCargado || location.hostname !== "bravotrading.me") return;  // en local o en pruebas no se mide
    gaCargado = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag("js", new Date());
    gtag("config", GA_ID);
    const s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(s);
  }
  function avisoCookies() {
    if (document.querySelector(".cookies")) return;
    const caja = document.createElement("div");
    caja.className = "cookies vidrio";
    caja.setAttribute("role", "dialog");
    caja.setAttribute("aria-label", "Aviso de cookies");
    caja.innerHTML = '<p>Uso Google Analytics para saber cuántas personas visitan el sitio y qué guías leen. ' +
      'No sé quién eres ni vendo tus datos. ¿Lo permites?</p>' +
      '<div class="cookies__botones"><button class="boton boton--vidrio" type="button" data-cookies="no">No, gracias</button>' +
      '<button class="boton boton--naranja" type="button" data-cookies="si">Aceptar</button></div>';
    caja.addEventListener("click", e => {
      const b = e.target.closest("[data-cookies]");
      if (!b) return;
      guardarCookies(b.dataset.cookies);
      caja.remove();
      if (b.dataset.cookies === "si") cargarAnalytics();
      else if (gaCargado) location.reload();  // quien se arrepiente: recargar deja de medir
    });
    document.body.appendChild(caja);
  }
  const eleccion = leerCookies();
  if (eleccion === "si") cargarAnalytics();
  else if (eleccion !== "no") avisoCookies();
  // enlace en el pie para cambiar de opinión
  const pieEnlaces = document.querySelector(".pie__enlaces");
  if (pieEnlaces) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "pie__cookies";
    b.textContent = "Cookies";
    b.addEventListener("click", avisoCookies);
    pieEnlaces.appendChild(b);
  }
})();
