"""IO del PREAMP (todo 641): ingresso bilanciato, volume INGRESSO, uscita bilanciata, silenzio all'accensione e allo spegnimento.

Ingresso: ferrite, filtro anti-radio, due inseguitori, differenziale. Volume attivo a pot lineare: Vo = -2x/(1 + 2(1-x)):
 fondo = muto, meta' = -6 dB, 3/4 = 0 dB, fine = +6 dB. INVERTE, e con GROWL/NASTRO (che invertono) la catena torna diritta.
Uscita: caldo +1/2, freddo -1/2 del segnale, 47 ohm per filo. Guadagno intero preamp 1 con INGRESSO a 3/4.
Silenzio: rele' a riposo = XLR a massa. Suona ~1,5 s dopo l'accensione, si chiude appena manca l'alternata.
Rele' G6K-2F: pinout Omron come pcb/master/master-uscita.py. LM393 TI. Valori [PROVVISORIO].
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from comune import *
d = Scheda("io", HERE, "PREAMP IO: balanced in and out, input level, mute relay", board=(100, 100), rev="0.1-bozza")
d.posti = {"U1": (49, 27), "U2": (53, 54), "U3": (60, 78)}
def R(a, b, v, **k): d.R(a, b, v + P01, **k)
f = d.fisso; CP = "Device:C_Polarized"
d.block = "CONNETTORI"
d.xh("J1", ["+18V", "AGND", "AGND", "AGND", "-18V"], "alimentazione +-18", (93, 22, 270))
d.xh("J2", ["XH", "XC", "CHASSIS"], "XLR IN: 2 3 1", (8, 24, 90)); d.xh("J3", ["YH", "YC", "CHASSIS"], "XLR OUT: 2 3 1", (8, 58, 90))
d.xh("J4", ["VD", "VW", "VB"], "INGRESSO 10k lin", (93, 41, 270)); d.xh("J5", ["SEND", "AGND"], "al TAGLIO 1", (93, 55, 270))
d.xh("J6", ["RET", "AGND"], "dalla NASTRO", (93, 68, 270)); d.xh("J7", ["ACS", "AGND"], "dalla ALIM", (93, 82, 270))
d.fori(telaio=(1, 3)); d.power_nets("CHASSIS", width=0.8); d.zone = [("CHASSIS", 0.5, 0.5, 20, 69)]
f("C", CP, "47u 35V", CP6, "+18V", "AGND", 76, 8); f("C", CP, "47u 35V", CP6, "AGND", "-18V", 85, 8)
d.block = "INGRESSO BILANCIATO"
for t, y in (("H", 18), ("C", 28)):
    f("FB", "Device:FerriteBead_Small", "600R 1206", "Inductor_SMD:L_1206_3216Metric", "X" + t, "A" + t, 17, y)
    f("C", "Device:C", "100p C0G", C08, "A" + t, "CHASSIS", 17, y + 3.5)
    f("C", CP, "22u 25V bipolare", CP6, "A" + t, "B" + t, 25, y)
    d.Rf("B" + t, "P" + t, "470 0.1%", 17, 36 if t == "H" else 40); d.Rf("B" + t, "AGND", "100k 0.1%", 25, 36 if t == "H" else 40)
    for a, k, x in (("P" + t, "+18V", 33), ("-18V", "P" + t, 33)): d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": a, "K": k}, place=(33, (12 if t == "H" else 36) + (0 if a[0] == "P" else 3.5), 0))
f("C", "Device:C", "1n C0G", C08, "PH", "PC", 25, 44, note="con VM-VB: -10 dB a 250 kHz, prima dei tagli che campionano")
d.Rf("CHASSIS", "AGND", "10", 17, 44); f("C", "Device:C", "100n 50V X7R", C08, "CHASSIS", "AGND", 17, 48)
R("QC", "DM", "10k"); R("DM", "VD", "10k"); R("QH", "DP", "10k"); R("DP", "AGND", "10k")
d.stab(("DM", "VD"), ("DP", "AGND"))
opa4(d, "U1", ("PH", "QH", "QH"), ("PC", "QC", "QC"), ("DP", "DM", "VD"), ("VW", "VX", "VX"), note="C differenziale, D cursore del volume")
d.block = "VOLUME e USCITA BILANCIATA"
R("VX", "VM", "5k1"); R("VM", "VB", "10.2k"); d.C("VM", "VB", "150p C0G"); d.R("VB", "SEND", "22"); d.R("VW", "VB", "1M", note="cursore staccato = muto")
R("RET", "CM", "20k"); R("CM", "OC", "10k"); R("OC", "HM", "10k"); R("HM", "OH", "10k"); d.R("RET", "AGND", "1M")
d.stab(("CM", "OC"), ("HM", "OH"))
d.Rf("OC", "ZC", "47 1%", 33, 66); d.Rf("OH", "ZH", "47 1%", 33, 70)
opa4(d, "U2", ("AGND", "VM", "VB"), ("AGND", "CM", "OC"), ("AGND", "HM", "OH"), ("AGND", "SPARE", "SPARE"))
d.part("K", "Relay:G6K-2", "G6K-2F DC12", "Relay_SMD:Relay_DPDT_Omron_G6K-2F", {1: "KP", 8: "KD", 3: "WH", 4: "ZH", 2: "AGND", 6: "WC", 5: "ZC", 7: "AGND"}, ref="K1", place=(24, 72, 0), note="a riposo l'uscita e' a massa; bobina da verificare sul datasheet: ~1,3 k")
for t, y in (("H", 54), ("C", 61)):
    f("FB", "Device:FerriteBead_Small", "600R 1206", "Inductor_SMD:L_1206_3216Metric", "W" + t, "Y" + t, 18, y); f("C", "Device:C", "100p C0G", C08, "Y" + t, "CHASSIS", 18, y + 3.3)
d.block = "PROTEZIONE USCITA: 48 V di un ingresso microfonico (THAT 1646, fig. 8)"
for k, (a, b) in enumerate((("WH", "+18V"), ("-18V", "WH"), ("WC", "+18V"), ("-18V", "WC"))):
    d.part("D", "Device:D", "S1M", "Diode_SMD:D_SMA", {1: b, 2: a}, ref="D%d" % (90 + k), place=(27, 50 + 3.8 * k, 0), note="uscita verso le alimentazioni")
d.block = "SILENZIO"
d.Rf("ACS", "ACI", "91k", 82, 88); d.Rf("ACI", "AGND", "100k", 76, 88); f("C", "Device:C", "470n 25V X7R", C12, "ACI", "AGND", 70, 88)
d.Rf("+18V", "V9", "20k 1%", 45, 88); d.Rf("V9", "V3", "13.3k 1%", 39, 88); d.Rf("V3", "AGND", "6.65k 1%", 33, 88)
d.R("+18V", "TI", "1M"); d.C("TI", "AGND", "2.2u 25V X7R", C12, note="~1,5 s"); d.R("TI", "TD", "100")
d.part("U", "Comparator:LM393", "LM393DR", SOIC8, {3: "ACI", 2: "V3", 1: "TD", 5: "TI", 6: "V9", 7: "G", 8: "+18V", 4: "AGND"}, ref="U3"); d.C("+18V", "AGND", "100n")
d.R("+18V", "G", "22k"); d.R("G", "AGND", "22k", note="gate a 9 V"); d.C("G", "AGND", "10n C0G")
d.part("Q", "Transistor_FET:2N7002", "2N7002", "Package_TO_SOT_SMD:SOT-23", {1: "G", 2: "AGND", 3: "KD"}, ref="Q1", place=(38, 78, 0))
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "KD", "K": "KP"}, place=(28, 81, 0)); d.Rf("+18V", "KP", "560", 20, 81)
d.block = "PUNTI DI MISURA"; d.misure(("VD", "SEND", "OH", "G", "AGND"))
d.audio_rules = {"sensibili": r"^(DM|DP|VM|CM|HM|VX)$", "cavo": r"^VW$", "rumorose": r"^(ACS|ACI|KD|G)$", "regolatori": []}
if __name__ == "__main__": d.build(route="--no-route" not in sys.argv)
