"""Series de velas para la guía 04 (indicadores). Cada escenario se arma con tramos
(velas, avance por vela) más ruido fijo, y se revisan los indicadores calculados igual que velas.js."""
import random, json, sys


def ema(xs, n):
    k = 2 / (n + 1); r = []
    for i, x in enumerate(xs):
        r.append(x * k + r[-1] * (1 - k) if i else x)
    return r


def sma(xs, n):
    return [None if i < n - 1 else sum(xs[i - n + 1:i + 1]) / n for i in range(len(xs))]


def desv(xs, n):
    out = []
    for i in range(len(xs)):
        if i < n - 1: out.append(None); continue
        v = xs[i - n + 1:i + 1]; m = sum(v) / n
        out.append((sum((a - m) ** 2 for a in v) / n) ** .5)
    return out


def rsi(xs, n=14):
    r = [None] * len(xs)
    g = p = 0
    for i in range(1, n + 1):
        d = xs[i] - xs[i - 1]; g += max(d, 0); p += max(-d, 0)
    g /= n; p /= n
    r[n] = 100 if p == 0 else 100 - 100 / (1 + g / p)
    for i in range(n + 1, len(xs)):
        d = xs[i] - xs[i - 1]
        g = (g * (n - 1) + max(d, 0)) / n; p = (p * (n - 1) + max(-d, 0)) / n
        r[i] = 100 if p == 0 else 100 - 100 / (1 + g / p)
    return r


def macd(xs, a=12, b=26, c=9):
    ea, eb = ema(xs, a), ema(xs, b)
    m = [x - y for x, y in zip(ea, eb)]; s = ema(m, c)
    return m, s, [x - y for x, y in zip(m, s)]


def serie(tramos, semilla, inicio=100.0, ruido=0.35, mecha=0.45):
    rnd = random.Random(semilla)
    cierres = [inicio]
    for n, paso in tramos:
        for _ in range(n):
            cierres.append(cierres[-1] + paso + rnd.uniform(-ruido, ruido))
    velas = []
    for i in range(1, len(cierres)):
        o, c = cierres[i - 1], cierres[i]
        h = max(o, c) + rnd.uniform(0.08, mecha)
        l = min(o, c) - rnd.uniform(0.08, mecha)
        velas.append([round(o, 2), round(h, 2), round(l, 2), round(c, 2)])
    return velas


def texto(velas):
    return "; ".join(",".join(f"{x:g}" for x in v) for v in velas)


def revisar(nombre, velas, cal, cosas):
    cs = [v[3] for v in velas]
    filas = {}
    for c in cosas:
        if c.startswith("ema"):
            filas[c] = ema(cs, int(c[3:]))
        elif c == "rsi":
            filas[c] = rsi(cs)
        elif c == "macd":
            m, s, h = macd(cs); filas["macd"] = m; filas["senal"] = s
        elif c == "bb":
            mid = sma(cs, 20); sd = desv(cs, 20)
            filas["bb+"] = [None if m is None else m + 2 * d for m, d in zip(mid, sd)]
            filas["bb-"] = [None if m is None else m - 2 * d for m, d in zip(mid, sd)]
    print(f"\n== {nombre} (visibles {len(velas) - cal})")
    for i in range(cal, len(velas)):
        o, h, l, c = velas[i]
        extra = "  ".join(f"{k}={'-' if v[i] is None else round(v[i], 2)}" for k, v in filas.items())
        print(f"{i - cal:2d}  o={o:7.2f} h={h:7.2f} l={l:7.2f} c={c:7.2f}  {extra}")


CAL = 40
E = {}
# 1. tendencia alcista con retrocesos a la EMA 20
E["ema_tend"] = serie([(40, 0.05), (6, 0.75), (4, -0.75), (6, 0.75), (4, -0.7), (5, 0.8), (4, -0.7), (3, 0.8)], 7)
# 2. lateral: las medias se enredan
E["ema_lat"] = serie([(40, 0.0), (6, 0.55), (6, -0.55), (6, 0.55), (6, -0.55), (4, 0.5)], 11, ruido=0.4)
# 3. RSI en tendencia fuerte: se queda arriba de 50 y toca 70 varias veces
E["rsi_tend"] = serie([(40, 0.0), (7, 0.0), (5, 0.8), (3, -0.75), (5, 0.8), (3, -0.75), (5, 0.8), (3, -0.7), (3, 0.8)], 5, ruido=0.3)
# 4. divergencia bajista
E["rsi_div"] = serie([(40, 0.0), (6, 0.0), (6, 1.1), (4, -0.9), (7, 0.55), (3, -0.4), (3, 0.5), (6, -1.0)], 21, ruido=0.25)
# 5. MACD: bajista que se da vuelta
E["macd"] = serie([(40, -0.15), (6, -0.8), (4, -0.2), (4, 0.5), (3, -0.3), (9, 0.75)], 3)
# 6. Bollinger: compresión y salida
E["bb"] = serie([(40, 0.0), (10, 0.0), (8, 0.95), (3, -0.3), (5, 0.8)], 9, ruido=0.25, mecha=0.3)
# 7. bajista con rebote (para el error del MACD)
E["macd_baj"] = serie([(40, 0.0), (7, -0.8), (5, 0.75), (2, -0.1), (8, -0.85)], 13)
# 8. EMA 100 como zona de reacción (5 minutos): necesita 120 velas de cálculo
E["ema100"] = serie([(120, 0.03), (6, 0.35), (5, -0.5), (3, 0.0), (9, 0.6)], 8, ruido=0.3)
# 9. bajista bajo la EMA 100 con un rebote que cruza la 8 sobre la 13
E["baj100"] = serie([(120, -0.02), (7, -0.8), (5, 0.75), (2, -0.1), (8, -0.85)], 31)
CALS = {"ema100": 120, "baj100": 120}

if __name__ == "__main__":
    pedir = sys.argv[1:] or list(E)
    chequeo = {"ema_tend": ["ema20", "ema50"], "ema_lat": ["ema20", "ema50"], "rsi_tend": ["rsi", "ema20"],
               "rsi_div": ["rsi"], "macd": ["macd"], "bb": ["bb"], "macd_baj": ["macd", "ema20"]}
    for k in pedir:
        revisar(k, E[k], CAL, chequeo[k])
