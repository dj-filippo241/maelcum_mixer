#!/usr/bin/env python3
"""Netlist LTspice della banca a tagli continui (resistenze commutate).   Uso: python3 preamp/sim/genera_netlist.py
- banca-ac.cir, banca-rumore.cir: banca mono intera MEDIATA (ogni resistenza vale R/D), op-amp OP1654.
  Il ripiegamento del rumore dovuto alla commutazione e' messo a mano come sorgente in serie: en^2 (1-D)/D.
- cella-27.cir, cella-80.cir: taglio 4 che COMMUTA davvero a 250 kHz, transitorio, distorsione e residuo.
Interruttore: CD74HC4053 (TI SCHS122O: Ron 40 tip / 120 max a +-4,5 V). Buco fra i contatti 5 ns, 10 pF e 5 pC: ipotesi."""
import math, os
QUI = os.path.dirname(os.path.abspath(__file__))
FHI, C, DMAX, RON, FPWM = [120, 500, 2700, 10000], [100e-9, 47e-9, 10e-9, 2.7e-9], .95, 60, 250e3
R = [DMAX / (2 * math.pi * f * c) - RON for f, c in zip(FHI, C)]
CASI = [("oggi", 60, 250, 1200, 8000), ("bassi", 40, 120, 500, 2700), ("alti", 120, 500, 2700, 10000), ("kick largo", 40, 400, 1200, 8000)]
K4T = 4 * 1.380649e-23 * 300.15
SQ2 = math.sqrt(2)

def banca(rumore):
    n = ["* GENERATO da genera_netlist.py: non toccare a mano", "* step 1..4 = " + " / ".join(c[0] for c in CASI),
         ".include ../../sim/lib/opamp-audio.inc", "VP vp 0 18", "VM vm 0 -18", "Vin in 0 AC 1"]
    for i in range(4):
        n.append(f".param D{i+1}=table(kk," + ",".join(f"{j+1},{DMAX*c[i+1]/FHI[i]:.6f}" for j, c in enumerate(CASI)) + ")")
    k = [0]
    def oa(p, m, o): k[0] += 1; n.append(f"X{k[0]} {p} {m} {o} vp vm OP1654")
    def res(a, b, v): k[0] += 1; n.append(f"R{k[0]} {a} {b} {v}")
    def integ(a, o, i, en):                      # integratore invertente mediato; en = densita' ad alta frequenza di chi lo pilota
        k[0] += 1; q = k[0]
        if rumore:                               # i due contributi ripiegati: op-amp che pilota e op-amp dell'integratore
            e2 = en ** 2 + 4.5e-9 ** 2
            n.append(f"Rf{q} nf{q} 0 {{{e2/K4T:.4g}*(1-D{i+1})/D{i+1}+1m}}"); n.append(f"Ef{q} a{q} {a} nf{q} 0 1"); a = f"a{q}"
        n.append(f"Rs{q} {a} m{q} {{{R[i]+RON:.2f}/D{i+1}}}"); n.append(f"Cs{q} m{q} {o} {C[i]:.4g}"); oa("0", f"m{q}", o)
    def sommatore(o, inv, non):                  # inv, non: [(nodo, peso)], Rf 10k
        k[0] += 1; q = k[0]; res(f"sg{q}", o, "10k"); g = 1 + sum(w for _, w in inv)
        for a, w in inv: res(a, f"sg{q}", f"{1e4/w:.2f}")
        tot = 0
        for a, w in non: res(a, f"pg{q}", f"{2000*g/w:.2f}"); tot += w / g
        if non: res(f"pg{q}", "0", f"{2000/(1-tot):.2f}")
        oa(f"pg{q}" if non else "0", f"sg{q}", o)
    p, somma = "in", None
    for i in range(4):
        t = i + 1
        sommatore(f"v{t}", [(p, 1), (f"b{t}2", 4), (f"b{t}4", 1)], [(f"b{t}1", 2 * SQ2), (f"b{t}3", 2 * SQ2)])   # v = -HP4
        integ(f"v{t}", f"b{t}1", i, 46e-9)
        for j in (1, 2, 3): integ(f"b{t}{j}", f"b{t}{j+1}", i, 4.5e-9)                                           # b4 = -LP4
        sommatore(f"h{t}", [(f"v{t}", 1)], [])                                                                  # raddrizza HP4
        if i == 0: sommatore("s1", [("b14", 1)], [])
        else:
            sommatore(f"w{t}", [(somma, 1), (f"c{t}2", 1)], [(f"c{t}1", SQ2)])
            integ(f"w{t}", f"c{t}1", i, 25e-9); integ(f"c{t}1", f"c{t}2", i, 4.5e-9)
            sommatore(f"s{t}", [(f"w{t}", 1), (f"c{t}1", SQ2), (f"c{t}2", 1), (f"b{t}4", 1)], [])                 # allpass + LP4
        somma, p = f"s{t}", f"h{t}"
    res("s4", "out", "1m"); res("out", "out2", "1m")
    # HIGH+SUPER: somma finale delle due vie
    n.append("Efin fin 0 value={V(s4)+V(h4)}" if not rumore else "Efa fa 0 s4 0 1\nEfin fin fa h4 0 1")
    return n

def scrivi(nome, righe): open(os.path.join(QUI, nome), "w").write("\n".join(righe + [".end", ""])); print(nome)

n = banca(False); n += [".step param kk list 1 2 3 4", ".ac dec 40 20 20k", ".meas ac massimo MAX mag(V(fin))", ".meas ac minimo MIN mag(V(fin))", ".meas ac g20k FIND mag(V(fin)) AT 20k"]
scrivi("banca-ac.cir", n)
F = [20, 31.5, 50, 80, 125, 200, 315, 500, 800, 1250, 2000, 3150, 5000, 8000, 12500, 20000]
n = banca(True); n += [".step param kk list 1 2 3 4", ".noise V(fin) Vin dec 40 20 20k"] + [f".meas noise on{i+1} FIND V(onoise) AT {f}" for i, f in enumerate(F)]
scrivi("banca-rumore.cir", n)

T = 1 / FPWM
for nome, f in (("cella-27.cir", 2700), ("cella-80.cir", 8000)):
    D = DMAX * f / 10000; a, b = T * (.5 - D / 2), T * D
    n = ["* GENERATO da genera_netlist.py: non toccare a mano", f"* taglio 4 a {f} Hz, ciclo {D:.4f}, commutazione 250 kHz, +10 dBu interni (3,46 V di picco)",
         ".include ../../sim/lib/opamp-audio.inc", "VP vp 0 18", "VM vm 0 -18", "Vin in 0 SINE(0 3.46 {fs})", ".step param fs list 1k 5k",
         f"VA ga 0 PULSE(-5 5 {a+5e-9:.5g} 10n 10n {b-20e-9:.5g} {T:.5g})", f"VB gb 0 PULSE(5 -5 {a-5e-9:.5g} 10n 10n {b:.5g} {T:.5g})",
         f".model SA SW(Ron={RON} Roff=1G Vt=0 Vh=-1)", ".model DC D(Is=1e-12 N=1 Cjo=0)", "Vcp cp 0 4.5", "Vcm cm 0 -4.5",
         ".subckt INTC a o ga gb cp cm vp vm", f"R1 a x {R[3]:.2f}", "S1 x m ga 0 SA", "S2 x 0 gb 0 SA", "Cp x 0 10p", "Cq1 ga m 0.5p", "Cq2 gb x 0.5p", "D1 x cp DC", "D2 cm x DC",
         f"C1 m o {C[3]:.4g}", "X1 0 m o vp vm OP1654", ".ends INTC",
         "Rf s v 10k", "Ri s in 10k", "R2 s b2 2.5k", "R4 s b4 10k", f"Ra b1 p {2000*7/(2*SQ2):.2f}", f"Rb b3 p {2000*7/(2*SQ2):.2f}", f"Rc p 0 {2000/(1-4*SQ2/7):.2f}", "X1 p s v vp vm OP1654"]
    for j, (x, y) in enumerate((("v", "b1"), ("b1", "b2"), ("b2", "b3"), ("b3", "b4"))): n.append(f"XI{j+1} {x} {y} ga gb cp cm vp vm INTC")
    # somma LP4 + HP4 e filtro d'uscita del 3o ordine a 60 kHz prima di GROWL e NASTRO
    n += ["Rs1 v t 10k", "Rs2 b4 t 10k", "Rs3 t y 10k", "Cs3 t y 2.2p", "X2 0 t y vp vm OP1654",
          "Ro1 y o1 1k", "Co1 o1 0 2.65n", "Eo o1b 0 o1 0 1", "Lo o1b fin 2.653m", "Ro2 fin 0 1k", "Co2 fin 0 2.653n",
          ".options cshunt=1e-15", ".tran 0 5m 3m 20n", ".four {fs} 4 1 V(fin)", ".four 250k 2 V(y)",
          ".meas tran residuo_pp PP V(y) FROM 1m TO 1.004m", ".meas tran fuori_avg AVG V(fin) FROM 1m TO 2m", ".meas tran b1_avg AVG V(b1) FROM 1m TO 2m", ".meas tran fuori_rms RMS V(fin) FROM 1m TO 2m"]
    scrivi(nome, n)
