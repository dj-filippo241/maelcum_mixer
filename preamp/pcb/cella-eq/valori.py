#!/usr/bin/env python3
"""Valori della CELLA EQ per le cinque bande.   Uso: python3 preamp/pcb/cella-eq/valori.py
GAIN: pot lineare 10k fra massa (sinistra) e DQ (destra), cursore -> RG alla somma; -DQ -> RN alla somma, fisso.
 b = K p(theta) - 1:  sinistra b = -1 (buco), centro b = 0 (trimmer CENTRO), destra b = massimo.
 A risonanza DQ = 0,749 x ingresso per ogni WIDTH (five-way §4.3), quindi RN = 7,49k e RG = 7,49k / K."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "taglio"))
import importlib.util
_s = importlib.util.spec_from_file_location("valori_taglio", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "taglio", "valori.py"))
vt = importlib.util.module_from_spec(_s); _s.loader.exec_module(vt)
e96 = vt.e96
BANDE = {1: ("SUB", 20, 120, 100e-9, 15), 2: ("KICK", 80, 400, 47e-9, 15), 3: ("MID", 250, 1500, 10e-9, 15), 4: ("HIGH", 800, 5000, 4.7e-9, 12), 5: ("SUPER", 3000, 20000, 1e-9, 9)}
DQ, RT, RTRIM, RN = 30.1 / 40.2, 4.7e3, 10e3, 7.5e3
def cursore(t, rg, x, rp=10e3):
    """tensione del cursore GAIN (DQ = 1) a corsa t col trimmer a x"""
    if t <= 1e-6: return 0.0
    if t >= 1 - 1e-6: return 1.0
    g = [(1 / (rp * (1 - t)), 1), (1 / (rp * t), 0), (1 / rg, 0), (1 / (RT + RTRIM * x * (1 - x)), x)]
    return sum(a * b for a, b in g) / sum(a for a, _ in g)
def b(t, rg, x, rp=10e3): return 1e4 * DQ * (cursore(t, rg, x, rp) / rg - 1 / RN)
def centro(rg, rp=10e3):
    lo, hi = 0.0, 1.0
    if b(.5, rg, 0, rp) > 0 or b(.5, rg, 1, rp) < 0: return None
    for _ in range(60):
        m = (lo + hi) / 2; lo, hi = (m, hi) if b(.5, rg, m, rp) < 0 else (lo, m)
    return lo
def righe():
    out = {}
    for n, (nome, lo, hi, c, g) in BANDE.items():
        r = e96(vt.DMAX / (2 * math.pi * hi * c) - vt.RON); p = vt.pot(lo, hi); rg = e96(1e4 * DQ / (10 ** (g / 20)))
        out[n] = dict(nome=nome, C=c, R=r, RT=p[0], RB=p[1], RL=p[2], RG=rg, x=centro(rg), gmax=g, f=[(vt.curva(*p, t) - vt.TMIN) / vt.TPP / (2 * math.pi * (r + vt.RON) * c) for t in (0, .5, 1)])
    return out
if __name__ == "__main__":
    db = lambda v: 20 * math.log10(max(abs(1 + v), 1e-4))
    for n, r in righe().items():
        print(n, r["nome"], "C %.3g nF R %.4g | RT %.4g RB %.4g RL %.4g: %.0f/%.0f/%.0f Hz | RG %.4g, trimmer %.2f (pot -20%%: %s, +20%%: %s)" % (r["C"] * 1e9, r["R"], r["RT"], r["RB"], r["RL"], *r["f"], r["RG"], r["x"], *("%.2f" % v if (v := centro(r["RG"], q)) is not None else "fuori" for q in (8e3, 12e3))))
        print("    GAIN a 0, 10 .. 100 %: " + " ".join("%.1f" % db(b(i / 10, r["RG"], r["x"])) for i in range(11)))
