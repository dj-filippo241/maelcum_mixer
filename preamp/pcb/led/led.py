"""LED del PREAMP (todo 641): cinque LED di banda a tre colori e il meter d'uscita. I LED stanno sul frontale, collegati coi fili.

Circuito e soglie della dec. 177 (five-way-led-livello.md, five-way-comandi.py): verde da -18, giallo +12, rosso +18 dBu, rosso tenuto 0,5 s.
Differenza: i tagli si muovono, quindi niente banco d'analisi fisso. I LED leggono le bande vere dalla KILL, PRIMA di kill, EQ e
 saturazione; l'uscita la mostra il meter. Meter: 10 LED da 3 dB, l'ultimo a +21 dBu: 2 dB prima che l'uscita tagli (+23 coi ±17 V).
TL072H (40 V). LM339 TI. LM3915: V+ a 18 V, LED a 5 V. Valori [PROVVISORIO].
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from comune import *
from pcbgen import libsym
SO14 = "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm"; SOT = "Package_TO_SOT_SMD:SOT-23"
d = Scheda("led", HERE, "PREAMP LED: band level LEDs and output meter", board=(100, 100), rev="0.1-bozza")
d.power_nets("+5V", width=0.5)
f = d.fisso
def C(a, b, v, x, y, rot=0): f("C", "Device:C", v, C12 if "u" in v else C08, a, b, x, y, rot)
def D(a, k, x, y, rot=0): d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": a, "K": k}, place=(x, y, rot))
d.block = "CONNETTORI"
d.xh("J1", ["+18V", "AGND", "AGND", "AGND", "-18V"], "alimentazione +-18", (8, 20, 90))
d.xh("J2", ["L1", "L2", "L3", "L4", "L5", None, "AGND", "AGND"], "livelli dalla KILL", (8, 46, 90)); d.xh("J3", ["MET", "AGND"], "dalla NASTRO", (8, 68, 90))
d.xh("J4", ["+5V"] + ["%s%d" % (c, n) for n in range(1, 6) for c in "GR"], "LED di banda, anodo comune", (93, 30, 270))
d.xh("J5", ["+5V"] + ["M%d" % n for n in range(1, 11)], "LED del meter", (93, 66, 270)); d.fori()
d.block = "ALIMENTAZIONE e soglie"
f("C", "Device:C_Polarized", "47u 35V", CP6, "+18V", "AGND", 15, 7); f("C", "Device:C_Polarized", "47u 35V", CP6, "AGND", "-18V", 23, 7)
d.part("U", "Regulator_Linear:LM317_TO-252", "LM317MDT", "Package_TO_SOT_SMD:TO-252-2", {1: "ADJ", 2: "+5V", 3: "+18V"}, ref="U7", place=(36, 8, 0), note="5,0 V per i LED: fino a ~0,7 W")
d.Rf("+5V", "ADJ", "240 1%", 46, 5); d.Rf("ADJ", "AGND", "715 1%", 46, 8.5); C("+5V", "AGND", "10u 16V X7R", 46, 12)
for n, (a, b, v) in enumerate((("+18V", "VR", "147k 1%"), ("VR", "VY", "12.7k 1%"), ("VY", "VG", "12.4k 1%"), ("VG", "AGND", "402 1%"), ("+5V", "VTL", "10k"), ("VTL", "AGND", "10k"))): d.Rf(a, b, v, 53.5 + 5.2 * n, 5)
for n, a in enumerate(("VR", "VY", "VG", "VTL")): C(a, "AGND", "100n X7R", 56 + 6 * n, 9)
def rivela(sig, t, y, alto):
    """partitore, superdiodo, tenuta 0,3 s, buffer"""
    d.Rf(sig, "I" + t, alto, 18, y - 4.5); d.Rf("I" + t, "AGND", "10k 1%", 18, y - 1.5)
    d.part("U", "Amplifier_Operational:OPA1612AxD", "TL072HIDR", SOIC8, {3: "I" + t, 2: "H" + t, 1: "O" + t, 5: "H" + t, 6: "E" + t, 7: "E" + t, 8: "+18V", 4: "-18V"}, ref="U1%s" % t, place=(27, y - 1, 0))
    C("+18V", "AGND", "100n X7R", 18, y + 1.5); C("AGND", "-18V", "100n X7R", 18, y + 4.5)
    d.Rf("O" + t, "A" + t, "1k", 35.5, y - 4.5); D("A" + t, "H" + t, 35.5, y - 1.5); C("O" + t, "H" + t, "47p C0G", 35.5, y + 1.5); d.Rf("H" + t, "AGND", "3M", 35.5, y + 4.5); C("H" + t, "AGND", "100n C0G", 41.5, y + 4.5)
for n in range(1, 6):
    t, y = str(n), 8 + 14.2 * n
    d.block = "LED BANDA " + t; rivela("L" + t, t, y, "24k 1%")
    d.part("U", "Comparator:LM339", "LM339DR", SO14, {7: "VR", 6: "E" + t, 1: "LT" + t, 5: "LT" + t, 4: "VTL", 2: "LQ" + t, 9: "VY", 8: "E" + t, 14: "KR" + t, 11: "VG", 10: "E" + t, 13: "KG" + t, 3: "+5V", 12: "AGND"}, ref="U2" + t, place=(54, y, 0))
    C("+5V", "AGND", "100n X7R", 45, y - 4.5); d.Rf("+5V", "LT" + t, "750k", 44.5, y - 1.5, note="rosso tenuto 0,5 s"); C("LT" + t, "AGND", "1u 25V X7R", 45, y + 1.5)
    d.Rf("+5V", "LQ" + t, "10k", 64, y - 4.5); D("KR" + t, "LQ" + t, 64, y - 1.5); d.part("Q", "Transistor_FET:2N7002", "2N7002", SOT, {1: "LQ" + t, 2: "KG" + t, 3: "F" + t}, ref="Q" + t, place=(64, y + 2.7, 0), note="spegne il verde mentre il rosso e' tenuto")
    d.Rf("R" + t, "KR" + t, "1k", 71, y - 4.5); d.Rf("G" + t, "F" + t, "1k", 71, y - 1.5)
d.block = "METER"; rivela("MET", "6", 92, "1.27k 1%")
d.part("U", libsym("Driver_LED:LM3914N"), "LM3915N-1", "Package_DIP:DIP-18_W7.62mm", dict({"V+": "+18V", "V-": "AGND", "RLO": "AGND", "SIG": "E6", "RHI": "+5V", "MODE": "+18V", "REFOUT": "MR", "REFADJ": "AGND"}, **{"LED%d" % n: "M%d" % n for n in range(1, 11)}), ref="U8", place=(58, 91, 90), note="barra; il primo LED e' il piu' basso")
d.Rf("MR", "AGND", "6.2k", 76, 88, note="~2 mA per LED"); C("+18V", "AGND", "100n X7R", 76, 92)
d.audio_rules = {"sensibili": r"^NESSUNA$", "rumorose": r"^([MGR]\d+)$", "regolatori": []}
if __name__ == "__main__": d.build(route="--no-route" not in sys.argv)
