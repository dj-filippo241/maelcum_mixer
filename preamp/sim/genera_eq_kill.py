#!/usr/bin/env python3
"""Netlist LTspice di EQ a interruttori e kill con CD74HC4053.   Uso: python3 preamp/sim/genera_eq_kill.py
eq-cella.cir: cella SUPER che commuta a 250 kHz, POSITION a meta' (7,75 kHz), +9 dB, distorsione a 1 e 5 kHz.
eq-rumore.cir: la cella mediata, 5 bande x 3 posizioni; step 1-15 a interruttori, 16-30 la stessa senza ripiegamento (il JFET ideale).
kill-ac.cir / kill-thd.cir: kill sul nodo a massa virtuale. Da 4053: 1,6 pF (dal -66 dB a 1 MHz su 50 ohm, SCHS122O), Ron 40-120."""
import math, os
from genera_netlist import K4T, DMAX, RON, scrivi
T = 4e-6; TESTA = ["* GENERATO da genera_eq_kill.py: non toccare a mano", ".include ../../sim/lib/opamp-audio.inc", "VP vp 0 18", "VM vm 0 -18"]
def svf(k):   # v = -(x + b2o) + k b1o (b1o = +b1, b2o = -b2); uscita = -(x + b k b1)
    g = 3; w = k / g
    return ["Rf s v 10k", "Ri s in 10k", "R2 s b2 10k", f"Ra b1 p {{2000*3/{k}}}", f"Rb p 0 {{2000/(1-{k}/3)}}", "X1 p s v vp vm OP1654"]
D = DMAX * 7746 / 20000; a, b = T * (.5 - D / 2), T * D; Cc = 1e-9; R = DMAX / (2 * math.pi * 20000 * Cc) - RON; k = .9
n = TESTA + ["Vin in 0 SINE(0 1.1 {fs})", ".step param fs list 1k 5k", f"VA ga 0 PULSE(-5 5 {a+5e-9:.5g} 10n 10n {b-20e-9:.5g} {T:.5g})", f"VB gb 0 PULSE(5 -5 {a-5e-9:.5g} 10n 10n {b:.5g} {T:.5g})",
  f".model SA SW(Ron={RON} Roff=1G Vt=0 Vh=-1)", ".model DC D(Is=1e-12 N=1 Cjo=0)", "Vcp cp 0 4.5", "Vcm cm 0 -4.5",
  ".subckt INTC a o ga gb cp cm vp vm", f"R1 a x {R:.2f}", "S1 x m ga 0 SA", "S2 x 0 gb 0 SA", "Cp x 0 10p", "Cq1 ga m 0.5p", "Cq2 gb x 0.5p", "D1 x cp DC", "D2 cm x DC", f"C1 m o {Cc:.4g}", "X1 0 m o vp vm OP1654", ".ends INTC"]
n += svf(k) + ["XI1 v b1 ga gb cp cm vp vm INTC", "XI2 b1 b2 ga gb cp cm vp vm INTC", "Rs1 in t 10k", f"Rs2 b1 t {1e4/(k*(10**.45-1)):.1f}", "Rs3 t y 10k", "Cs3 t y 2.2p", "X2 0 t y vp vm OP1654",
  "Ro1 y o1 1k", "Co1 o1 0 2.65n", "Eo o1b 0 o1 0 1", "Lo o1b fin 2.653m", "Ro2 fin 0 1k", "Co2 fin 0 2.653n", ".options cshunt=1e-15", ".nodeset V(v)=0 V(b1)=0 V(b2)=0 V(y)=0", ".tran 0 5m 3m 20n",
  ".four {fs} 4 1 V(fin)", ".meas tran residuo_pp PP V(y) FROM 1m TO 1.004m", ".meas tran offset AVG V(fin) FROM 1m TO 2m"]
scrivi("eq-cella.cir", n)
BANDE = [(20, 120, 100e-9, 15), (80, 400, 47e-9, 15), (250, 1500, 10e-9, 15), (800, 5000, 4.7e-9, 12), (3000, 20000, 1e-9, 9)]
F = [20, 31.5, 50, 80, 125, 200, 315, 500, 800, 1250, 2000, 3150, 5000, 8000, 12500, 20000]
tab = lambda fn: "table(kk," + ",".join(f"{i+1},{fn(*BANDE[(i%15)//3], i%3, i//15):.6g}" for i in range(30)) + ")"
d = lambda lo, hi, j: DMAX * lo * (hi / lo) ** (j / 2) / hi
fold = lambda en: (lambda lo, hi, c, g, j, m: 1e-3 if m else (en ** 2 + 4.5e-9 ** 2) / K4T * (1 - d(lo, hi, j)) / d(lo, hi, j))
n = TESTA + ["Vin in 0 AC 1", ".step param kk 1 30 1", ".param RE=" + tab(lambda lo, hi, c, g, j, m: DMAX / (2 * math.pi * hi * c) / d(lo, hi, j)), ".param CC=" + tab(lambda lo, hi, c, g, j, m: c), ".param F1=" + tab(fold(25e-9)), ".param F2=" + tab(fold(4.5e-9)), ".param GB=" + tab(lambda lo, hi, c, g, j, m: 10 ** (g / 20) - 1)]
n += svf(k) + ["Rn1 n1 0 {F1}", "En1 a1 v n1 0 1", "Rs1 a1 m1 {RE}", "Cs1 m1 b1 {CC}", "X3 0 m1 b1 vp vm OP1654", "Rn2 n2 0 {F2}", "En2 a2 b1 n2 0 1", "Rs2 a2 m2 {RE}", "Cs2 m2 b2 {CC}", "X4 0 m2 b2 vp vm OP1654",
  "Rt1 in t 10k", f"Rt2 b1 t {{1e4/({k}*GB)}}", "Rt3 t y 10k", "X2 0 t y vp vm OP1654", ".noise V(y) Vin dec 30 20 20k"] + [f".meas noise on{i+1} FIND V(onoise) AT {f}" for i, f in enumerate(F)]
scrivi("eq-rumore.cir", n)
# kill: R 10k dalla banda, comune del 4053, contatto A al nodo di somma, contatto B a massa
n = TESTA + ["Vin in 0 AC 1", ".step param kk list 1 2 3", ".param RR=table(kk,1,40,2,120,3,120)", ".param CO=table(kk,1,1.6p,2,1.6p,3,5p)", "R1 in x 10k", "Rb x 0 {RR}", "Ca x s {CO}", "Cx x 0 10p", "Rv s z 10k", "Rz z 0 10m", "Rf s y 10k", "X1 0 s y vp vm OP1654", ".ac dec 20 20 20k"] + [f".meas ac off{f} FIND V(y) AT {f}" for f in (100, 1000, 10000, 20000)]
scrivi("kill-ac.cir", n)
n = TESTA + ["Vin in 0 SINE(0 {va} {fs})", ".param fs=1k", ".step param va list 3.46 8.7", "R1 in x 10k", "Ba x s I=V(x,s)/(60*(1+0.11*V(x)))", "Cx x 0 10p", "Rf s y 10k", "X1 0 s y vp vm OP1654", ".nodeset V(y)=0 V(s)=0", ".options numdgt=15 plotwinsize=0", ".tran 0 5m 2m 0.2u", ".four {fs} 6 2 V(y)"]
scrivi("kill-thd.cir", n)
