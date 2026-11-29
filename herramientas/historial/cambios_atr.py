"""Guía 04: fuera MACD y Bollinger como herramientas; entra el ATR; tercer error = cruce 8/13 contra la EMA 100."""
import pathlib, re
S = pathlib.Path(__file__).parent

p = S / "datos_ind.py"; t = p.read_text(encoding="utf-8")
if 'E["baj100"]' not in t:
    t = t.replace('CALS = {"ema100": 120}',
                  '# 9. bajista bajo la EMA 100 con un rebote que cruza la 8 sobre la 13\n'
                  'E["baj100"] = serie([(120, -0.02), (7, -0.8), (5, 0.75), (2, -0.1), (8, -0.85)], 31)\n'
                  'CALS = {"ema100": 120, "baj100": 120}')
    p.write_text(t, encoding="utf-8")

p = S / "crear_ind.py"; t = p.read_text(encoding="utf-8")


def rep(a, b):
    global t
    assert t.count(a) == 1, a[:70]
    t = t.replace(a, b)


def entre(desde, hasta, nuevo):
    global t
    a = t.index(desde); b = t.index(hasta, a)
    t = t[:a] + nuevo + t[b:]


# tercer error
entre('    caso("Operar el cruce del MACD contra la tendencia",', '])\n', '''    caso("Comprar el cruce de las EMA contra la tendencia",
         (gerr("baj100", 3, 20, medias="ema:8; ema:13; ema:100", orden=orden("compra", 13, 3, 93.3)),
          "El precio está bajo la EMA 100 y viene haciendo máximos y mínimos más bajos. En un rebote, la EMA 8 cruza sobre la 13 y compras. Era solo un rebote: la caída sigue y <strong>toca tu stop</strong>.", leyenda(*EMAS3)),
         (gerr("baj100", 3, 20, medias="ema:8; ema:13; ema:100", orden=orden("venta", 15, 3, 95.5, 88.2)),
          "Esperas que termine el rebote: la EMA 8 vuelve a cruzar bajo la 13, a favor de la tendencia y bajo la EMA 100, y vendes con el stop sobre el rebote. La caída te lleva al <strong>objetivo</strong>.", leyenda(*EMAS3))),
''')

rep('''        <li><strong>De impulso</strong> (RSI y MACD): te dicen con cuánta fuerza se mueve y cuándo esa fuerza se agota.</li>''',
    '''        <li><strong>De impulso</strong> (el RSI): te dicen con cuánta fuerza se mueve y cuándo esa fuerza se agota.</li>
        <li><strong>De volatilidad</strong> (el ATR): te dicen cuánto se está moviendo el precio.</li>''')
rep('Hay dos familias que importan:', 'Hay tres familias:')

# MACD y Bollinger → ATR + lo que no uso
entre('      <h2 id="macd">', '      <h2 id="combinar">', '''      <h2 id="atr">ATR: cuánto se mueve el mercado</h2>
      <p>El <strong>ATR</strong> (rango verdadero promedio) mide cuánto se mueve el precio por vela, en promedio, en las últimas 14 velas. No dice si sube o baja: dice si el mercado está tranquilo o agitado. Un ATR alto significa velas grandes; uno bajo, velas chicas.</p>
      <p>Una forma práctica de usarlo es el <strong>canal ATR</strong> (también se conoce como canal de Keltner): se dibuja una línea sobre la EMA 13 y otra bajo ella, a una distancia de una o dos veces el ATR. El canal se ensancha cuando el mercado se agita y se angosta cuando se calma.</p>
      <figure class="figura vidrio">
        {leyenda(("2", "EMA 13"), ("canal", "Canal ATR"))}
        {graf(d.E["ema_tend"], alto=250, medias="ema:13", canal="13:14:1.5")}
        <figcaption>Canal ATR sobre la EMA 13: acompaña al precio y su ancho cambia con la volatilidad. Los bordes muestran hasta dónde suele llegar el precio en condiciones normales.</figcaption>
      </figure>
      <ul>
        <li><strong>Niveles clave:</strong> los bordes del canal marcan hasta dónde se estira el precio normalmente. Un precio fuera del canal está estirado.</li>
        <li><strong>Dónde poner el stop:</strong> un stop dentro del ruido normal del mercado se toca por azar. El ATR te dice cuánto espacio necesita la operación.</li>
      </ul>
      <div class="clave vidrio">
        <p><strong>Cómo lo uso yo:</strong> sé usar los canales ATR y son una buena opción para marcar niveles o decidir el stop. Pero hoy mi operativa se basa en la <strong>estructura</strong>: los máximos y mínimos del nivel 02. El stop va donde la estructura dice que mi idea dejó de valer, no a una distancia fija.</p>
      </div>

      <h2 id="no-uso">Lo que no uso: MACD y Bollinger</h2>
      <p>Te los nombro porque los vas a ver en todas partes, pero no están en mi gráfico:</p>
      <ul>
        <li><strong>MACD:</strong> mide la distancia entre dos medias exponenciales y sus cruces. Lo usé, pero hoy el cruce de la EMA 8 con la 13 me muestra lo mismo directo sobre el precio.</li>
        <li><strong>Bandas de Bollinger:</strong> una media con dos bandas que se abren y cierran según la volatilidad. Para ver si el precio está estirado ya tengo el RSI, y en mi gráfico principal serían ruido visual. Ahí ya tengo la EMA 8, la 13 y la 100, los soportes y resistencias, los niveles clave y las velas.</li>
      </ul>

''')

# combinar
rep('''        <li><strong>Impulso con el RSI o el MACD:</strong> ¿el RSI se apoya en 50? ¿El MACD vuelve a cruzar a favor?</li>''',
    '''        <li><strong>Impulso con el RSI:</strong> ¿se apoya en 50 en el retroceso? ¿Hay divergencia?</li>''')
rep('RSI, MACD y estocástico miden lo mismo (el impulso): si los pones juntos, solo ves tres veces la misma señal.',
    'RSI, MACD y estocástico miden lo mismo (el impulso): si los pones juntos, solo ves tres veces la misma señal.')
t = t.replace('''      <div class="clave vidrio">
        <p><strong>Regla práctica:</strong> si el precio y el indicador dicen cosas distintas, gana el precio.''',
'''      <p><strong>Así se ve mi gráfico:</strong> la EMA 8, la 13 y la 100 sobre el precio, las líneas de tendencia, el soporte y la resistencia clave, y abajo el RSI de 14 con sus niveles 70, 50 y 30. Nada más. Lo que manda es la estructura; las medias y el RSI la confirman.</p>
      <div class="clave vidrio">
        <p><strong>Regla práctica:</strong> si el precio y el indicador dicen cosas distintas, gana el precio.''', 1)

# resumen y preguntas
rep('<li>El MACD confirma cambios de impulso: el cruce sobre cero es el más confiable.</li>',
    '<li>El ATR mide la volatilidad; el canal ATR sobre la EMA 13 marca niveles y espacio para el stop.</li>')
rep('<li>Bollinger sirve para ver compresiones; tocar la banda no es una señal.</li>',
    '<li>MACD y Bollinger repiten lo que ya dicen las EMA y el RSI.</li>')
t = re.sub(r'; MACD 12, 26 y 9; Bollinger 20 y 2\.', '; ATR de 14 para el canal sobre la EMA 13.', t)
assert "ATR de 14 para el canal" in t

# índice, meta y portada
rep('''        <li><a href="#macd">MACD</a></li>
        <li><a href="#bollinger">Bandas de Bollinger</a></li>''',
    '''        <li><a href="#atr">ATR</a></li>
        <li><a href="#no-uso">Lo que no uso</a></li>''')
rep('Aprende a usar las medias móviles exponenciales (EMA), el RSI, el MACD y las bandas de Bollinger: para qué sirve cada uno, cómo combinarlos y cuándo engañan.',
    'Aprende a usar las medias móviles exponenciales (EMA 8, 13 y 100), el RSI y el ATR: para qué sirve cada uno, cómo combinarlos y cuándo engañan.')
rep('Medias móviles, RSI, MACD y Bollinger: qué mide cada uno, cómo los uso y en qué momentos te mienten.',
    'Medias móviles, RSI y ATR: qué mide cada uno, cómo los uso y en qué momentos te mienten.')
rep('<span class="vidrio">13 gráficos animados</span>', '<span class="vidrio">12 gráficos animados</span>')
rep('"EMAs, RSI, MACD y Bollinger: para qué sirve cada uno, cómo combinarlos y cuándo engañan."',
    '"EMAs, RSI y ATR: para qué sirve cada uno, cómo combinarlos y cuándo engañan."')
rep('<span>Leer guía →</span><span>4 indicadores</span>', '<span>Leer guía →</span><span>3 indicadores</span>')
p.write_text(t, encoding="utf-8")
print("ok")
