"""Prove della KILL dai collegamenti VERI della scheda.   Uso: <python di KiCad> preamp/pcb/kill/simula.py
sim-ac.cir: kk 1 = SUM_IN, 2 = HP_IN accesa, 3 = HP_IN col kill (interruttore 120 ohm, 1,6 pF).
sim-logica.cir: banda 1 a 40 Hz 2,19 Vp, banda 2 muta, banda 3 500 Hz, banda 4 muta con rumore di 1 mV, SUPER 10 kHz.
 Sui comparatori delle due bande mute c'e' il caso peggiore del datasheet: 5,5 mV di errore e 1,1 di corrente, uno per verso.
 Le levette chiudono a 61 ms e riaprono a 131 ms. Si legge quando scatta KILLn e quanto vale la banda in quell'istante."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kill as m
P = m.d.parts; by = {p.ref: p for p in P}; nn = lambda x: {"AGND": "0", "+18V": "vp", "-18V": "vm", "+4V5": "vl", "-4V5": "vn"}.get(x, x)
def num(v):
    v = v.split()[0]; q = re.match(r"^(\d+)([kRnup])(\d+)$", v); return (q[1] + "." + q[3] + q[2] if q else v).replace("M", "meg")
def base(reti, dentro):
    n = ["* GENERATO da simula.py dalla scheda kill.py: non toccare a mano", ".include ../../../sim/lib/opamp-audio.inc", "VP vp 0 18", "VM vm 0 -18", "VL vl 0 4.48"]
    for p in P:
        a = list(p.nets.values())
        if p.ref[0] in "RC" and len(a) == 2 and not set(a) <= {"AGND", "+18V", "-18V", "+4V5", "-4V5"} and not set(a) & {"ADJP", "ADJN"} and bool(set(a) & reti) == dentro:
            n.append("%s_%s %s %s %s" % (p.ref[0], p.ref, nn(a[0]), nn(a[1]), num(p.value)))
    return n
AUD = {"NS", "SO", "XK", "F1", "F2", "F3", "F4", "FO", "OUT", "LOUT"}
def scrivi(f, n): open(os.path.join(HERE, f), "w").write("\n".join(n + [".end", ""])); print(f)
n = base(AUD, True) + [".step param kk 1 3 1", "Vg g 0 AC 1", "Ea SUM_IN 0 g 0 {if(kk==1,1,0)}", "Eb HP_IN 0 g 0 {if(kk==1,0,1)}"]
for s, k in zip("ABCD", ((3, 2, 1), (5, 6, 7), (10, 9, 8), (12, 13, 14))): n.append("XU1%s %s vp vm OP1654" % (s, " ".join(nn(by["U1"].nets[str(i)]) for i in k)))
q = by["U2"].nets; assert (q["14"], q["13"], q["12"], q["11"]) == ("XK", "NS", "AGND", "KILL5")
n += ["Ron XK NS {if(kk==3,1g,60)}", "Coff XK NS 1.6p", "Rsh XK 0 {if(kk==3,120,1g)}"]
scrivi("sim-ac.cir", n + [".ac dec 40 20 1meg"] + [".meas ac g%s FIND mag(V(OUT)) AT %s" % (t, f) for t, f in (("20", 20), ("1k", 1000), ("10k", 1e4), ("20k", 2e4), ("60k", 6e4), ("250k", 2.5e5))])
n = base(AUD | {"L%d" % i for i in range(1, 6)}, False)
n += ["Vb1 BAND1 0 SINE(0 2.19 40)", "Vb2 BAND2 0 0", "Vb3 BAND3 0 SINE(0 2.19 500)", "Vb4 BAND4 0 SINE(0 1m 2k)", "Vb5 HP_IN 0 SINE(0 2.19 10k)", ".model DS D(Is=1u N=1.05 Rs=5 Cjo=10p)", ".model LEV SW(Ron=1 Roff=100meg Vt=.5 Vh=0)", "Vlev lev 0 PULSE(0 1 61m 1u 1u 70m 1)"]
for i in range(1, 6):
    a = by["D%d" % i].nets; n += ["Da%d %s %s DS" % (i, nn(a["2"]), nn(a["1"])), "Sl%d KSW%d 0 lev 0 LEV" % (i, i)]
c = 0
for r in ("U3", "U4"):
    for a, b, o in ((5, 4, 2), (7, 6, 1), (9, 8, 14), (11, 10, 13)):      # collettore aperto, guadagno 2e5, ritardo ~1 us
        a, b, o = (by[r].nets.get(str(z)) for z in (a, b, o)); c += 1
        if o: n += ["Bc%d k%d 0 V=limit(2e5*(V(%s)-V(%s)+%s),-1,1)" % (c, c, nn(a), nn(b), {2: "6.6m", 4: "-6.6m"}.get(c, "0")), "Rk%d k%d h%d 1k" % (c, c, c), "Ck%d h%d 0 1n" % (c, c), "Sc%d %s 0 0 h%d COLL" % (c, nn(o), c)]
n += [".model COLL SW(Ron=60 Roff=100meg Vt=0 Vh=-.1)"]
H = "Vhigh=4.48 Vlow=0 Td=15n Trise=15n Tfall=15n"
for a, y in ((1, 2), (3, 4), (5, 6), (9, 8), (11, 10), (13, 12)):
    c += 1; o = by["U5"].nets.get(str(y))
    if o: n.append("A%d %s 0 0 0 0 %s 0 0 SCHMITT Vt=2.2 Vh=.4 %s" % (c, nn(by["U5"].nets[str(a)]), o, H))
for r in ("U6", "U7"):
    for a, b, y in ((1, 2, 3), (4, 5, 6), (9, 10, 8), (12, 13, 11)):
        c += 1; o = by[r].nets.get(str(y))
        if o: n.append("A%d %s %s 0 0 0 0 %s 0 XOR Ref=2.24 %s" % (c, nn(by[r].nets[str(a)]), nn(by[r].nets[str(b)]), o, H))
for r in ("U10", "U11", "U12"):
    for dd, ck, pre, clr, qq in ((2, 3, 4, 1, 5), (12, 11, 10, 13, 9)):
        c += 1; x = by[r].nets; o = x.get(str(qq))
        if o: assert x[str(pre)] == x[str(clr)] == "+4V5"; n.append("A%d %s 0 %s 0 0 0 %s 0 DFLOP Ref=2.24 %s" % (c, x[str(dd)], x[str(ck)], o, H))
n += [".options cshunt=1e-15", ".tran 0 160m 20m 2u", ".meas tran dmax MAX V(DITH) FROM 40m TO 160m", ".meas tran dmin MIN V(DITH) FROM 40m TO 160m", ".meas tran tdit TRIG V(OQ) VAL=2.24 RISE=2 TARG V(OQ) VAL=2.24 RISE=6"]
for i, b in m.VIE.items():
    n += [".meas tran off%d FIND V(%s) WHEN V(KILL%d)=2.24 FALL=LAST" % (i, b, i), ".meas tran on%d FIND V(%s) WHEN V(KILL%d)=2.24 RISE=LAST" % (i, b, i)]
scrivi("sim-logica.cir", n)
