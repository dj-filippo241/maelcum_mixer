"""Prove di IO e LED dai collegamenti VERI delle schede.   Uso: <python di KiCad> preamp/pcb/simula_io_led.py
io/sim-ac.cir: kk 1-4 = differenziale con INGRESSO a 1 / 0,75 / 0,5 / 0; kk 5 = segnale uguale sui due fili (disturbo) a 0,75;
 al posto di tutte le altre schede c'e' un generatore ideale -1 fra SEND e RET (la catena vera inverte).
io/sim-silenzio.cir: accensione, spina staccata a 4 s.   led/sim-led.cir: banda 1, 1 kHz, livello che sale a gradini."""
import importlib.util, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
def carica(n):
    s = importlib.util.spec_from_file_location("sch_" + n, "%s/%s/%s.py" % (H, n, n)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.d.parts
def num(v):
    v = v.split()[0]; q = re.match(r"^(\d+)([kRnup])(\d+)$", v); return (q[1] + "." + q[3] + q[2] if q else v).replace("M", "meg")
NN = {"AGND": "0", "+18V": "vp", "-18V": "vm", "+5V": "v5", None: "nc", "AC": "AFREDDO", "VM": "VOLM"}; f = lambda x: NN.get(x, x)   # AC e vm hanno gia' un altro senso nel netlist
def passivi(P, reti=None, senza=()):
    n = []
    for p in P:
        a = [f(x) for x in p.nets.values()]
        if p.ref[0] not in "RCDF" or p.ref.startswith("FB") is False and p.ref[0] == "F" or (reti and not set(a) & reti) or set(a) & set(senza): continue
        if len(a) != 2 or set(a) <= {"0", "vp", "vm", "v5"}: continue
        if p.ref[0] == "D": n.append("D_%s %s %s D4148" % (p.ref, f(p.nets["2"]), f(p.nets["1"])))
        elif p.ref[:2] == "FB": n.append("R_%s %s %s .2" % (p.ref, *a))
        else: n.append("%s_%s %s %s %s" % (p.ref[0], p.ref, *a, num(p.value)))
    return n
def scrivi(p, n): open(os.path.join(H, p), "w").write("\n".join(["* GENERATO da simula_io_led.py: non toccare a mano", ".include ../../../sim/lib/opamp-audio.inc", ".model D4148 D(Is=2.52n Rs=0.568 N=1.752 Cjo=4p M=0.4 tt=20n)"] + n + [".end", ""]))
IO = carica("io"); by = {p.ref: p for p in IO}
SIL = {"ACS", "ACI", "V9", "V3", "TI", "TD", "G", "KD", "KP"}
n = ["VP vp 0 17", "VM vm 0 -17"] + passivi(IO, senza=SIL)
for u in ("U1", "U2"):
    for s, k in zip("ABCD", ((3, 2, 1), (5, 6, 7), (10, 9, 8), (12, 13, 14))): n.append("X%s%s %s OPL" % (u, s, " ".join(f(by[u].nets[str(i)]) for i in k)))
K = by["K1"].nets; n += ["Rk1 %s %s .1" % (K["3"], K["4"]), "Rk2 %s %s .1" % (K["6"], K["5"])]
n += [".step param kk 1 5 1", ".param x={if(kk==1,1,if(kk==3,.5,if(kk==4,0,.75)))}", "Rp1 VD VW {10k*(1-x)+1}", "Rp2 VW VB {10k*x+1}", "Vg g 0 AC 1", "Eh XH 0 g 0 {if(kk==5,1,.5)}", "Ec XC 0 g 0 {if(kk==5,1.0,-.5)}",
      "Ex RET 0 SEND 0 -1", "Eo o 0 YH YC 1", "Rl YH YC 10k", ".ac dec 20 5 1meg"] + [".meas ac g%s FIND V(o) AT %s" % (t, x) for t, x in (("20", 20), ("50", 50), ("1k", 1000), ("20k", 2e4), ("200k", 2e5))] + [".meas ac mx MAX mag(V(o)) FROM 10 TO 1meg"]
LIN = [".subckt OPL p n o", "E1 a 0 p n 1e6", "R1 a b 5005", "C1 b 0 1.59u", "E2 o 0 b 0 1", ".ends"]   # senza limiti: col limite il .op si ferma sui rail
scrivi("io/sim-ac.cir", LIN + n)
t = [x.replace("OPL", "vp vm OP1654") for x in n if not x.startswith((".step", ".meas", ".ac", "Vg", ".param"))]   # prova nel tempo, coi limiti: 1 kHz, +20 dBu
scrivi("io/sim-tempo.cir", [".param x=.75 kk=2", "Vg g 0 SINE(0 10.95 1k)"] + t + [".options cshunt=1e-15", ".tran 0 60m 40m 1u uic", ".meas tran pk MAX V(o)", ".meas tran ingr MAX V(g)", ".four 1k 8 V(o)"])
U = by["U3"].nets; n = passivi(IO, reti=SIL); n = [x for x in n if not x.startswith("D_")]
D = by[next(p.ref for p in IO if p.ref[0] == "D" and "KD" in p.nets.values())].nets
n += ["VP vp 0 PWL(0 0 60m 17 4.09 17 4.3 0)", "Ve ac 0 SINE(0 26 50 0 0 0 200)", "Da ac acd D4148", "Ra acd ACS 10k", "Dk %s %s D4148" % (f(D["2"]), f(D["1"])), "Rcoil KP cc 1315", "Lcoil cc KD .5", ".model CMP SW(Ron=60 Roff=1g Vt=0 Vh=-1m)", ".model MOS SW(Ron=3 Roff=1g Vt=2.2 Vh=-.2)", "Sq KD 0 G 0 MOS"]
for a, b, o in ((3, 2, 1), (5, 6, 7)): n.append("Sc%d %s 0 %s %s CMP" % (o, f(U[str(o)]), f(U[str(b)]), f(U[str(a)])))
n += [".tran 0 4.6 0 50u uic", ".meas tran on FIND time WHEN I(Lcoil)=7m RISE=1", ".meas tran ion AVG I(Lcoil) FROM 3 TO 3.9", ".meas tran volte MIN I(Lcoil) FROM 2.2 TO 4", ".meas tran off FIND time WHEN I(Lcoil)=1m FALL=LAST", ".meas tran vpoff FIND V(vp) WHEN I(Lcoil)=1m FALL=LAST"]
scrivi("io/sim-silenzio.cir", n)
L = carica("led"); bl = {p.ref: p for p in L}
B = {"I1", "H1", "O1", "A1", "E1", "VR", "VY", "VG"}
n = [".include ../../../sim/five-way/led-livello.inc", "VP vp 0 17", "VM vm 0 -17", "V5 v5 0 5"] + passivi(L, reti=B) + ["Rkill BAND L1 1k", "Vb BAND 0 SINE(0 1 1k)"]
n = [x for x in n if not x.startswith("Vb ")] + ["Bb BAND 0 V=sin(6283.2*time)*1.0954*pow(10,(-24+48*time/.8)/20)"]
o = bl["U11"].nets
for s, k in zip("AB", ((3, 2, 1), (5, 6, 7))): n.append("X1%s %s vp vm OPDETC" % (s, " ".join(f(o[str(i)]) for i in k)))
E1 = f(bl["U21"].nets["6"]); n += [".tran 0 .8 0 20u"] + [".meas tran t%s FIND time WHEN V(%s)=V(%s) RISE=1" % (s, E1, s) for s in ("VG", "VY", "VR")]
scrivi("led/sim-led.cir", n)
# meter: MET parte da 1k sulla NASTRO, 6 dB sotto l'uscita; la rampa e' in dBu d'uscita, da -12 a +25
o = bl["U16"].nets; n = [".include ../../../sim/five-way/led-livello.inc", "VP vp 0 17", "VM vm 0 -17"] + passivi(L, reti={"I6", "H6", "O6", "A6", "E6"}) + ["Rmet DY MET 1k"]
n.append("Bd DY 0 V=sin(6283.2*time)*1.0954*pow(10,(-12+37*time/1.2)/20)/2")
for s, k in zip("AB", ((3, 2, 1), (5, 6, 7))): n.append("X6%s %s vp vm OPDETC" % (s, " ".join(f(o[str(i)]) for i in k)))
n += [".tran 0 1.2 0 20u"] + [".meas tran m%d FIND -12+37*time/1.2 WHEN V(E6)=%.4f RISE=1" % (i, 5.0 * 10 ** (-3 * (10 - i) / 20)) for i in range(1, 11)]
scrivi("led/sim-meter.cir", n)
