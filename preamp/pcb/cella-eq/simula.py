"""Curva della CELLA EQ dai collegamenti VERI della scheda (interruttori mediati), per le cinque bande.
Uso: <python di KiCad> preamp/pcb/cella-eq/simula.py   poi sim/run_ltspice.sh preamp/pcb/cella-eq/sim-banda<n>.cir
step: 1-5 GAIN 0, 25, 50, 75, 100 % con POSITION e WIDTH a meta'; 6 e 7 GAIN al massimo con WIDTH stretta e larga; 8 e 9 POSITION ai capi."""
import os, re, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sp = importlib.util.spec_from_file_location("cella", os.path.join(HERE, "cella-eq.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
import valori
B = valori.righe(); M = B[3]; P = m.d.parts; byref = {p.ref: p for p in P}
nn = lambda x: {"AGND": "0", "+18V": "vp", "-18V": "vm"}.get(x, x)
def num(v):
    v = v.split()[0]; q = re.match(r"^(\d+)([kRnup])(\d+)$", v)
    return (q[1] + "." + q[3] + q[2] if q else v).replace("M", "meg")
FUORI = {"+4V5", "-4V5", "ADJP", "ADJN", "TRI", "TRIC", "CTL", "GATE", "GATES", "POT_A", "POT_B", "POT_W"}
PROVE = [(0, .5, .5), (.25, .5, .5), (.5, .5, .5), (.75, .5, .5), (1, .5, .5), (1, 0, .5), (1, 1, .5), (1, .5, 0), (1, .5, 1)]
for n, v in B.items():
    cambia = {("HP", "X1"): v["R"], ("BP", "X2"): v["R"], ("M1", "BP"): v["C"], ("M2", "LP"): v["C"], ("GW", "NO"): v["RG"]}; visti = set()   # per collegamento, non per valore
    tab = lambda f: "table(kk," + ",".join("%d,%.6g" % (i + 1, f(*p)) for i, p in enumerate(PROVE)) + ")"
    lim = lambda t: min(max(t, 1e-5), 1 - 1e-5)
    f = lambda t: (valori.vt.curva(v["RT"], v["RB"], v["RL"], t) - .25) / 4
    n_ = ["* GENERATO da simula.py dalla scheda cella-eq.py: non toccare a mano. Banda %d %s" % (n, v["nome"]), ".include ../../../sim/lib/opamp-audio.inc", "VP vp 0 18", "VM vm 0 -18", "Vin IN 0 AC 1",
          ".step param kk 1 9 1", ".param tg=" + tab(lambda g, w, p: lim(g)), ".param al=" + tab(lambda g, w, p: lim((10 ** (w * 1.0) - 1) / 9)), ".param D=" + tab(lambda g, w, p: f(p)),
          "Rg1 0 GW {10k*tg}", "Rg2 GW DQ {10k*(1-tg)}", "Rw1 WB WW {1k*al}", "Rw2 WW BP {1k*(1-al)}", "Rt1 0 CT {10k*%.4f}" % v["x"], "Rt2 CT DQ {10k*%.4f}" % (1 - v["x"])]
    for p in P:
        a = list(p.nets.values())
        if p.ref[0] in "RC" and p.ref[:2] != "RV" and len(a) == 2 and not set(a) & FUORI and not set(a) <= {"AGND", "+18V", "-18V"}:
            q = num(p.value); w = tuple(a); visti.add(w); n_.append("%s_%s %s %s %s" % (p.ref[0], p.ref, nn(a[0]), nn(a[1]), "%.6g" % cambia[w] if w in cambia else q))
    for ref, sez, mod in (("U1", "ABCD", "OP1654"), ("U2", "AB", "OP1612")):
        for s in sez:
            k = {"A": (3, 2, 1), "B": (5, 6, 7), "C": (10, 9, 8), "D": (12, 13, 14)}[s]; n_.append("X%s%s %s vp vm %s" % (ref, s, " ".join(nn(byref[ref].nets[str(i)]) for i in k), mod))
    q = byref["U3"].nets
    for com, on, off, sel in ((14, 13, 12, 11), (15, 1, 2, 10)):
        assert q[str(off)] == "AGND" and q[str(sel)] == "GATES"; c, o = q[str(com)], q[str(on)]
        n_ += ["Vs%d %s y%d 0" % (com, c, com), "Ro%d y%d 0 60" % (com, com), "F%d 0 %s Vs%d {D}" % (com, o, com), "Rl%d %s 0 1g" % (com, o)]
    assert set(cambia) <= visti, "pezzo della variante non trovato"
    n_ += [".ac dec 100 10 40k", ".meas ac mx MAX mag(V(OUT)) FROM 10 TO 40k", ".meas ac mn MIN mag(V(OUT)) FROM 10 TO 40k", ".meas ac bp MAX mag(V(BP))", ".meas ac f0 WHEN mag(V(BP))=bp*0.99999", ".meas ac f1 WHEN mag(V(BP))=bp*0.70711 CROSS=1", ".meas ac f2 WHEN mag(V(BP))=bp*0.70711 CROSS=2", ".end", ""]
    open(os.path.join(HERE, "sim-banda%d.cir" % n), "w").write("\n".join(n_))
print("scritti 5 netlist")
