"""GROWL + NASTRO in fila, dai collegamenti VERI delle due schede, contro i circuiti approvati (growl-bande.cir, nastro-b9.cir).
Uso: <python di KiCad> preamp/pcb/nastro/simula.py   -> sim-*.cir (scheda) e rif-*.cir (riferimento) in questa cartella.
tg, tn = corsa delle manopole GROWL e NASTRO; mf 1 = ponte J5 (medi fissi a +3 dB, scelta del 18/12)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); RAD = os.path.join(HERE, "..", "..", ".."); sys.path[:0] = [HERE, os.path.join(HERE, "..", "growl")]
import growl, nastro
OPA = open(os.path.join(RAD, "sim/five-way/nastro-b9.cir")).read(); OPA = OPA[OPA.index(".model NJ310"):OPA.index(".param amp")]
def num(v):
    v = v.split()[0]; q = re.match(r"^(\d+)([kRnup])(\d+)$", v); return (q[1] + "." + q[3] + q[2] if q else v).replace("M", "meg")
def scheda(m, pre, ren):
    f = lambda x: ren.get(x, {"AGND": "0", "+18V": "vp", "-18V": "vm"}.get(x, x)); n = []
    for p in m.d.parts:
        a = [f(x) for x in p.nets.values()]
        if p.ref.startswith(("J", "TP", "H")) or (len(a) == 2 and set(a) <= {"0", "vp", "vm"}): continue
        if p.ref[:2] == "RV": n.append("R%s%s LTAC LTR 12.2k" % (pre, p.ref))
        elif p.ref[:2] == "PT": n.append("R%s%s %s %s {if(pt==1,1m,1g)}" % (pre, p.ref, *a))     # ponti PT1 e PT2: pt 1 chiusi (come approvato), 0 aperti
        elif p.ref[0] in "RC": n.append("%s%s_%s %s %s %s" % (p.ref[0], pre, p.ref, a[0], a[1], num(p.value)))
        elif p.ref[0] == "D": n.append("D%s_%s %s %s %s" % (pre, p.ref, f(p.nets["2"]), f(p.nets["1"]), "DZ5V1" if p.value.startswith("BZT52") else "D4148"))
        elif p.ref[0] == "Q": n.append("J%s_%s %s %s %s NJ310" % (pre, p.ref, f(p.nets["1"]), f(p.nets["3"]), f(p.nets["2"])))
        elif p.ref[0] == "U":
            for s, k in zip("ABCD", ((3, 2, 1), (5, 6, 7), (10, 9, 8), (12, 13, 14))): n.append("X%s_%s%s %s OPAMP0" % (pre, p.ref, s, " ".join(f(p.nets[str(i) if str(i) in p.nets else i]) for i in k)))
    return n
BASE = [OPA, ".model D4148 D(Is=2.52n Rs=0.568 N=1.752 Cjo=4p M=0.4 tt=20n)", ".model DZ5V1 D(Is=1f Rs=10 N=1 Cjo=200p BV=5.1 IBV=5m NBV=3)", "VP vp 0 17", "VM vm 0 -17"] + scheda(growl, "g", {"OUT": "LINK", "SPARE": "SPG"}) + scheda(nastro, "n", {"DY1": "LINK"}) + [
 "Rpg1 DDG DWG {10k*(1-tg)+1}", "Rpg2 DWG 0 {10k*tg+1}", "Rpl1 GLOW GLW {10k*(1-tg)+1}", "Rpl2 GLW GLB {10k*tg+1}", "Rpm GMID GMR {if(mf==1,1m,5k*(1-tg)+1)}",
 "Rpn1 DTP DWT {10k*(1-tn)+1}", "Rpn2 DWT 0 {10k*tn+1}", "Rpr LSP LSN {10k*tn+1}", ".options noopiter cshunt=1e-15", ".param pt=1"]
def scrivi(f, n): open(os.path.join(HERE, f), "w").write("\n".join(["* GENERATO da simula.py: non toccare a mano"] + n + [".end", ""]))
if __name__ != "__main__": scrivi = lambda f, n: None
scrivi("sim-ac.cir", BASE + [".param mf=1 tg=0 tn=0", "Vi IN 0 AC 1", ".ac dec 40 1 1meg"] + [".meas ac g%s FIND V(OUT) AT %s" % (t, x) for t, x in (("5", 5), ("20", 20), ("1k", 1000), ("20k", 2e4), ("60k", 6e4), ("250k", 2.5e5))])
def tran(f): T = 2.0 if f < 200 else .6; return T, ".tran 0 %g %g %g" % (T, T - max(10 / f, .02), 1 / (f * 400))
for f in (60, 1000, 3000):      # GROWL: ampiezze interne 0,549 e 1,735 V (0 e +10 dBu fuori)
    T, t = tran(f); fine = [t, ".step param amp LIST 0.549 1.735", ".meas tran rm RMS V(y)"]
    for q in (.5, 1):
        for mf in (1,): scrivi("sim-growl-%d-%g-%d.cir" % (f, q, mf), BASE + [".param mf=%d tg=%g tn=0 amp=.549" % (mf, q), "Vi IN 0 SINE(0 {2*amp} %d)" % f, "Ey y 0 OUT 0 .5"] + fine + [".four %d 8 V(y)" % f])
        r = open(os.path.join(RAD, "sim/five-way/growl-bande.cir")).read(); r = r[r.index(".model D4148"):r.index(".options noopiter")]
        r = re.sub(r"\.subckt OPAMP0.*?\.ends OPAMP0", OPA[OPA.index(".subckt"):].strip(), r, flags=re.S)
        r = re.sub(r"\.param f=.*", ".param f=%d" % f, r); r = re.sub(r"\.param th=.*", ".param th=%g" % q, r); r = re.sub(r"\.param gMmax=.*", ".param gMmax=3", r); r = re.sub(r"\.param gM=.*", ".param gM={pow(10,gMmax/20)}", r); r = r.replace("{th}*V(dg)", "{pow(th,1.74)}*V(dg)")
        scrivi("rif-growl-%d-%g.cir" % (f, q), [r, ".options noopiter cshunt=1e-15"] + fine + [".four %d 8 V(y)" % f])
for f in (120, 3000):
    T, t = tran(f); fine = [t, ".step param amp LIST 0.549 1.735", ".meas tran rm RMS V(y)"]
    for q in (.5, 1):
        scrivi("sim-nastro-%d-%g.cir" % (f, q), BASE + [".param mf=1 tg=0 tn=%g amp=.549" % q, "Vi IN 0 SINE(0 {2*amp} %d)" % f, "Ey y 0 OUT 0 .5"] + fine + [".four %d 8 V(y)" % f])
        r = open(os.path.join(RAD, "sim/five-way/nastro-b9.cir")).read(); r = r[r.index(".model NJ310"):r.index(".options noopiter")]
        r = re.sub(r"\.param f=.*", ".param f=%d" % f, r); r = re.sub(r"\.param th=.*", ".param th=%g" % q, r)
        scrivi("rif-nastro-%d-%g.cir" % (f, q), [r, "Ey y 0 m 0 1", ".options noopiter cshunt=1e-15"] + fine + [".four %d 8 V(y)" % f])
