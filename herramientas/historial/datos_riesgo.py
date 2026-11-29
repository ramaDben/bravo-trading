"""Series de velas para la guía 06 (gestión de riesgo)."""
import sys
from datos_inter import serie, texto

E = {}
# tendencia alcista con mínimos más altos: el stop va bajo el último mínimo
E["estr"] = serie([(3, 0.0), (6, 0.7), (5, -0.5), (2, 0.1), (9, 0.6)], 51)
# retroceso a un soporte con una mecha de ruido antes de subir
E["ruido"] = serie([(3, 0.0), (5, 0.7), (5, -0.6), (1, -0.1), (1, 0.0), (1, -0.4), (9, 0.6)], 57, mecha=0.6)
# relación riesgo/beneficio: un objetivo chico contra uno de 1,5 o más
E["rr"] = serie([(3, 0.0), (5, 0.6), (4, -0.5), (2, 0.05), (7, 0.55), (3, -0.3), (5, 0.6)], 63)

if __name__ == "__main__":
    for kk in sys.argv[1:] or list(E):
        print(f"\n== {kk} ({len(E[kk])})")
        for i, (o, h, l, c) in enumerate(E[kk]):
            print(f"{i:2d}  o={o:8.2f} h={h:8.2f} l={l:8.2f} c={c:8.2f}")
