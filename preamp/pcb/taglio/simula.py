"""Netlist LTspice ricavate dai collegamenti VERI della scheda (taglio.py), non dal circuito di partenza.
Uso: <python di KiCad> preamp/pcb/taglio/simula.py   poi sim/run_ltspice.sh preamp/pcb/taglio/sim-*.cir
sim-ac.cir: interruttori mediati (corrente x ciclo). step kk: 1 uscita alta, 2 banda, 3 catena SUM_IN -> SUM_OUT,
            4 banda bassa + uscita alta (deve essere piatta), 5 kill chiuso letto su SUM_OUT.
sim-orologio.cir: triangolo, comparatore e manopola a fondo, a meta' e a zero."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import taglio
P = taglio.d.parts
def num(v):
    v = v.split()[0]; m = re.match(r"^(\d+)([kRnup])(\d+)$", v)
    if m: v = m[1] + "." + m[3] + m[2]
    return v.replace("M", "meg").replace("R", "")
nn = lambda x: {"AGND": "0", "+18V": "vp", "-18V": "vm", "+4V5": "vl", "-4V5": "vn"}.get(x, x)
OROL = {"SQ", "TM", "TRO", "TRI", "TRIC", "HYS", "vl", "VMID", "POT_A", "POT_B", "POT_W", "CTL", "GATE", "GATES", "KILL_N"}
def base(orologio):
    n = ["* GENERATO da simula.py dalla scheda taglio.py: non toccare a mano", ".include ../../../sim/lib/opamp-audio.inc", "VP vp 0 18", "VM vm 0 -18", "VL vl 0 4.44", "VN vn 0 -4.44"]
    for p in P:
        a = [nn(x) for x in p.nets.values()]
        if p.ref[0] in "RC" and len(a) == 2 and p.block != "ALIMENTAZIONE +-18 e +-4,5" and not (set(a) <= {"0", "vp", "vm", "vl", "vn"}) and bool(set(a) & OROL) == orologio:
            n.append("%s_%s %s %s %s" % (p.ref[0], p.ref, a[0], a[1], num(p.value)))
    return n
def oa(n, p, sez):
    for s in sez:
        a = {"A": (3, 2, 1), "B": (5, 6, 7), "C": (10, 9, 8), "D": (12, 13, 14)}[s]
        n.append("X%s%s %s vp vm OP1654" % (p.ref, s, " ".join(nn(p.nets[str(k)]) for k in a)))
byref = {p.ref: p for p in P}
def scrivi(f, n): open(os.path.join(HERE, f), "w").write("\n".join(n + [".end", ""])); print(f)
n = base(False) + [".step param kk 1 5 1", ".param D=0.5", "Vg g 0 AC 1", "Ein IN 0 g 0 {if(kk==3,0,1)}", "Esu SUM_IN 0 g 0 {if(kk==3,1,0)}", "Eu fin 0 value={if(kk==1,V(HP_OUT),if(kk==2,V(BAND),if(kk==4,V(SUM_OUT)+V(HP_OUT),V(SUM_OUT))))}"]
for r in ("U1", "U2"): oa(n, byref[r], "ABCD")
oa(n, byref["U3"], "AB")
for r in ("U4", "U5", "U6"):
    q = byref[r].nets
    for com, on, off, sel in ((14, 13, 12, 11), (15, 1, 2, 10), (4, 3, 5, 9)):
        c, o, f, s = (nn(q[str(k)]) for k in (com, on, off, sel))
        assert f == "0"
        if c == "0": continue
        i = "%s_%d" % (r, com); g = "{D}" if s == "GATES" else "{if(kk==5,0,1)}"; assert s in ("GATES", "KILL_N")
        n += ["Vs%s %s y%s 0" % (i, c, i), "Ro%s y%s 0 60" % (i, i), "F%s 0 %s Vs%s %s" % (i, o, i, g), "Rg%s %s 0 1g" % (i, o)]
f0 = .5 * 10e3 / .95
scrivi("sim-ac.cir", n + [".ac dec 40 20 40k"] + [".meas ac g%d FIND mag(V(fin)) AT %d" % (f, f) for f in (100, 1000, 2700, 5260, 10000, 20000)] + [".meas ac mx MAX mag(V(fin)) FROM 20 TO 20k", ".meas ac mn MIN mag(V(fin)) FROM 20 TO 20k"])
n = base(True) + [".step param th list 0.001 0.5 0.999", "Rpa POT_A POT_W {10k*(1-th)}", "Rpb POT_W POT_B {10k*th}", "Rg GATE 0 1meg", "Cg GATES 0 60p", ".ic V(TRO)=2.2 V(TM)=2.22 V(HYS)=2.3",
            "Vd dd 0 4.44"]
oa(n, byref["U3"], "CD")
q = {k: nn(v) for k, v in byref["U7"].nets.items()}
assert q["8"] == "vl" and q["4"] == "0"
for s, (p, m, o) in {"A": ("3", "2", "1"), "B": ("5", "6", "7")}.items():   # ritardo ~35 ns, RC e soglia (DS20002139E)
    n += ["B%s i%s 0 V=2.22+2.22*tanh(300*(V(%s)-V(%s)))" % (s, s, q[p], q[m]), "Rd%s i%s j%s 1k" % (s, s, s), "Cd%s j%s 0 50p" % (s, s), "Be%s e%s 0 V=2.22+2.22*tanh(4*(V(j%s)-2.22))" % (s, s, s), "Ro%s e%s %s 50" % (s, s, q[o])]
n += ["Cctl CTL 0 1p"]
n = [x for x in n if not (" CTL 0 100n" in x)]
scrivi("sim-orologio.cir", n + [".tran 0 50u 0 10n", ".options cshunt=1e-15", ".meas tran periodo TRIG V(GATE) VAL=2.22 RISE=3 TARG V(GATE) VAL=2.22 RISE=11",
  ".meas tran ciclo AVG V(GATE)/4.44 FROM 20u TO 48u", ".meas tran tmax MAX V(TRI) FROM 20u TO 48u", ".meas tran tmin MIN V(TRI) FROM 20u TO 48u", ".meas tran ctl AVG V(CTL) FROM 20u TO 48u"])
