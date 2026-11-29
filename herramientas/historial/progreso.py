"""Progreso de la ruta: botón «Marcar como completado» en cada guía, barra «X de 6» en la
portada y estado de cada nivel. Se guarda en el navegador (localStorage «bt-progreso»)."""
import pathlib, re
raiz = pathlib.Path(__file__).resolve().parents[2]
V_VIEJA, V_NUEVA = "?v=14", "?v=15"

GUIAS = {
    "soportes-y-resistencias.html": "01", "tendencia-y-estructura.html": "02",
    "velas-japonesas.html": "03", "indicadores-tecnicos.html": "04",
    "intermercado.html": "05", "gestion-de-riesgo.html": "06",
}


def cambiar(t, viejo, nuevo, n=1):
    assert t.count(viejo) == n, (viejo[:60], t.count(viejo))
    return t.replace(viejo, nuevo)


# --- guías: el bloque de cierre lleva el nivel y el botón ---
for nombre, nivel in GUIAS.items():
    p = raiz / "guias" / nombre
    t = p.read_text(encoding="utf-8")
    t = cambiar(t, '<div class="completado vidrio">', f'<div class="completado vidrio" data-nivel="{nivel}">')
    # el botón va al final del texto del bloque
    t, k = re.subn(r'(<div class="completado vidrio" data-nivel="\d\d">.*?<span class="suave">.*?</span>)',
                   r'\1\n          <button class="boton boton--vidrio marcar" type="button" data-marcar>Marcar como completado</button>',
                   t, count=1, flags=re.S)
    assert k == 1, nombre
    t = cambiar(t, V_VIEJA, V_NUEVA, t.count(V_VIEJA))
    p.write_text(t, encoding="utf-8")

# --- portada: nivel en cada tarjeta y barra general ---
p = raiz / "index.html"
t = p.read_text(encoding="utf-8")
for nombre, nivel in GUIAS.items():
    t, k = re.subn(rf'<a class="(nivel vidrio[^"]*)" href="guias/{re.escape(nombre)}"',
                   rf'<a class="\1" href="guias/{nombre}" data-nivel="{nivel}"', t, count=1)
    assert k == 1, nombre
t = cambiar(t, '''<p>Cada guía es un nivel y se apoya en la anterior. Síguelas en orden: primero dónde reacciona el precio, al final cómo proteger tu cuenta.</p>
      </div>''', '''<p>Cada guía es un nivel y se apoya en la anterior. Síguelas en orden: primero dónde reacciona el precio, al final cómo proteger tu cuenta.</p>
        <div class="ruta-progreso" data-ruta-progreso hidden>
          <div class="progreso__fila"><span>Tu progreso</span><span data-ruta-texto>0 de 6 niveles</span></div>
          <div class="progreso__barra"><i style="--p:0%"></i></div>
          <button class="ruta-progreso__borrar" type="button" data-borrar-progreso hidden>Reiniciar progreso</button>
        </div>
      </div>''')
t = cambiar(t, V_VIEJA, V_NUEVA, t.count(V_VIEJA))
p.write_text(t, encoding="utf-8")

# --- sitio.js ---
p = raiz / "assets/js/sitio.js"
t = p.read_text(encoding="utf-8")
t = cambiar(t, "  /* ---------- Formularios de la maqueta ---------- */", r'''  /* ---------- Progreso de la ruta (se guarda solo en este navegador) ---------- */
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
    const pintarRuta = () => {
      const hechos = leer().filter(n => document.querySelector(`a.nivel[data-nivel="${n}"]`));
      let siguiente = null;
      tarjetas.forEach(a => {
        const n = a.dataset.nivel, hecho = hechos.includes(n);
        const num = a.querySelector(".nivel__num"), fila = a.querySelector(".progreso__fila span"), barra = a.querySelector(".progreso__barra i");
        a.classList.toggle("nivel--hecho", hecho);
        if (num) num.textContent = `NIVEL ${n} · ${hecho ? "✓ COMPLETADO" : "DISPONIBLE"}`;
        if (!hecho && !siguiente) siguiente = a;
        if (fila) fila.textContent = hecho ? "Repasar →" : a === siguiente ? (hechos.length ? "Sigue aquí →" : "Empieza aquí →") : "Leer guía →";
        if (barra) barra.style.setProperty("--p", hecho ? "100%" : "0%");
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

  /* ---------- Formularios de la maqueta ---------- */''')
p.write_text(t, encoding="utf-8")

# --- estilos ---
p = raiz / "assets/css/sitio.css"
t = p.read_text(encoding="utf-8")
t += '''
/* Progreso de la ruta */
.ruta-progreso { max-width: 420px; margin: 22px 0 0; }
.ruta-progreso__borrar { display: block; margin: 10px 0 0; padding: 0; background: none; border: 0; color: var(--tenue); font: 500 .75rem var(--mono); cursor: pointer; text-decoration: underline; }
.ruta-progreso__borrar:hover { color: var(--texto); }
.nivel--hecho { border-color: rgba(34,197,94,.45); }
.nivel--hecho .nivel__num { color: var(--alza); }
.nivel--hecho .progreso__barra i { background: linear-gradient(90deg, #16a34a, var(--alza)); }
.completado .marcar { display: flex; width: fit-content; margin-top: 14px; }
.completado--hecho { border-color: rgba(34,197,94,.45); }
.completado--hecho .marcar { color: var(--alza); border-color: rgba(34,197,94,.45); }
@media (max-width: 760px) { .completado .marcar { width: 100%; justify-content: center; } }
'''
p.write_text(t, encoding="utf-8")
print("listo")
