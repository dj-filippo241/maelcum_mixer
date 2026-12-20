#!/usr/bin/env python3
"""Rumore di KILL, GROWL + NASTRO e IO dai netlist delle schede vere.   Uso: python3 preamp/sim/rumore-catena.py   (scrive i .cir rum-*)
Parte dai sim-ac.cir delle schede, mette gli op-amp col rumore (OP1654) e legge V(onoise) a 16 punti: metodo di sim/mic/noise_total.py."""
import os, re
Q = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(Q, "..", "pcb")
F = [20, 31.5, 50, 80, 125, 200, 315, 500, 800, 1250, 2000, 3150, 5000, 8000, 12500, 20000]
def fai(nome, da, uscita, sorg, extra=()):
    n = []; dentro = False
    for r in open(os.path.join(P, da)).read().split("\n"):
        if r.lower().startswith(".subckt op"): dentro = True
        if not dentro and not r.startswith((".ac", ".meas", ".end", ".step", ".param kk", "* GEN")) and "opamp-audio" not in r:
            r = re.sub(r"\b(OPAMP0|OPL)\s*$", "vp vm OP1654", r); n.append(r)
        if r.lower().startswith(".ends"): dentro = False
    n = ["* GENERATO da rumore-catena.py", ".include ../../sim/lib/opamp-audio.inc"] + n + list(extra)
    n += [".noise %s %s dec 30 20 20k" % (uscita, sorg)] + [".meas noise on%d FIND V(onoise) AT %g" % (i + 1, f) for i, f in enumerate(F)] + [".meas noise g1k FIND V(onoise)/V(inoise) AT 1000", ".end"]
    open(os.path.join(Q, nome), "w").write("\n".join(n) + "\n")
fai("rum-kill.cir", "kill/sim-ac.cir", "V(OUT)", "Vg", [".step param kk 1 2 1"])
fai("rum-io.cir", "io/sim-ac.cir", "V(o)", "Vg", [".step param kk 1 4 1"])
s = open(os.path.join(P, "nastro/sim-ac.cir")).read()
fai("rum-colore.cir", "nastro/sim-ac.cir", "V(OUT)", "Vi", [".step param caso 1 5 1"])
f = os.path.join(Q, "rum-colore.cir"); t = open(f).read()
t2 = t.replace(".param mf=1 tg=0 tn=0", ".param mf=1 tg=table(caso,1,0,2,.5,3,1,4,0,5,0) tn=table(caso,1,0,2,0,3,0,4,.5,5,1)"); assert t != t2
open(f, "w").write(t2)
