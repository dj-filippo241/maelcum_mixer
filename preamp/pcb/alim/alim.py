"""ALIM del PREAMP (todo 641): dall'alimentatore a spina Yamaha PA-30 (35 V alternata con presa centrale, cioe' 17,5-0-17,5 V, 1,4 A) ai +-17 V per tutte le schede (dec. 216).

Onda intera: quattro diodi, un fusibile per avvolgimento, 2 x 3300 uF per ramo, 1,5 ohm prima di ogni regolatore (toglie calore ai chip), LM317T e LM337T avvitati al telaio (con isolante). Simulazione: sim-alim.cir, sim-spegni.cir, conti.py.
Sette uscite a 5 poli, due schede per uscita. J9 porta al silenzio della IO la traccia della tensione alternata.
Pinout: LM317 TI SLVS044 (1 ADJ, 2 OUT, 3 IN), LM337 TI SLVS047 (1 ADJ, 2 IN, 3 OUT), simboli di KiCad. Valori [PROVVISORIO].
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from comune import *
d = Scheda("alim", HERE, "PREAMP ALIM: 17.5-0-17.5 VAC in, regulated +-17 V", board=(100, 100), rev="0.2-bozza")
d.power_nets("AC1", "AC2", "AC1F", "AC2F", "RAW+", "RAW-", "RIN+", "RIN-", width=1.5); d.power_nets("PGND", width=2.0); d.power_nets("+18V", "-18V", width=1.0)
f = d.fisso; CP = "Device:C_Polarized"; D18 = "Capacitor_THT:CP_Radial_D18.0mm_P7.50mm"; D8 = "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm"
def dio(a, k, x, y, rot=0, v="SS310", fp="Diode_SMD:D_SMC", sym="Device:D_Schottky", note=""): d.part("D", sym, v, fp, {1: k, 2: a}, place=(x, y, rot), note=note)

d.block = "INGRESSO 17,5-0-17,5 V alternata, fusibili, raddrizzatori"
d.xh("J1", ["AC1", "PGND", "PGND", "AC2"], "17,5-0-17,5 V~ dalla presa", (8, 27, 90))
for r, y, n in ((1, 22, "1"), (2, 31.2, "2")):
    d.part("F", "Device:Fuse", "T2A 5x20", "Fuse:Fuseholder_Clip-5x20mm_Littelfuse_111_Inline_P20.00x5.00mm_D1.05mm_Horizontal", {1: "AC" + n, 2: "AC%sF" % n}, ref="F" + n, place=(29, y, 0), note="uno per avvolgimento")
    dio("RAW-", "AC%sF" % n, 51, y + .8); dio("AC%sF" % n, "RAW+", 62, y + .8, 180)
for x, a, b in ((17, "RAW+", "PGND"), (37, "RAW+", "PGND"), (58, "PGND", "RAW-"), (78, "PGND", "RAW-")): f("C", CP, "3300u 50V", D18, a, b, x, 47)
# PGND porta i picchi dei raddrizzatori (~4 A) e si unisce alla massa pulita in un punto solo, dopo i condensatori (confronto-schede.md)
for k, y in ((90, 59), (91, 62)): d.part("R", "Device:R", "0 ohm 1206", "Resistor_SMD:R_1206_3216Metric", {1: "PGND", 2: "AGND"}, ref="R%d" % k, place=(47.5, y, 0), note="unico punto fra massa dei picchi e massa pulita; due in parallelo per sicurezza")
d.zone = [("PGND", 3.5, 20, 88, 60)]
dio("AC1F", "ACD", 76, 27, v="1N4148W", fp="Diode_SMD:D_SOD-123", sym="Diode:1N4148W"); d.Rf("ACD", "ACS", "10k", 82, 27)
d.xh("J9", ["ACS", "AGND"], "alternata presente", (93, 18, 270))

d.block = "REGOLATORI +-18 V"
for k, x, a, b in ((92, 47.4, "RAW+", "RIN+"), (93, 51.6, "RAW-", "RIN-")): d.part("R", "Device:R", "1.5 1W 2512", "Resistor_SMD:R_2512_6332Metric", {1: a, 2: b}, ref="R%d" % k, place=(x, 12.3, 90), note="0,5 W al massimo: calore tolto al regolatore")
d.part("U", "Regulator_Linear:LM317_TO-220", "LM317T", "Package_TO_SOT_THT:TO-220-3_Vertical", {1: "ADJ+", 2: "+18V", 3: "RIN+"}, ref="U1", place=(30, 6, 0), note="aletta al telaio con isolante: fino a ~5 W")
d.part("U", "Regulator_Linear:LM337_TO220", "LM337T", "Package_TO_SOT_THT:TO-220-3_Vertical", {1: "ADJ-", 2: "RIN-", 3: "-18V"}, ref="U2", place=(70, 6, 0), note="aletta al telaio con isolante: fino a ~5 W")
d.Rf("+18V", "ADJ+", "120 1%", 20, 12, note="17,0 V: margine con la rete bassa e op-amp sotto i 36 V raccomandati"); d.Rf("ADJ+", "AGND", "1.5k 1%", 20, 15.5)
d.Rf("-18V", "ADJ-", "120 1%", 80, 12); d.Rf("ADJ-", "AGND", "1.5k 1%", 80, 15.5)
S = dict(v="1N4148W", fp="Diode_SMD:D_SOD-123", sym="Diode:1N4148W")
f("C", "Device:C", "10u 25V X7R", C12, "ADJ+", "AGND", 27, 15.5, note="rumore"); dio("ADJ+", "+18V", 27, 12, **S)
f("C", "Device:C", "10u 25V X7R", C12, "AGND", "ADJ-", 73, 15.5); dio("-18V", "ADJ-", 73, 12, **S)
f("C", "Device:C", "1u 50V X7R", C12, "RIN+", "AGND", 36, 15.5); f("C", "Device:C", "1u 50V X7R", C12, "AGND", "RIN-", 63.5, 15.5)
f("C", CP, "47u 35V", CP6, "+18V", "AGND", 14, 10, note="vicino al regolatore"); f("C", CP, "47u 35V", CP6, "AGND", "-18V", 88, 9, note="LM337: senza, puo' oscillare")
A = dict(v="S1M", fp="Diode_SMD:D_SMA", sym="Device:D")
dio("+18V", "RIN+", 43, 8, 90, note="spegnimento", **A); dio("RIN-", "-18V", 56, 8, 90, **A)
f("C", CP, "220u 35V", D8, "+18V", "AGND", 14, 66); f("C", CP, "220u 35V", D8, "AGND", "-18V", 26, 66)
dio("AGND", "+18V", 38, 66, note="se un ramo parte prima dell'altro", **A); dio("-18V", "AGND", 47, 66, **A)
d.Rf("+18V", "LP", "4.7k", 56, 65); d.part("D", "Device:LED", "verde", "LED_SMD:LED_0805_2012Metric", {1: "AGND", 2: "LP"}, place=(61, 65, 0))
d.Rf("AGND", "LN", "4.7k", 56, 69); d.part("D", "Device:LED", "verde", "LED_SMD:LED_0805_2012Metric", {1: "-18V", 2: "LN"}, place=(61, 69, 0))

d.block = "USCITE: due schede per uscita"
P = ["+18V", "AGND", "AGND", "AGND", "-18V"]
for n, x in enumerate((17, 33.5, 50, 66.5, 83), 2): d.xh("J%d" % n, P, "alimentazione +-18", (x, 88, 0))
d.xh("J7", P, "alimentazione +-18", (93, 40, 270)); d.xh("J8", P, "alimentazione +-18", (93, 62, 270))
d.fori()
d.audio_rules = {"sensibili": r"^ADJ[+-]$", "rumorose": r"^(AC[12]F?|ACD)$", "regolatori": []}
if __name__ == "__main__": d.build(route="--no-route" not in sys.argv)
