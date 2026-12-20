#!/usr/bin/env python3
"""Totali di rumore da un log con on1..on16 (metodo five-way par. 8.9, senza guadagno).   Uso: python3 preamp/sim/rumore.py <log>"""
import math, re, sys
F = [20, 31.5, 50, 80, 125, 200, 315, 500, 800, 1250, 2000, 3150, 5000, 8000, 12500, 20000]
def aw(f):
    q = f * f
    return 10 ** .1 * 12194 ** 2 * q * q / ((q + 20.6 ** 2) * math.sqrt((q + 107.7 ** 2) * (q + 737.9 ** 2)) * (q + 12194 ** 2))
for log in sys.argv[1:]:
    t = {m[1]: [float(r.split("\t")[1]) for r in m[2].strip().split("\n")] for m in re.finditer(r"Measurement: (on\d+)\n.*\n((?:\s+\d+\t.*\n)+)", open(log, errors="ignore").read())}
    print(log)
    for s in range(len(t["on1"])):
        d = [t[f"on{i+1}"][s] for i in range(16)]
        tot = lambda p: 20 * math.log10(math.sqrt(sum((F[i+1] - F[i]) * ((d[i] * p(F[i])) ** 2 + (d[i+1] * p(F[i+1])) ** 2) / 2 for i in range(15))) / .7746)
        print(f"  step {s+1}: {d[8]*1e9:6.0f} nV/rtHz a 800 Hz   {tot(lambda f: 1):6.1f} dBu piatto   {tot(aw):6.1f} dBu A")
