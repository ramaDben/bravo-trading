"""Series de velas para la guía 05 (intermercado). Cada serie se arma con tramos
(velas, avance por vela) en base 100 y luego se escala al precio del activo."""
import random, sys


def serie(tramos, semilla, inicio=100.0, k=1.0, ruido=0.3, mecha=0.4, dec=2):
    rnd = random.Random(semilla)
    cs = [100.0]
    for n, paso in tramos:
        for _ in range(n):
            cs.append(cs[-1] + paso + rnd.uniform(-ruido, ruido))
    esc = lambda x: round(inicio + (x - 100) * k, dec)
    velas = []
    for i in range(1, len(cs)):
        o, c = cs[i - 1], cs[i]
        h = max(o, c) + rnd.uniform(0.08, mecha)
        l = min(o, c) - rnd.uniform(0.08, mecha)
        velas.append([esc(o), esc(h), esc(l), esc(c)])
    return velas


def texto(velas):
    return "; ".join(",".join(f"{x:g}" for x in v) for v in velas)


E = {}
# cobre (USD/lb) cayendo y USDCLP subiendo: se mueven al revés
E["cobre_cae"] = serie([(4, 0.05), (6, -0.6), (3, 0.35), (6, -0.6), (3, 0.3), (6, -0.55)], 4, 4.40, 0.01, dec=4)
E["clp_sube"] = serie([(4, -0.05), (6, 0.6), (3, -0.35), (6, 0.6), (3, -0.3), (6, 0.55)], 6, 940, 1)
# oro sube a un máximo más alto, la plata no lo acompaña
E["oro_div"] = serie([(3, 0.1), (6, 0.7), (4, -0.6), (7, 0.55), (7, -0.75)], 12)
E["plata_div"] = serie([(3, 0.1), (6, 0.7), (4, -0.6), (5, 0.35), (9, -0.65)], 14)
# ejemplo: USDCLP en 5 minutos, retroceso a un soporte y compra
E["clp_ej"] = serie([(3, 0.0), (6, 0.7), (5, -0.55), (2, 0.05), (9, 0.65)], 22, 940, 1)
# error: comprar sin nivel (en la punta) contra comprar en la zona
E["clp_niv"] = serie([(3, 0.1), (6, 0.8), (5, -0.75), (2, 0.0), (8, 0.7)], 25, 940, 1)
# error: mirar solo USDCLP con el cobre subiendo
E["cobre_sube"] = serie([(3, 0.0), (6, 0.5), (3, -0.2), (7, 0.5)], 41, 4.30, 0.01, dec=4)
E["clp_falla"] = serie([(3, 0.0), (4, 0.55), (12, -0.5)], 43, 940, 1)

if __name__ == "__main__":
    for kk in sys.argv[1:] or list(E):
        print(f"\n== {kk} ({len(E[kk])})")
        for i, (o, h, l, c) in enumerate(E[kk]):
            print(f"{i:2d}  o={o:9.4f} h={h:9.4f} l={l:9.4f} c={c:9.4f}")
