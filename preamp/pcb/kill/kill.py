"""KILL del PREAMP (todo 641): logica delle cinque levette, kill della SUPER, somma finale, primo filtro a 60 kHz.

Kill: la levetta (a massa = banda spenta) passa al 74HC74 solo quando la banda attraversa lo zero (dec. 164).
 Comparatore -> fronte (74HC14 + 74HC86, ~0,2 us) -> orologio del flip-flop -> KILL_N verso la scheda TAGLIO della banda.
 Banda muta: sulla soglia c'e' un triangolo di ~+-13 mV a ~100 Hz, quindi lo zero arriva comunque entro ~10 ms. Sostituisce
 il tempo massimo del 5-way (XOR, Schmitt e tre diodi per via). Il triangolo non tocca l'audio.
Audio: SUM_IN + (SUPER dopo il kill) -> somma invertente -> passa-basso Butterworth del 3o ordine a 60 kHz -> OUT.
Pinout: 74HC TI (five-way.py); LM339 TI; CD74HC4053 TI SCHS122O. Valori [PROVVISORIO].
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from comune import *
SO14 = "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm"
def porte(nome, pin_in, pin_out, desc): return boxsym(nome, [(str(p), n, "input") for p, n in pin_in], [(str(p), n, "output") for p, n in pin_out] + [("14", "VCC", "power_in"), ("7", "GND", "power_in")], fp=SO14, desc=desc)
HC86 = porte("74HC86", [(1, "1A"), (2, "1B"), (4, "2A"), (5, "2B"), (9, "3A"), (10, "3B"), (12, "4A"), (13, "4B")], [(3, "1Y"), (6, "2Y"), (8, "3Y"), (11, "4Y")], "Quad XOR. Pinout TI SCLS100F (five-way.py)")
HC14 = porte("74HC14", [(1, "1A"), (3, "2A"), (5, "3A"), (9, "4A"), (11, "5A"), (13, "6A")], [(2, "1Y"), (4, "2Y"), (6, "3Y"), (8, "4Y"), (10, "5Y"), (12, "6Y")], "Sei inverter Schmitt. Pinout TI SCLS085L (five-way.py)")
HC74 = porte("74HC74", [(1, "1CLR"), (2, "1D"), (3, "1CLK"), (4, "1PRE"), (13, "2CLR"), (12, "2D"), (11, "2CLK"), (10, "2PRE")], [(5, "1Q"), (6, "1QN"), (9, "2Q"), (8, "2QN")], "Due flip-flop D. Pinout TI SCLS094F (five-way.py)")

d = Scheda("kill", HERE, "PREAMP KILL: zero-cross kill logic, final sum, 60 kHz filter", board=(100, 100), rev="0.1-bozza")
d.posti = {"U1": (29, 30), "U2": (24, 47), "U3": (59, 39), "U4": (59, 64), "U5": (32, 81), "U6": (57, 81), "U7": (77, 87), "U10": (74, 23.5), "U11": (74, 57), "U12": (76, 73)}
VIE = {1: "BAND1", 2: "BAND2", 3: "BAND3", 4: "BAND4", 5: "HP_IN"}

d.block = "CONNETTORI"
d.xh("J1", ["+18V", "AGND", "AGND", "AGND", "-18V"], "alimentazione +-18", (8, 26, 90))
d.xh("J2", ["HP_IN", "AGND", "SUM_IN", "AGND"], "dal TAGLIO 4", (8, 46, 90))
d.xh("J3", ["BAND1", "BAND2", "BAND3", "BAND4", "AGND", "AGND"], "bande dai TAGLI", (8, 70, 90))
d.xh("J4", ["OUT", "AGND"], "uscita", (8, 86, 90))
d.xh("J5", ["KILL1", "KILL2", "KILL3", "KILL4", "AGND", "AGND"], "kill ai TAGLI", (93, 18, 270))
d.xh("J6", ["KSW1", "KSW2", "KSW3", "KSW4", "KSW5", "AGND", "AGND"], "levette", (93, 43, 270))
d.xh("J7", ["L1", "L2", "L3", "L4", "L5", "LOUT", "AGND", "AGND"], "livelli per i LED", (93, 72, 270))
d.fori()
d.block = "ALIMENTAZIONE +-18 e +-4,5"; d.alimentazione()

d.block = "SOMMA FINALE e filtro 60 kHz"
d.R("SUM_IN", "NS", "10k" + P01); d.R("HP_IN", "XK", "10k" + P01); d.R("NS", "SO", "10k" + P01)
d.R("SO", "F1", "1.2k 1%"); d.C("F1", "AGND", "2.2n 1% C0G")
d.R("F2", "F3", "1.33k 1%"); d.R("F3", "F4", "1.33k 1%"); d.C("F3", "FO", "3.9n 1% C0G"); d.C("F4", "AGND", "1n 1% C0G")
d.R("FO", "OUT", "22")
d.stab(("NS", "SO"))
opa4(d, "U1", ("AGND", "NS", "SO"), ("F1", "F2", "F2"), ("F4", "FO", "FO"), ("AGND", "SPARE", "SPARE"), note="D di riserva")
d.block = "KILL SUPER"
d.hc("U2", ("XK", "NS", "AGND"), ("AGND",) * 3, ("AGND",) * 3, ("KILL5", "AGND", "AGND"), note="due sezioni libere a massa")

d.block = "ZERO DELLE BANDE (LM339B)"
LM = "Comparator:LM339"
def cmp4(ref, s):
    """s = quattro (ingresso +, ingresso -, uscita); pin LM339: 5 4 2, 7 6 1, 9 8 14, 11 10 13"""
    p = {3: "+4V5", 12: "AGND"}
    for (a, b, c), q in zip(((5, 4, 2), (7, 6, 1), (9, 8, 14), (11, 10, 13)), s): p.update({a: q[0], b: q[1], c: q[2]})
    d.part("U", LM, "LM339BIDR", SO14, p, ref=ref); d.C("+4V5", "AGND", "100n")
def via(n):
    t = str(n)
    d.R(VIE[n], "CI" + t, "22k"); d.R("ZC" + t, "CI" + t, "22M", note="isteresi +-2 mV"); d.R("+4V5", "ZC" + t, "4.7k")
    d.part("D", "Device:D_Schottky", "BAT54WS", "Diode_SMD:D_SOD-323", {"A": "AGND", "K": "CI" + t}, ref="D" + t,
           place=((41, 51, 0), (47, 51, 0), (53, 51, 0), (59, 51, 0), (28, 62, 0))[n - 1], note="l'ingresso resta sopra -0,3 V. Nessun diodo verso +4V5: la sua perdita su 22k spostava la soglia di 20 mV e le bande mute non scattavano")
    return ("CI" + t, "DITH", "ZC" + t)
s_ = [via(k) for k in (1, 2, 3, 4)]
cmp4("U3", s_)
d.block = "ZERO DELLA SUPER e triangolo lento"
s5 = via(5)
d.R("+4V5", "OV", "100k"); d.R("OV", "AGND", "100k"); d.R("OQ", "OV", "100k"); d.R("+4V5", "OQ", "4.7k")
d.R("OQ", "OC", "10k"); d.C("OC", "AGND", "680n X7R", C12, note="~100 Hz")
d.C("OC", "OD", "1u 25V X7R"); d.R("OD", "DITH", "47k"); d.R("DITH", "AGND", "1k", note="~+-13 mV: sopra errore LM339B 5,5 + isteresi 2,3 + corrente d'ingresso 1,1 mV")
cmp4("U4", [s5, ("OV", "OC", "OQ"), ("AGND", "+4V5", None), ("AGND", "+4V5", None)])

d.block = "FRONTI (74HC14)"
for n in VIE: d.R("ZC%d" % n, "ZR%d" % n, "1k"); d.C("ZR%d" % n, "AGND", "220p C0G")
p = {14: "+4V5", 7: "AGND", 13: "AGND", 12: None}
for n, (a, y) in zip(VIE, ((1, 2), (3, 4), (5, 6), (9, 8), (11, 10))): p.update({a: "ZR%d" % n, y: "ZN%d" % n})
d.part("U", HC14, "74HC14D", SO14, p, ref="U5"); d.C("+4V5", "AGND", "100n")
d.block = "FRONTI (74HC86)"
for ref, vie in (("U6", (1, 2, 3, 4)), ("U7", (5,))):
    p = {14: "+4V5", 7: "AGND"}
    for i, (a, b, y) in enumerate(((1, 2, 3), (4, 5, 6), (9, 10, 8), (12, 13, 11))):
        if i < len(vie): n = vie[i]; p.update({a: "ZC%d" % n, b: "ZN%d" % n, y: "CK%d" % n})
        else: p.update({a: "AGND", b: "AGND", y: None})
    d.part("U", HC86, "74HC86D", SO14, p, ref=ref, note="impulso basso ~0,2 us a ogni zero; il flip-flop scatta alla fine"); d.C("+4V5", "AGND", "100n")
for ref, vie in (("U10", (1, 2)), ("U11", (3, 4)), ("U12", (5,))):
    d.block = "STATO DEI KILL " + " ".join(str(v) for v in vie)
    p = {14: "+4V5", 7: "AGND"}
    for i, (dd, ck, pre, clr, q, qn) in enumerate(((2, 3, 4, 1, 5, 6), (12, 11, 10, 13, 9, 8))):
        p.update({pre: "+4V5", clr: "+4V5", qn: None})
        if i < len(vie):
            n = vie[i]; p.update({dd: "KD%d" % n, ck: "CK%d" % n, q: "KILL%d" % n})
            d.R("+4V5", "KSW%d" % n, "10k"); d.R("KSW%d" % n, "KD%d" % n, "10k", note="antirimbalzo 1 ms"); d.C("KD%d" % n, "AGND", "100n X7R")
        else: p.update({dd: "AGND", ck: "AGND", q: None})
    d.part("U", HC74, "74HC74D", SO14, p, ref=ref); d.C("+4V5", "AGND", "100n")
d.block = "LIVELLI verso la scheda dei LED"
for i, (a, b) in enumerate((("BAND1", "L1"), ("BAND2", "L2"), ("BAND3", "L3"), ("BAND4", "L4"), ("HP_IN", "L5"), ("FO", "LOUT"))): d.Rf(a, b, "1k", 22 + 8 * i, 92)
d.block = "PUNTI DI MISURA"; d.misure(("SO", "FO", "DITH", "CK1", "AGND"))
d.audio_rules = {"sensibili": r"^(NS|F4)$", "cavo": r"^KSW\d$", "rumorose": r"^(CK\d|ZC\d|ZN\d|KILL\d|OQ|[+-]4V5)$", "regolatori": ["U8", "U9"]}
if __name__ == "__main__": d.build(route="--no-route" not in sys.argv)
