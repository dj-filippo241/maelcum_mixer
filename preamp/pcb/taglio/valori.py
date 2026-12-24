#!/usr/bin/env python3
"""Valori della scheda TAGLIO e controllo della somma coi valori commerciali.   Uso: python3 preamp/pcb/taglio/valori.py
La manopola: pot lineare da 10k fra RT (dal +4,5 V) e RB (a massa), con RL dal cursore a RB: la meta' corsa cade
vicino alla media geometrica. Triangolo da 0,25 a 4,25 V: ciclo = (V - 0,25) / 4. Frequenza = ciclo / (2 pi R C)."""
import math
E96 = [round(10 ** (i / 96), 2) for i in range(96)]
def e96(x): d = 10 ** math.floor(math.log10(x)); return min((v * k for k in (d / 10, d, d * 10) for v in E96), key=lambda v: abs(v / x - 1))
TAGLI = {1: (40, 120, 100e-9), 2: (120, 500, 47e-9), 3: (500, 2700, 10e-9), 4: (2700, 10000, 2.7e-9)}
RON, DMAX, VCC, TMIN, TPP, RPOT = 60, .95, 4.48, .25, 4.0, 10e3
def curva(rt, rb, rl, t):
    """tensione del cursore a corsa t (0-1): RL dal cursore al capo basso del pot"""
    lo, hi = max(RPOT * t, 1e-3), max(RPOT * (1 - t), 1e-3); p = lo * rl / (lo + rl)
    return VCC * (p + rb) / (rt + hi + p + rb)
# terne di valori comuni (dec. 211): manopola spostata al massimo del 3,2 %; le altre bande passavano il 4 % e restano in E96
COMUNI = {(40, 120): (1e3, 5.6e3, 3e3), (500, 2700): (330, 2.7e3, 1.5e3), (80, 400): (470, 3e3, 1.5e3), (800, 5000): (300, 2.4e3, 1.5e3),
          (3000, 20000): (470, 2.4e3, 1.2e3)}
def pot(lo, hi):
    if (lo, hi) in COMUNI: return COMUNI[lo, hi]
    vlo, vhi = TMIN + TPP * DMAX * lo / hi, TMIN + TPP * DMAX; vm = TMIN + TPP * DMAX * math.sqrt(lo / hi)
    best = None
    for rl in E96:
        for k in (1e3, 1e4):
            r = rl * k; a = RPOT * r / (RPOT + r)                  # a fondo corsa: RT in alto, a + RB sotto
            q = vhi / (VCC - vhi)                                  # (a + rb) = q rt ;  a corsa zero rb / (rt + 10k + rb) = vlo / VCC
            z = vlo / (VCC - vlo); rt = (a + z * RPOT) / (q - z); rb = q * rt - a
            if rt <= 0 or rb <= 0: continue
            c = (e96(rt), e96(rb), r); e = abs(curva(*c, .5) / vm - 1)
            if best is None or e < best[0]: best = (e, c)
    return best[1]
def righe():
    out = {}
    for n, (lo, hi, c) in TAGLI.items():
        r = e96(DMAX / (2 * math.pi * hi * c) - RON); p = pot(lo, hi)
        f = [(curva(*p, t) - TMIN) / TPP / (2 * math.pi * (r + RON) * c) for t in (0, .5, 1)]
        out[n] = dict(C=c, R=r, RT=p[0], RB=p[1], RL=p[2], f=f)
    return out
# resistenze delle somme, scelte in E96 (0,1 %): (b1,b3 -> p, p -> massa, b2 -> s), (c1 -> p, p -> massa), c1 -> somma
SOMME = dict(RB1=4.99e3, RPG=10.5e3, RB2=2.49e3, RC1=4.22e3, RWG=3.74e3, RS1=7.15e3)
def somma(x, S, ron=0):
    """(HP4, uscita della catena a kill aperti) a f/f0 = x, coi valori veri"""
    s = 1j * x; I = -1 / s; R = 1e4
    g = 1 + R / R + R / S["RB2"] + R / R; den = 2 / S["RB1"] + 1 / S["RPG"]; kb = g / S["RB1"] / den
    # v = -(in + (R/RB2) b2 + b4) + kb (b1 + b3)
    v = -1 / (1 + R / S["RB2"] * I**2 + I**4 - kb * (I + I**3)); b4 = v * I**4; h = -v
    g2 = 3; kc = g2 / S["RC1"] / (1 / S["RC1"] + 1 / S["RWG"]); w = lambda u: -u / (1 + I**2 - kc * I)
    ap = lambda u: -(w(u) * (1 + R / S["RS1"] * I + I**2))
    return h, ap, -b4 * R / (R + ron)
if __name__ == "__main__":
    for n, r in righe().items(): print(n, "C %.3g nF  R %.4g  RT %.4g  RB %.4g  RL %.4g   f = %.0f / %.0f / %.0f Hz" % (r["C"] * 1e9, r["R"], r["RT"], r["RB"], r["RL"], *r["f"]))
    X = [10 ** (i / 50) for i in range(-100, 101)]
    db = lambda z: 20 * math.log10(abs(z))
    import itertools
    def prova(S, ron): # LP4 + HP4 contro 1, e modulo dell'allpass
        e = [db(h + l) for h, _, l in (somma(x, S, ron) for x in X)]; a = [db(somma(x, S)[1](1)) for x in X]; return min(e), max(e), min(a), max(a)
    print("valori scelti     LP+HP %.3f/%.3f dB, allpass %.3f/%.3f dB" % prova(SOMME, RON))
    cand = []
    for b1, pg, b2 in itertools.product([4.87e3, 4.99e3, 5.11e3], [10e3, 10.2e3, 10.5e3, 10.7e3], [2.49e3, 2.55e3]):
        for c1, wg in itertools.product([4.22e3, 4.32e3, 2.1e3, 2.15e3], [3.74e3, 3.83e3, 1.87e3, 1.91e3]):
            S = dict(RB1=b1, RPG=pg, RB2=b2, RC1=c1, RWG=wg, RS1=7.15e3); m = prova(S, RON); cand.append((max(map(abs, m)), S, m))
    for s1 in (6.98e3, 7.06e3, 7.15e3):
        b = min(((max(map(abs, prova({**S, "RS1": s1}, RON))), {**S, "RS1": s1}) for _, S, _ in sorted(cand, key=lambda q: q[0])[:40]), key=lambda q: q[0]); print("migliore con RS1 %g: %.3f dB" % (s1, b[0]), b[1])
