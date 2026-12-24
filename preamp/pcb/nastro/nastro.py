"""NASTRO del PREAMP (todo 641): NASTRO a bande B9, somma, +6 dB, servo della continua.

Circuito scelto da Filippo (dec. 166, 175), copiato da pcb/five-way/five-way.py, in mono. IN = uscita della GROWL (-6 dB, invertita); OUT di nuovo INVERTITA rispetto all'ingresso della GROWL (stadio da +6 dB): si raddrizza nella BASE.
Pot: un doppio lineare 10k+10k normale. Miscela con 1,5k fra capo e cursore; spinta reostato 10k // 4,32k = 0-3,0k.
Legge voluta u = 1 - (1 - t)^2,5. Valori [PROVVISORIO]. JFET: MMBFJ310, pinout onsemi come five-way.py.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from comune import *
CF = "Capacitor_SMD:C_1812_4532Metric"
d = Scheda("nastro", HERE, "PREAMP NASTRO: tape-style saturator, output make-up", board=(100, 100), rev="0.1-bozza")
d.posti = {"U4": (49, 23), "U5": (40, 47), "U6": (33, 76), "U7": (72, 76)}
def R(a, b, v, **k): d.R(a, b, v + (P01 if "%" not in v else ""), **k)
def film(a, b, v, **k): d.C(a, b, v + " film", CF, **k)
def c0g(a, b, v, **k): d.C(a, b, v + " 1% C0G", C12, **k)
def np(a, b, v, **k): d.C(a, b, v + " 25V bipolare", CP6, **k)

d.block = "CONNETTORI"
d.xh("J1", ["+18V", "AGND", "AGND", "AGND", "-18V"], "alimentazione +-18", (8, 26, 90))
d.xh("J2", ["DY1", "AGND", "AGND"], "dalla GROWL", (8, 45, 90)); d.xh("J6", ["OUT", "AGND", "MET", "AGND"], "uscita e meter", (8, 70, 90))
d.xh("J4", ["DTP", "DWT", "AGND", "LSP", "LSN", None], "NASTRO 10k+10k lin, 6 libero", (93, 45, 270))
d.fori()
d.block = "ALIMENTAZIONE"
d.fisso("C", "Device:C_Polarized", "47u 35V", CP6, "+18V", "AGND", 18, 6); d.fisso("C", "Device:C_Polarized", "47u 35V", CP6, "AGND", "-18V", 27, 6)

d.block = "NASTRO: enfasi"
prev = "DY1"
for k in (1, 2, 3): t = "NE%d" % k; R(prev, t, "36k5"); film(prev, t, "150n"); R(t, "AGND", "10k"); prev = "NU%d" % k
R("NU3", "NE4", "2k"); R("NE4", "NE4C", "10k"); c0g("NE4C", "AGND", "1.5n")
opa4(d, "U4", ("NE1", "NU1", "NU1"), ("NE2", "NU2", "NU2"), ("NE3", "NU3", "NU3"), ("NE4", "NU4", "NU4"))
d.block = "NASTRO: spinta, JFET, ritorno, differenza"
R("NU4", "NUS", "20k"); R("NUS", "NE5C", "10k"); c0g("NE5C", "AGND", "5.1n")
R("LSN", "AGND", "1k"); R("LSP", "LSN", "4.32k", note="reostato 10k in parallelo: 0-3,0k, fino a +12 dB")
d.R("LSP", "LGATE", "10k")
d.part("Q", "Transistor_FET:MMBFJ113", "MMBFJ310LT1G", "Package_TO_SOT_SMD:SOT-23", {"D": "LDRAIN", "G": "LGATE", "S": "LJS1"}, ref="Q1", place=(76, 43, 0), note="1 D, 2 S, 3 G")
d.part("D", "Device:D_Zener", "BZT52C5V1", "Diode_SMD:D_SOD-123", {1: "LGZ", 2: "LGATE"}, ref="D101", place=(83, 41, 0), note="gate mai sotto circa -5,7 V: MMBFJ310 regge 25 V fra gate e drain. Sotto -4 V il JFET e' gia' spento")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "AGND", "K": "LGZ"}, ref="D102", place=(83, 45, 0), note="blocca il verso positivo")
d.Rf("+18V", "LDRAIN", "1k5 1%", 76, 38); d.Rf("LJS1", "LJS2", "150 1%", 76, 48); d.Rf("LJS2", "AGND", "910 1%", 70, 49, 90)
d.fisso("C", "Device:C_Polarized", "2200u 10V", "Capacitor_THT:CP_Radial_D10.0mm_P5.00mm", "LJS2", "AGND", 75, 57)
d.fisso("C", "Device:C_Polarized", "1u 50V", "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", "LDRAIN", "LTAP", 69, 41, 90, note="1u, non 10u: a 10u l'uscita parte spostata di volt all'accensione e a ogni colpo; col ponte PT1 chiuso, taglio a 3 Hz")
HDR = "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"
# BASSI SOTTO I COLPI: ponti chiusi = NASTRO come approvato; aperti = C24 ferma il colpo sotto 32 Hz e R46-C25 rimettono gli stessi bassi, presi prima del JFET (colpo.py)
d.part("PT", "Connector_Generic:Conn_01x02", "PONTE COLPO A", HDR, {1: "LTAP", 2: "LTAC"}, ref="PT1", place=(76, 28, 90), note="chiuso con PT2 = come approvato; aperti tutti e due = bassi fermi")
d.part("PT", "Connector_Generic:Conn_01x02", "PONTE COLPO B", HDR, {1: "LTP", 2: "AGND"}, ref="PT2", place=(52, 60, 90), note="sempre nella stessa posizione di PT1")
d.part("C", "Device:C", "100n 1% C0G", C12, {1: "LDRAIN", 2: "LTAC"}, ref="C24", place=(75, 33, 0), note="incrocio a 32 Hz con R46-C25; 5% basta")
d.part("R", "Device:R", "62k 1%", R08, {1: "LSP", 2: "LTP"}, ref="R46", place=(38, 60, 0), note="incrocio dei bassi puliti")
d.part("C", "Device:C", "100n 1% C0G", C12, {1: "LTP", 2: "AGND"}, ref="C25", place=(45, 60, 180), note="incrocio dei bassi puliti; 5% basta")
d.part("RV", "Device:R_Potentiometer_Trim", "20k", TRIM, {1: "LTAC", 2: "LTR", 3: "LTR"}, ref="RV1", place=(66, 34, 0), note="LIVELLO DEL NASTRO: i JFET sono tutti diversi; parte da 12,2k")
R("LTR", "LTN", "36k5"); R("LTN", "NWN", "9k53")
R("NWN", "ND1", "4k87"); R("ND1", "ND1C", "10k"); c0g("ND1C", "AGND", "1.8n")
R("NW2", "ND2N", "20k"); R("ND2N", "ND2C", "10k"); c0g("ND2C", "AGND", "5.1n")
R("NW", "NXP", "10k"); R("NXP", "AGND", "4k99"); R("DY1", "NXN", "10k"); R("NXN", "DSEL", "10k")
d.stab(("LTN", "NWN"), ("ND2N", "NW2"), ("NXN", "DSEL"))
opa4(d, "U5", ("NUS", "LSN", "LSP"), ("LTP", "LTN", "NWN"), ("ND1", "ND2N", "NW2"), ("NXP", "NXN", "DSEL"))
d.block = "NASTRO: de-enfasi e miscela"
prev = "NW2"
for k in (3, 4, 5): t, o = "ND%dN" % k, "NW" if k == 5 else "NW%d" % k; R(t, "AGND", "10k"); R(o, t, "19k6"); film(o, t, "180n"); prev = o
R("DSEL", "DTP", "1k8"); R("DTP", "DWT", "1.5k", note="piega la corsa"); d.R("DWT", "AGND", "1M")
opa4(d, "U6", ("NW2", "ND3N", "NW3"), ("NW3", "ND4N", "NW4"), ("NW4", "ND5N", "NW"), ("DWT", "DBT", "DBT"))
d.block = "SOMMA, +6 dB, servo"
R("DY1", "DS2N", "2k2"); R("DBT", "DS2N", "2k2"); R("DS2N", "DY2", "2k2")
R("DY2", "NMU", "10k"); R("NMU", "VOUT", "20k"); d.R("DY2", "MET", "1k")
d.R("VOUT", "SVI", "1M"); film("SVI", "SVO", "100n"); d.R("SVO", "MUP", "100k"); d.R("MUP", "AGND", "1k"); d.R("VOUT", "OUT", "22")
d.stab(("DS2N", "DY2"), ("NMU", "VOUT"))
opa4(d, "U7", ("AGND", "DS2N", "DY2"), ("MUP", "NMU", "VOUT"), ("AGND", "SVI", "SVO"), ("AGND", "SPARE", "SPARE"))
d.block = "PUNTI DI MISURA"; d.misure(("LSP", "NWN", "NW", "VOUT", "AGND"))
d.audio_rules = {"sensibili": r"^(DS2N|LTN|NXN|NMU|SVI|LGATE)$", "cavo": r"^(DWT|LSN)$", "rumorose": r"^NESSUNA$", "regolatori": []}
if __name__ == "__main__": d.build(route="--no-route" not in sys.argv)
