"""MOLLY MILLIONS: sirena dub in rack, analogica (dec. 202, 204, 205). SOLO SCHEMA, bozza v0.1.

Catena (docs/fase4/molly.md):
 rampa TLC555 (VELOCITA) -> triangolo, sega, quadra, seno -> ONDA -> INVERTI -> PROFONDITA
   -> somma con PITCH -> esponenziale THAT 320 -> TLC555 al doppio della nota -> CD4013 (quadra)
   -> passa-alto 31 Hz -> TRIGGER -> VOLUME -> eco della FLETCHER (un V3205D) -> uscita 0 dBu.

La parte davanti viene da sim/molly/*.inc: stessi nodi, stessi valori. L'eco, il mix e l'uscita sono
quelli di pcb/lickshot/lickshot.py, simulati in sim/lickshot/scheda.inc; simboli e pinout arrivano
da li'. Niente PCB: il pannello non e' disegnato (lo decide Filippo). Valori [PROVVISORIO].
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "lickshot"), os.path.join(HERE, "..", "tools")]
import pcbgen
from pcbgen import boxsym
from lickshot import (TLC2272, V3205, V3102, V3205_PAD, POT, POT_FP, SOIC8, SOIC14, DIP14, DIP8, C12, TRIM, xh)

FILM = "Capacitor_THT:C_Rect_L7.2mm_W3.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2"
TLC555 = boxsym("TLC555", [
    ("6", "THRES", "input"), ("2", "TRIG", "input"), ("5", "CONT", "passive"), ("4", "~{RESET}", "input"),
    ("1", "GND", "power_in")], [
    ("3", "OUT", "output"), ("7", "DISCH", "passive"), ("8", "VDD", "power_in")], fp=SOIC8,
    desc="Timer CMOS. Pinout TI SLFS043K (rev. gennaio 2026), Table 4-1, colonna D")
CD4013 = boxsym("CD4013B", [
    ("5", "D1", "input"), ("3", "CLK1", "input"), ("6", "SET1", "input"), ("4", "RST1", "input"),
    ("9", "D2", "input"), ("11", "CLK2", "input"), ("8", "SET2", "input"), ("10", "RST2", "input"),
    ("7", "VSS", "power_in")], [
    ("1", "Q1", "output"), ("2", "~{Q1}", "output"), ("13", "Q2", "output"), ("12", "~{Q2}", "output"),
    ("14", "VDD", "power_in")], fp=SOIC14,
    desc="Doppio flip-flop D. Pinout TI SCHS023E (rev. settembre 2016), Pin Functions")
THAT320 = boxsym("THAT320", [
    ("1", "C1", "passive"), ("2", "B1", "passive"), ("3", "E1", "passive"),
    ("5", "E3", "passive"), ("6", "B3", "passive"), ("7", "C3", "passive"), ("4", "SUB", "passive")], [
    ("14", "C2", "passive"), ("13", "B2", "passive"), ("12", "E2", "passive"),
    ("10", "E4", "passive"), ("9", "B4", "passive"), ("8", "C4", "passive"), ("11", "SUB2", "passive")],
    ref="Q", fp=SOIC14, desc="4 PNP appaiati THAT 320S14-U. Pinout THAT Doc 600041 Rev 04, Figure 2")

d = pcbgen.Design("molly", HERE, "MOLLY MILLIONS - sirena dub rack (dec. 202-205) - bozza v0.1", board=(280, 95),
                  rev="0.1-bozza")
d.gnd = "AGND"
d.power_nets("+9V", "+5V", "VIN", "VIN5", "RAW12", "AGND")


def pot(nome, reti, val, nota):
    return d.part("RV", POT, val, POT_FP, {"1": reti[0], "2": reti[1], "3": reti[2]},
                  note="manopola %s; %s" % (nome, nota))


def opa(ref, a, b, note=""):
    """TLC2272: a, b = (ingresso +, ingresso -, uscita)."""
    d.part("U", TLC2272, "TLC2272CD", SOIC8, {3: a[0], 2: a[1], 1: a[2], 5: b[0], 6: b[1], 7: b[2],
                                             8: "+9V", 4: "AGND"}, ref=ref, note=note)
    d.C("+9V", "AGND", "100n")


def trim(a, w, b, val, note):
    return d.part("RV", "Device:R_Potentiometer_Trim", val, TRIM, {1: a, 2: w, 3: b}, note=note)


d.block = "ALIMENTAZIONE 12 V -> +9 V e +5 V"
d.part("J", "Connector_Generic:Conn_01x04", "ingresso DC (cavo)", xh(4), {1: "RAW12", 4: "AGND"}, ref="J1",
       note="NOTA: filo verso la presa DC con blocco sul pannello dietro (dec. 189); "
                                "negativo flottante, la massa arriva dal MONO (RISULTATI §6)")
d.part("J", "Connector_Generic:Conn_01x02", "accensione (cavo)", xh(2), {1: "RAW12", 2: "SW12"}, ref="J4",
       note="levetta ON/OFF sul pannello (dec. 207)")
d.part("D", "Diode:1N5819", "1N5819", "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal", {"A": "SW12", "K": "VIN"},
       note="protezione contro l'inversione (~0,35 V)")
d.CP("VIN", "AGND", "100u 25V")
d.part("U", "Regulator_Linear:L78L09_TO92", "78L09", "Package_TO_SOT_THT:TO-92_Inline_Wide",
       {"VI": "VIN", "VO": "+9V", "GND": "AGND"}, ref="U10", note="9 V per CMOS e op-amp (61 mW)")
d.C("VIN", "AGND", "330n", note="ingresso del 78L09")
d.C("+9V", "AGND", "100n")
d.CP("+9V", "AGND", "10u 25V", fp="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm")
d.R("VIN", "VIN5", "47", fp="Resistor_SMD:R_1206_3216Metric", note="47 ohm + 100 uF: picchi del clock fuori dal ramo dei 9 V")
d.CP("VIN5", "AGND", "100u 25V")
d.part("U", "Regulator_Linear:L78L05_TO92", "78L05", "Package_TO_SOT_THT:TO-92_Inline_Wide",
       {"VI": "VIN5", "VO": "+5V", "GND": "AGND"}, ref="U11", note="5 V per BBD e clock (0,15 W)")
d.C("+5V", "AGND", "100n")
d.CP("+5V", "AGND", "47u 16V", fp="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",
     note="NOTA: serbatoio per le correnti del clock (2800 pF fino a 50 kHz, un BBD: dec. 198)")

d.block = "VDD/2: partitore e buffer"
d.R("+9V", "VMIDR", "10k")
d.R("VMIDR", "AGND", "10k")
d.C("VMIDR", "AGND", "10u", C12, note="NOTA: filtra il rumore del partitore (1,6 Hz)")

opa("U3", ("VMIDR", "VMID", "VMID"), ("VMIDR", "VMIDA", "VMIDA"),
    note="A: VDD/2 di LFO e voce; B: VDD/2 dell'audio, separato dai fronti dell'LFO")

# ---------------------------------------------------------------- LFO (sim/molly/lfo.inc)
d.block = "VELOCITA: corrente esponenziale (THAT 320, Q3 e Q4)"
d.R("VELW", "VELB", "59k", note="con 1k: +-74 mV sulla base di Q4, 0,1-30 Hz (300 volte)")
d.R("VELB", "VMID", "1k")
d.R("+9V", "VELB", "105k", note="centra la gamma: a meta corsa ~1,8 Hz")
d.C("VELB", "VMID", "10n")
d.R("LREF", "AGND", "1M", note="riferimento 4,5 uA")
d.C("LREF", "LDRV", "1n C0G", note="compensazione dell'anello")
opa("U4", ("VMID", "LREF", "LDRV"), ("RAMP", "SAWN", "SAW"),
    note="A: anello del riferimento; B: rampa x1,33 = VMID +-1,5 V (dente di sega)")
d.R("LDRV", "LEM", "2k2")
d.part("Q", THAT320, "THAT320S14-U", SOIC14,
       {"C1": "VREF1", "B1": "VMID", "E1": "VEM", "C2": "VCAP", "B2": "PITB", "E2": "VEM",
        "C3": "LREF", "B3": "VMID", "E3": "LEM", "C4": "RAMP", "B4": "VELB", "E4": "LEM",
        "SUB": "AGND", "SUB2": "AGND"}, ref="Q1", note="Q1-Q2 voce, Q3-Q4 LFO; stesso chip, stessa temperatura")

d.block = "RAMPA DELL'LFO (TLC555) e RIPARTI"
d.C("RAMP", "AGND", "220n film", FILM, note="rampa 2,25-4,5 V")
d.part("U", TLC555, "TLC555CD", SOIC8, {1: "AGND", 2: "RAMP", 6: "LTHR", 7: "LDIS", 5: "LCONT", 4: "+9V", 8: "+9V"},
       ref="U1", note="scarica la rampa; TRIG vince su THRES: durante RIPARTI resta al punto piu basso")
d.C("+9V", "AGND", "100n")
d.R("LDIS", "RAMP", "47", note="limita la corrente di scarica")
d.R("RAMP", "LTHR", "100k")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "LTHR", "K": "+9V"}, note="ferma l'impulso di RIPARTI")
d.R("VMID", "LCONT", "1k")
d.C("LCONT", "AGND", "100n")
d.part("J", "Connector_Generic:Conn_01x02", "RIPARTI (cavo)", xh(2), {1: "+9V", 2: "RPB"}, ref="J7",
       note="pulsante normalmente aperto")
d.R("RPB", "RPA", "1k")
d.R("RPA", "AGND", "1M")
d.C("RPA", "LTHR", "1n C0G", note="impulso di 0,1 ms: riparte quando premi, non quando lasci")

d.block = "ONDE: dente di sega, triangolo, quadra, seno"
d.R("SAWN", "AGND", "30k1")
d.R("SAW", "SAWN", "10k")
d.R("SAW", "RECN", "20k")
d.R("HALF", "RECN", "20k")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "RECO", "K": "HALF"}, note="raddrizzatore")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "RECN", "K": "RECO"}, note="raddrizzatore")
opa("U5", ("VMID", "RECN", "RECO"), ("VMID", "TRN", "TRI"), note="A: mezza onda; B: triangolo = 1,5 - 2|rampa|")
d.R("SAW", "TRN", "20k")
d.R("HALF", "TRN", "10k")
d.R("TRN", "AGND", "121k", note="alza il triangolo di 1,5 V")
d.R("TRN", "TRI", "40k2")
d.R("SAW", "SQP", "10k")
d.R("SQP", "SQO", "1M", note="isteresi")
opa("U6", ("SQP", "VMID", "SQO"), ("SND", "SNN", "SINE"), note="A: comparatore della quadra; B: guadagno del seno")
d.R("SQO", "SQR", "6k8")
d.R("SQR", "VMID", "3k57", note="quadra a +-1,5 V")
d.R("TRI", "SND", "10k")
d.R("SND", "SNX", "5k1", note="coi diodi arrotonda il triangolo: errore massimo 0,26 ottave a PROFONDITA tutta")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "SNX", "K": "VMID"}, note="seno")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "VMID", "K": "SNX"}, note="seno")
d.R("SNN", "VMID", "10k")
d.R("SINE", "SNN", "8k45")

d.block = "ONDA, INVERTI, somma con PITCH"
d.part("J", "Connector_Generic:Conn_01x05", "ONDA (cavo)", xh(5), {1: "TRI", 2: "SAW", 3: "SQR", 4: "SINE", 5: "WSEL"},
       ref="J5", note="commutatore 1 via 4 posizioni; 5 = comune")
d.R("WSEL", "VMID", "1M", note="tiene fermo il nodo fra una posizione e l'altra")
d.R("WSEL", "INVN", "100k")
d.R("INVN", "LFO", "100k")
d.R("WSEL", "INVP", "100k")
d.part("J", "Connector_Generic:Conn_01x02", "INVERTI (cavo)", xh(2), {1: "INVP", 2: "VMID"}, ref="J6",
       note="chiuso = onda rovesciata. Pulsante che resta o a molla: stesso circuito, cambia il pezzo")
opa("U7", ("INVP", "INVN", "LFO"), ("VMID", "SUMC", "CV"), note="A: +1 o -1; B: somma, 0,65 V per ottava, verso opposto")
d.R("DEPW", "SUMC", "47k", note="PROFONDITA tutta = +-2 ottave")
d.R("PITW", "SUMC", "100k", note="PITCH: 5,6 ottave")
d.R("SUMC", "CV", "40k2")
d.C("SUMC", "CV", "6n8 C0G", note="0,27 ms: toglie lo scatto delle onde a gradino, come nella pagina")

d.part("Q", "Transistor_BJT:2N3904", "2N3904", "Package_TO_SOT_THT:TO-92_Inline_Wide",
       {"B": "LFO", "C": "+9V", "E": "LEDE"}, ref="Q2", note="LED dell'LFO (dec. 207): segue l'onda scelta solo a trigger acceso (dec. 208)")
d.R("LEDE", "LEDA", "1k", note="LED da ~0,5 a ~3,5 mA")
d.part("D", "Device:LED", "LED 3 mm rosso alta efficienza", "LED_THT:LED_D3.0mm_Horizontal_O3.81mm_Z6.0mm", {1: "LEDK", 2: "LEDA"},
       note="sul pannello fra VELOCITA e PROFONDITA")

# ---------------------------------------------------------------- voce (sim/molly/voce.inc)
d.block = "VOCE: corrente esponenziale, TLC555 al doppio della nota, CD4013"
d.R("CV", "PITB", "35k7")
d.R("PITB", "VMID", "1k")
trim("VREF1", "TUNE", "TUNE", "500k", "intonazione: a meta PITCH e PROFONDITA zero, 424 Hz (~322k)")
d.R("TUNE", "AGND", "698k")
d.C("VREF1", "VDRV", "1n C0G", note="compensazione dell'anello")
opa("U8", ("VMID", "VREF1", "VDRV"), ("VMIDA", "GN", "COLPO"), note="A: anello del riferimento; B: voce a 0 dBu")
d.R("VDRV", "VEM", "2k2")
d.C("VCAP", "AGND", "2n2 C0G")
d.part("U", TLC555, "TLC555CD", SOIC8, {1: "AGND", 2: "VCAP", 6: "VCAP", 7: "VDIS", 5: "VCONT", 3: "CLK2F", 4: "+9V", 8: "+9V"},
       ref="U2", note="gira al doppio della nota")
d.C("+9V", "AGND", "100n")
d.R("VDIS", "VCAP", "1k")
d.R("VMID", "VCONT", "1k")
d.C("VCONT", "AGND", "100n")
d.part("U", CD4013, "CD4013BM", SOIC14, {5: "VOCEN", 3: "CLK2F", 6: "AGND", 4: "AGND", 9: "AGND", 11: "AGND", 8: "AGND",
                                         10: "AGND", 7: "AGND", 1: "VOCE", 2: "VOCEN", 14: "+9V"}, ref="U14",
       note="divide per due: quadra esatta al 50 %")
d.C("+9V", "AGND", "100n")

d.block = "TRIGGER: passa-alto 31 Hz e livello"
d.C("VOCE", "HPA", "47n film", FILM, note="31 Hz con 110k, come nella pagina")
d.R("HPA", "GN", "110k")
d.R("GN", "COLPO", "19k1", note="0,78 V di plateau = 0 dBu")
d.part("J", "Connector_Generic:Conn_01x06", "TRIGGER (cavo)", xh(6), {1: "COLPO", 2: "FIREOUT", 5: "LEDK", 6: "AGND"}, ref="J2",
       note="levetta ON-OFF-(ON) a due vie, i due lati in parallelo: suono (1-2) e LED (5-6), dec. 202 e 208. 6 posti: non si scambia con J1")
d.R("FIREOUT", "VMIDA", "100k")

# ---------------------------------------------------------------- dalla FLETCHER (pcb/lickshot/lickshot.py)
d.block = "VOLUME, SOMMA DEL GIRO, ATTENUATORE -14 dB (TLC2272)"
opa("U9", ("VOLW", "DRY", "DRY"), ("VMIDA", "SUMN", "SUM"),
    note="A: buffer dopo VOLUME; B: somma invertente DRY + FB")
d.R("DRY", "SUMN", "10k")
d.R("FB", "SUMN", "10k")
d.R("SUMN", "SUM", "10k")
d.R("SUM", "ATT", "40k2", note="attenuatore -14 dB (0,2) prima dei BBD")
d.R("ATT", "VMIDA", "10k")

d.block = "ECO: un V3205D, un V3102 (TEMPO), dec. 198"
d.C("ATT", "BBD1IN", "1u", C12, note="dal dominio 9 V al BBD a 5 V")
trim("+5V", "BIAS1", "AGND", "10k", "NOTA: polarizzazione dell'ingresso del BBD 1, da tarare sul pezzo")
d.R("BIAS1", "BBD1IN", "100k")
d.C("BIAS1", "AGND", "1u", C12, note="NOTA: tiene pulita la polarizzazione")
d.part("U", V3205, "V3205D", DIP14, {int(V3205_PAD[str(k)]): v for k, v in {
    7: "BBD1IN", 6: "CP1A", 2: "CP2A", 8: "VGGA", 1: "AGND", 3: "B1O1", 4: "B1O2", 5: "+5V"}.items()},
    ref="U20", note="BBD 1; contenitore speciale lungo 19,2 mm sui fori 1-2, 6-9, 13-14 della DIP-14")
d.C("+5V", "AGND", "100n")
d.C("VGGA", "AGND", "3u3", C12, note="VGG del BBD: 3,3 uF verso massa, vicino a U20.14 (datasheet V3205D p. 4, schema d'applicazione)")
d.R("B1O1", "AGND", "100k", note="carico delle uscite a source follower: RL 100k del datasheet V3205D")
d.R("B1O2", "AGND", "100k")
trim("B1O1", "BBD1OUT", "B1O2", "10k", "cancellazione del clock, BBD 1 (schema d'applicazione BL3102)")
d.part("U", V3102, "V3102", DIP8, {1: "+5V", 2: "CP1A", 3: "AGND", 4: "CP2A", 5: "OSC3", 6: "OSC2",
                                   7: "OSC1", 8: "VGGA"}, ref="U22",
       note="clock, oscilla da solo: R fra OX2 e OX1, C fra OX3 e OX1 (MN3102 p. 107)")
d.C("+5V", "AGND", "100n")
d.C("OSC3", "OSC1", "220p C0G", note="C del clock: 50-5 kHz con 22k...282k, cioe 41-405 ms con un BBD (dec. 198; fit MN3102 Fig. 1 scalato con C, RISULTATI-lickshot-v02 §4)")
d.R("OSC2", "TMPA", "22k", note="fisso: 50 kHz a TEMPO zero (41 ms)")
trim("TMPA", "TMPB", "TMPB", "10k", "fondo scala di TEMPO (reostato)")

# ---------------------------------------------------------------- make-up, mix e uscita (giro-att14.cir, mix-uscita.cir)
d.block = "MAKE-UP x5, MIX E USCITA 0 dBu (TLC2272)"
d.C("BBD1OUT", "MKC", "1u", C12, note="accoppiamento dal BBD (3,4 Hz con 47k)")
d.R("MKC", "MKN", "47k", note="47k: il cursore del trimmer di cancellazione (~3k) sposta il guadagno di 0,4 dB, non di 1,4")
d.R("MKN", "MKT", "100k")
d.part("RV", "Device:R_Potentiometer_Trim", "500k", "Potentiometer_SMD:Potentiometer_Bourns_3224W_Vertical",
       {1: "MKT", 2: "POST", 3: "POST"}, note="SMD 4 mm (3224W, 11 giri): col 3266 il blocco cresceva e l'eco perdeva il posto. Taratura del giro: SUM -> POST = 0 dB (~280k in tutto); 100k-600k copre "
     "da -6,6 a +9 dB di guadagno d'inserzione del V3205D (datasheet: +-4 dB; RISULTATI-scheda §2)")
opa("U12", ("VMIDA", "MKN", "POST"), ("VMIDA", "MXN", "MIX"),
    note="A: make-up; B: mix invertente")
d.R("DRY", "MXN", "10k")
d.R("ECOW", "MXN", "10k")
d.R("MXN", "MIX", "10k")
d.R("MIX", "OUTR", "100")
d.CP("OUTR", "JOUT", "10u 25V", fp="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",
     note="NOTA: elettrolitico col + verso il mix (VDD/2), il jack sta a 0 V")
d.R("JOUT", "AGND", "100k", note="scarica: passa-alto 0,17 Hz sul MONO da 1 MOhm")
d.part("J", "Connector_Generic:Conn_01x03", "uscita (cavo)", xh(3), {1: "JOUT", 3: "AGND"}, ref="J3",
       note="NOTA: filo verso il jack mono sul pannello dietro (dec. 187)")

# ---------------------------------------------------------------- giro (giro-att14.cir)
# un chip per circuito (2026-12-18): col buffer in U6 e la saturazione in U7 insieme al mix i passivi
# dei diodi finivano a 62 mm dal loro op-amp (controllo audio A3)
d.block = "GIRO: PASSA-ALTO 150 Hz E SATURAZIONE (TLC2272)"
d.C("POST", "HPN", "100n film", "Capacitor_THT:C_Rect_L7.2mm_W3.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
    note="passa-alto del giro, 150 Hz")
d.R("HPN", "VMIDA", "10k7")
opa("U13", ("HPN", "GY", "GY"), ("SATD", "SATN", "FB"),
    note="A: buffer dopo il passa-alto; B: guadagno dopo la saturazione")
d.R("RIPW", "SATD", "12k7", note="NOTA: 12,7k/10k = 0,44 (1,1 x 0,4 del netlist) prima dei diodi")
d.R("SATD", "VMIDA", "10k")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "SATD", "K": "VMIDA"}, note="saturazione")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "VMIDA", "K": "SATD"}, note="saturazione")
d.R("SATN", "VMIDA", "10k")
d.R("SATN", "FB", "15k", note="x2,5 dopo i diodi")

# ---------------------------------------------------------------- comandi (dec. 202)
d.block = "MANOPOLE"
pot("PITCH", ("AGND", "PITW", "+9V"), "10k B", "60-3000 Hz")
pot("VELOCITA", ("+9V", "VELW", "AGND"), "10k B", "0,1-30 Hz")
pot("PROFONDITA", ("VMID", "DEPW", "LFO"), "10k B", "0-2 ottave sopra e sotto")
pot("VOLUME", ("VMIDA", "VOLW", "FIREOUT"), "10k A", "volume della sirena")
pot("VOLUME ECO", ("VMIDA", "ECOW", "POST"), "10k A", "volume dell'eco")
pot("FEEDBACK", ("VMIDA", "RIPW", "GY"), "10k B", "giro fino a 1,1")
pot("RIPETIZIONI", ("TMPB", "OSC1", "OSC1"), "250k B", "41-410 ms, ritardo che cresce in senso orario")

if __name__ == "__main__":
    d.build(pcb=False)      # solo schema: la scheda aspetta il pannello di Filippo
