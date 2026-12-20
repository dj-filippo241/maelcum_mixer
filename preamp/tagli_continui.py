#!/usr/bin/env python3
"""Banca a 5 vie mono con quattro tagli continui: piattezza della somma e profondita' dei kill.

Ogni taglio e' un filtro a variabili di stato del 4o ordine (4 integratori, uscite LP4 e HP4 insieme).
La compensazione di fase e' in catena: ((SUB*A2 + KICK)*A3 + MID)*A4 + HIGH + SUPER, 3 allpass invece di 6.
Errore di inseguimento: ogni integratore ha la sua frequenza, w0*(1+e), con e uniforme in +-tol.
Calcolo lineare ideale: niente rumore, distorsione, op-amp reali.   Uso: python3 preamp/tagli_continui.py
"""
import math, random

R2 = math.sqrt(2)
FREQ = [10 * 2 ** (i / 12) for i in range(133)]          # 10 Hz - 20 kHz
CASI = {"H di oggi": (60, 250, 1200, 8000), "come VENU360": (80, 170, 1100, 6000),
        "KICK largo": (40, 400, 1200, 8000), "tutti in basso": (40, 120, 600, 3000),
        "tutti in alto": (120, 400, 2400, 10000), "KICK stretto": (120, 120, 1200, 8000)}

def svf4(f, f0, e):
    b, x = [], 1
    for k in e:
        x = x * f0 * (1 + k) / (1j * f)
        b.append(x)
    v = 1 / (1 + 2 * R2 * b[0] + 4 * b[1] + 2 * R2 * b[2] + b[3])
    return v * b[3], v                                     # LP4, HP4

def ap2(f, f0, e):
    b1 = f0 * (1 + e[0]) / (1j * f)
    b2 = b1 * f0 * (1 + e[1]) / (1j * f)
    return (1 - R2 * b1 + b2) / (1 + R2 * b1 + b2)

def banca(f, tagli, g, err=None, comp=True):
    err = err or [[0] * 6] * 4
    lh = [svf4(f, t, e[:4]) for t, e in zip(tagli, err)]
    a = [ap2(f, t, e[4:]) if comp else 1 for t, e in zip(tagli, err)]
    s, spina = 0, 1
    for i in range(4):
        s = s * (a[i] if i else 1) + g[i] * spina * lh[i][0]
        spina *= lh[i][1]
    return s + g[4] * spina

def db(x): return 20 * math.log10(max(abs(x), 1e-9))
def errore(tagli, err=None, comp=True):
    v = [db(banca(f, tagli, [1] * 5, err, comp)) for f in FREQ]
    return min(v), max(v)

def statistica(tagli, tol, n=200):
    r = random.Random(1); p = []
    for _ in range(n):
        lo, hi = errore(tagli, [[r.uniform(-tol, tol) for _ in range(6)] for _ in range(4)])
        p.append(max(-lo, hi))
    p.sort()
    return p[n // 2], p[int(n * .95)]

def cassa_kick(tagli):
    """Calo della cassa KICK (VENU360, LR4 80/170 Hz) col kill KICK, rumore rosa 20-1000 Hz."""
    on = off = 0
    for i in range(400):
        f = 20 * 50 ** (i / 399)
        box = svf4(f, 80, [0] * 4)[1] * svf4(f, 170, [0] * 4)[0]
        on += abs(box * banca(f, tagli, [1] * 5)) ** 2
        off += abs(box * banca(f, tagli, [1, 0, 1, 1, 1])) ** 2
    return 10 * math.log10(off / on)

if __name__ == "__main__":
    print("1. Somma a kill aperti, senza errori (min / max dB)")
    for n, t in CASI.items():
        print(f"  {n:16s} {t!s:24s} compensata {errore(t)[0]:+.3f}/{errore(t)[1]:+.3f}   senza {errore(t, comp=False)[0]:+.2f}/{errore(t, comp=False)[1]:+.2f}")
    print("2. Scarto massimo dal piatto con errore di inseguimento (mediana / 95 %), tagli H")
    for tol in (.005, .01, .02, .05, .10, .20):
        m, p = statistica(CASI["H di oggi"], tol)
        print(f"  +-{tol*100:4.1f} %   {m:.2f} / {p:.2f} dB")
    print("3. Calo della cassa KICK col kill KICK")
    for n, t in CASI.items(): print(f"  {n:16s} {cassa_kick(t):+.1f} dB")
    print("4. Punto piu' basso dentro ogni via col suo kill (dB)")
    for n, t in CASI.items():
        if len(set(t)) < 4: continue                       # via larga zero: niente da misurare
        bordi = (10,) + t + (20000,); out = []
        for k in range(5):
            g = [1] * 5; g[k] = 0
            out.append(min(db(banca(f, t, g)) for f in FREQ if bordi[k] <= f <= bordi[k + 1] * 1.03))
        print(f"  {n:16s} " + "  ".join(f"{x:6.1f}" for x in out))
