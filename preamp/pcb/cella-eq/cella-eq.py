"""CELLA EQ del PREAMP (todo 641): una banda con GAIN, POSITION e WIDTH. Si monta cinque volte, cambiano solo i valori.

Filtro a variabili di stato del 5-way (five-way §4.2-4.3) con le resistenze commutate al posto dei JFET:
 IN (40,2k) -> somma -> integratore 1 (BP) -> integratore 2 (LP); WIDTH preleva da BP, x10 = DQ, invertitore = NDQ.
 GAIN fra massa e DQ: sinistra buco, centro piatto, destra massimo (valori.py). Uscita invertita rispetto a IN.
Fonti: pcb/five-way/five-way.py (cella), preamp/sim/RISULTATI-eq-kill.md. Valori [PROVVISORIO].
Pinout: CD74HC4053 TI SCHS122O tab. 4-3; MCP6562 Microchip DS20002139E p. 1. Montata come banda 3 (MID); varianti in NOTE.md.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from comune import *
import valori
V = valori.righe()[3]
d = Scheda("cella-eq", HERE, "PREAMP EQ CELL: one band, GAIN POSITION WIDTH", board=(100, 80), rev="0.1-bozza")
d.posti = {"U1": (35, 32), "U2": (35, 58), "U3": (61, 30), "U4": (70, 56)}

d.block = "CONNETTORI"
d.xh("J1", ["+18V", "AGND", "AGND", "AGND", "-18V"], "alimentazione +-18", (8, 26, 90))
d.xh("J2", ["IN", "AGND", "OUT", "AGND"], "audio", (8, 62, 90))
d.xh("J3", ["AGND", "GW", "DQ", "AGND"], "GAIN 10k lin scatto", (93, 18, 270))
d.xh("J4", ["WB", "WW", "BP"], "WIDTH 1k log", (93, 35, 270))
d.xh("J5", ["POT_B", "POT_W", "POT_A"], "POSITION 10k lin", (93, 50, 270))
d.xh("J6", ["TRI", "AGND"], "triangolo 250 kHz", (93, 64, 270))
d.fori()
d.block = "ALIMENTAZIONE +-18 e +-4,5"; d.alimentazione()

d.block = "FILTRO: somma, due integratori commutati, uscita"
d.R("IN", "NS", "40.2k" + P01); d.R("LP", "NS", "10k" + P01); d.R("NDQ", "NS", "30.1k" + P01, note="larghezza: Q = 0,3 / alpha"); d.R("NS", "HP", "10k" + P01)
d.R("HP", "X1", val(V["R"]) + P01); d.C("M1", "BP", cap(V["C"]), C12)
d.R("BP", "X2", val(V["R"]) + P01); d.C("M2", "LP", cap(V["C"]), C12)
d.R("IN", "NO", "10k" + P01); d.R("NO", "OUTA", "10k" + P01); d.R("GW", "NO", val(V["RG"]) + P01, note="fissa il massimo del GAIN")
d.R("NDQ", "NO", val(valori.RN) + P01, note="buco con GAIN tutto a sinistra"); d.R("OUTA", "OUT", "22")
d.R("IN", "AGND", "1M")
d.stab(("NS", "HP"), ("NO", "OUTA"))
opa4(d, "U1", ("AGND", "NS", "HP"), ("AGND", "M1", "BP"), ("AGND", "M2", "LP"), ("AGND", "NO", "OUTA"))

d.block = "WIDTH e GAIN"
d.Rf("WB", "AGND", "110" + P01, 85.5, 33, note="larghezza minima: Q 3"); d.R("DQ", "NW", "1.8k" + P01); d.R("NW", "AGND", "200" + P01)
d.R("DQ", "NI", "2k" + P01); d.R("NI", "NDQ", "2k" + P01)
d.R("WW", "AGND", "100k", note="cursore staccato: niente effetto")
d.stab(("NI", "NDQ"))
opa2(d, "U2", ("WW", "NW", "DQ"), ("AGND", "NI", "NDQ"))
d.Rf("CT", "GW", "4.7k 1%", 58.5, 69); d.part("RV", "Device:R_Potentiometer_Trim", "10k", TRIM, {1: "AGND", 2: "CT", 3: "DQ"}, ref="RV1", place=(50, 68, 0), note="CENTRO: 0 dB con la manopola GAIN sullo scatto")

d.block = "INTERRUTTORI"
d.hc("U3", ("X1", "M1", "AGND"), ("X2", "M2", "AGND"), ("AGND",) * 3, ("GATES", "GATES", "AGND"), note="una sezione libera a massa")

d.block = "COMPARATORE e POSITION"
d.part("U", "Comparator:MCP6562", "MCP6562-E/SN", SOIC8, {3: "CTL", 2: "TRIC", 1: "GATE", 5: "AGND", 6: "+4V5", 7: None, 8: "+4V5", 4: "AGND"}, ref="U4", note="B ferma a zero")
d.C("+4V5", "AGND", "100n")
d.R("TRI", "TRIC", "10k", note="limita la corrente se il triangolo esce da 0-4,5 V")
d.Rf("+4V5", "POT_A", val(V["RT"]) + " 1%", 85.5, 49); d.Rf("AGND", "POT_B", val(V["RB"]) + " 1%", 85.5, 42)
d.R("POT_W", "POT_B", val(V["RL"]) + " 1%", note="piega la corsa: meta' manopola vicino alla media geometrica")
d.R("POT_W", "CTL", "1k"); d.C("CTL", "AGND", "100n X7R", C12); d.R("GATE", "GATES", "47")
d.block = "PUNTI DI MISURA"; d.misure(("GATES", "BP", "DQ", "OUTA", "AGND"))

d.audio_rules = {"sensibili": r"^(NS|NO|NW|NI|M\d)$", "cavo": r"^(POT_[ABW]|GW|WW|WB)$", "rumorose": r"^(GATES?|TRI|TRIC|[+-]4V5)$", "regolatori": ["U8", "U9"]}
if __name__ == "__main__": d.build(route="--no-route" not in sys.argv)
