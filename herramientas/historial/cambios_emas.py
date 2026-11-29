"""Guía 04: EMAs de Bravo (8, 13 y 100) y RSI que arranca cerca de 50."""
import pathlib, re
S = pathlib.Path(__file__).parent

# --- datos ---
p = S / "datos_ind.py"; t = p.read_text(encoding="utf-8")
t, n = re.subn(r'E\["rsi_tend"\] = serie\(.*\)\n',
               'E["rsi_tend"] = serie([(40, 0.0), (7, 0.0), (5, 0.8), (3, -0.75), (5, 0.8), (3, -0.75), (5, 0.8), (3, -0.7), (3, 0.8)], 5, ruido=0.3)\n', t); assert n == 1
t, n = re.subn(r'E\["rsi_div"\] = serie\(.*\)\n',
               'E["rsi_div"] = serie([(40, 0.0), (6, 0.0), (6, 1.1), (4, -0.9), (7, 0.55), (3, -0.4), (3, 0.5), (6, -1.0)], 21, ruido=0.25)\n', t); assert n == 1
if 'E["ema100"]' not in t:
    t = t.replace('\nif __name__ == "__main__":',
                  '# 8. EMA 100 como zona de reacción (5 minutos): necesita 120 velas de cálculo\n'
                  'E["ema100"] = serie([(120, 0.03), (6, 0.35), (5, -0.5), (3, 0.0), (9, 0.6)], 8, ruido=0.3)\n'
                  'CALS = {"ema100": 120}\n\nif __name__ == "__main__":')
p.write_text(t, encoding="utf-8")

# --- guía ---
p = S / "crear_ind.py"; t = p.read_text(encoding="utf-8")


def rep(a, b):
    global t
    assert t.count(a) == 1, a[:70]
    t = t.replace(a, b)


rep('EMAS = (("1", "EMA 20"), ("2", "EMA 50"))', 'EMAS = (("1", "EMA 8"), ("2", "EMA 13"))\nEMAS3 = EMAS + (("3", "EMA 100"),)')
rep('    return d.E[clave][:CAL + hasta + 1], CAL + desde',
    '    c = getattr(d, "CALS", {}).get(clave, CAL)\n    return d.E[clave][:c + hasta + 1], c + desde')
# error RSI (nuevos índices)
rep('gerr("rsi_tend", 6, 21, "rsi:14", panel_alto=150, orden=orden("venta", 12, 6, 107))',
    'gerr("rsi_tend", 5, 20, "rsi:14", panel_alto=150, orden=orden("venta", 11, 5, 105))')
rep('gerr("rsi_tend", 6, 21, "rsi:14", panel_alto=150, orden=orden("compra", 16, 6, 103.2, 107.8))',
    'gerr("rsi_tend", 5, 20, "rsi:14", panel_alto=150, orden=orden("compra", 15, 5, 101.4, 105.6))')
# error EMAs
rep('''    caso("Comprar porque el precio está sobre las medias en un lateral",
         (gerr("ema_lat", 8, 23, medias="ema:20; ema:50", orden=orden("compra", 17, 8, 101)),
          "Las medias están planas y el precio las cruza una y otra vez, pero compras porque «está sobre la EMA». Compraste en el techo del rango y <strong>toca tu stop</strong>.", leyenda(*EMAS)),
         (gerr("ema_tend", 11, 26, medias="ema:20; ema:50", orden=orden("compra", 20, 11, 102, 106.5)),
          "Las medias tienen pendiente y están ordenadas (la EMA 20 sobre la EMA 50). Compras cuando el precio retrocede a la EMA 20 y rebota, y llegas al <strong>objetivo</strong>.", leyenda(*EMAS))),''',
    '''    caso("Comprar el cruce de las EMA en un lateral",
         (gerr("ema_lat", 6, 23, medias="ema:8; ema:13", orden=orden("compra", 14, 6, 100.9)),
          "El mercado no tiene dirección, pero la EMA 8 cruza sobre la 13 y compras. En un lateral las medias se cruzan todo el tiempo: el precio vuelve a bajar y <strong>toca tu stop</strong>.", leyenda(*EMAS)),
         (gerr("ema100", 4, 22, medias="ema:8; ema:13; ema:100", orden=orden("compra", 17, 4, 99.8, 104.8)),
          "El precio retrocede hasta la EMA 100 y reacciona. Compras cuando la EMA 8 vuelve a cruzar sobre la 13, con el stop bajo la zona, y llegas al <strong>objetivo</strong>.", leyenda(*EMAS3))),''')

# sección de medias
a = t.index('      <h2 id="medias">'); b = t.index('      <h2 id="rsi">')
t = t[:a] + '''      <h2 id="medias">Medias móviles exponenciales (EMA)</h2>
      <p>Una <strong>media móvil</strong> es el promedio de los últimos cierres, recalculado en cada vela. La <strong>exponencial (EMA)</strong> le da más peso a las velas recientes, así que reacciona antes que la media simple. Es la que uso siempre, y trabajo con tres:</p>
      <ul>
        <li><strong>EMA 8 y EMA 13:</strong> las rápidas. Siguen al precio de cerca y muestran el impulso de corto plazo. Mientras la 8 va sobre la 13, el impulso es alcista; cuando la cruza hacia abajo, se frena o se da vuelta.</li>
        <li><strong>EMA 100:</strong> la lenta. En el gráfico de 5 minutos la uso como <strong>zona importante de reacción</strong>: cuando el precio llega a ella, suele frenarse y rebotar, igual que en un soporte o una resistencia.</li>
      </ul>
      <figure class="figura vidrio">
        {leyenda(*EMAS)}
        {graf(d.E["ema_tend"], alto=250, medias="ema:8; ema:13")}
        <figcaption>Tendencia alcista: el precio va sobre la EMA 8 y la 13, y la 8 se mantiene sobre la 13. En cada retroceso se acercan, y al retomar la subida vuelven a abrirse.</figcaption>
      </figure>
      <h3>La EMA 100 como zona de reacción</h3>
      <p>La EMA 100 se mueve lento, así que funciona como un piso (o techo) que acompaña a la tendencia. No la trates como una línea exacta: es una <strong>zona</strong>. El precio puede pasarla un poco y volver.</p>
      <figure class="figura vidrio">
        {leyenda(*EMAS3)}
        {graf(d.E["ema100"], 120, alto=260, medias="ema:8; ema:13; ema:100", marcas="14:l:Reacción en EMA 100:alza; 17:h:8 cruza sobre 13:alza")}
        <figcaption>El precio retrocede hasta la EMA 100, la toca, reacciona y la EMA 8 vuelve a cruzar sobre la 13: la tendencia se retoma.</figcaption>
      </figure>
      <p>Para qué sirven, en resumen:</p>
      <ul>
        <li><strong>Leer la tendencia de un vistazo:</strong> precio sobre las medias y medias subiendo = alcista. Precio debajo y medias bajando = bajista.</li>
        <li><strong>Medir el impulso:</strong> la EMA 8 sobre la 13 y separándose = el movimiento tiene fuerza. Juntándose = se está cansando.</li>
        <li><strong>Encontrar zonas de entrada:</strong> los retrocesos a la EMA 100 son lugares donde esperar una reacción, igual que una zona del nivel 01.</li>
      </ul>
      <p><strong>Cuándo engañan:</strong> en un mercado lateral. Las medias se aplanan, se enredan, y la 8 cruza a la 13 una y otra vez. Cada cruce parece una señal y ninguna lo es.</p>
      <figure class="figura vidrio">
        {leyenda(*EMAS)}
        {graf(d.E["ema_lat"], alto=220, medias="ema:8; ema:13")}
        <figcaption>Lateral: la EMA 8 y la 13 se cruzan varias veces y el precio va de un lado a otro. Aquí los cruces no te dicen nada.</figcaption>
      </figure>

''' + t[b:]

# RSI: arranca cerca de 50
rep('''{graf(d.E["rsi_tend"], alto=230, panel="rsi:14", panel_alto=140, marcas="4:h:RSI sobre 70:neutra; 7:l:Vuelve a 50:alza; 15:l:Vuelve a 50:alza")}''',
    '''{graf(d.E["rsi_tend"], CAL + 4, alto=230, panel="rsi:14", panel_alto=140, marcas="5:h:Pasa de 70:neutra; 10:l:Vuelve a 50:alza; 18:l:Vuelve a 50:alza; 26:l:Vuelve a 50:alza")}''')
rep('<figcaption>En tendencia alcista, el RSI pasa de 70 varias veces y en cada retroceso se apoya cerca de 50. Los retrocesos a 50 son los momentos de compra.</figcaption>',
    '<figcaption>Mientras el precio no tiene dirección, el RSI ronda los 50. Cuando empieza la subida pasa de 70, y en cada retroceso se apoya cerca de 50: esos retrocesos son los momentos de compra.</figcaption>')
rep('marcas="5:h:Máx:neutra; 16:h:Máx ↑:alza", panel_lineas="5:16:baja"',
    'marcas="11:h:Máx:neutra; 28:h:Máx ↑:alza", panel_lineas="11:28:baja"')

# resto del texto
rep('<li><strong>Tendencia con las EMA:</strong> ¿el precio está sobre o bajo las medias? ¿Tienen pendiente? ¿Están ordenadas?</li>',
    '<li><strong>Tendencia con las EMA:</strong> ¿el precio está sobre o bajo las medias? ¿La EMA 8 va sobre la 13?</li>')
rep('¿el retroceso llega a un soporte, a la EMA 20 o al último mínimo más alto?',
    '¿el retroceso llega a un soporte, a la EMA 100 o al último mínimo más alto?')
rep('<li>Las EMA 20 y 50 te dan la tendencia y zonas de entrada en los retrocesos; en lateral no sirven.</li>',
    '<li>La EMA 8 y la 13 miden el impulso; la EMA 100 en 5 minutos es una zona de reacción. En lateral, los cruces no sirven.</li>')
rep('La estándar funciona bien: EMA 20, 50 y 200; RSI de 14',
    'Uso la EMA 8, la 13 y la 100; RSI de 14')
rep('Igual que con la tendencia, mira primero la temporalidad mayor: una EMA 200 en diario pesa mucho más que una en 5 minutos.',
    'Igual que con la tendencia, mira primero la temporalidad mayor. En 5 minutos, la EMA 100 es la zona que más respeto.')
p.write_text(t, encoding="utf-8")
print("ok")
