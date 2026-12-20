#!/usr/bin/env python3
"""Piattezza con pezzi veri: 200 macchine a caso. Ogni integratore ha il suo condensatore, la sua resistenza e il suo
ritardo di interruttore; quello in comune al chip sposta solo il taglio. Uso: python3 preamp/sim/tolleranze.py"""
import os, random, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from tagli_continui import errore
FHI, DMAX, T = (120, 500, 2700, 10000), .95, 4e-6
CASI = {"oggi 60/250/1k2/8k": (60, 250, 1200, 8000), "tutti in basso": (40, 120, 500, 2700)}
def giro(a):
    tagli, cap, ns, seme = a; r = random.Random(seme)
    e = [[(1 + r.uniform(-cap, cap)) * (1 + r.uniform(-.001, .001)) * (1 + r.uniform(-ns, ns) * 1e-9 / (DMAX * f / h * T)) - 1 for _ in range(6)] for f, h in zip(tagli, FHI)]
    lo, hi = errore(tagli, e); return max(-lo, hi)
if __name__ == "__main__":
    with Pool() as p:
        print("scarto massimo dal piatto, mediana / 95 %")
        for n, t in CASI.items():
            for cap, ns in ((.05, 5), (.01, 0), (.01, 5), (.01, 10), (.0025, 5)):
                v = sorted(p.map(giro, [(t, cap, ns, s) for s in range(200)]))
                print(f"  {n:20s} condensatori +-{cap*100:g} %  ritardi +-{ns:2d} ns   {v[100]:.2f} / {v[190]:.2f} dB")
