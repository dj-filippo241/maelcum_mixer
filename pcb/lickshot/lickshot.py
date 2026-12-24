"""LICKSHOT: rack 1U fuori dal mixer (dec. 179-198), nome FLETCHER (dec. 197), scheda unica dietro il pannello. Bozza v0.1.

Catena (docs/fase4/lickshot.md v0.3 §2-§3):
 LFO CD4069 (VELOCITA) -> buffer -> PROFONDITA -> VCO CD4046 (ALTEZZA) -> passa-alto 14,5 Hz
   -> guadagno a 0 dBu -> FIRE -> VOLUME -> buffer = DRY
 DRY + FB -> somma invertente -> attenuatore -14 dB -> BBD (uno, dec. 198) -> make-up tarata (~x5,6) = POST
 POST -> passa-alto 150 Hz -> buffer -> RIPETIZIONI -> diodi -> x2,5 = FB
 DRY + LIVELLO ECO x POST -> mix invertente -> 100 ohm + 10 uF -> jack (sul pannello dietro).

Scheda orizzontale nel rack, lato componenti in alto, bordo davanti (y = 95, in basso nel disegno)
contro il pannello: pot Alpha RD901F-20 e LED a 90 gradi alle x di docs/pannelli/lickshot-1u.json
(dec. 196 e 201). Fino al 2026-12-18 il bordo davanti era y = 0: coi componenti in alto le manopole
uscivano specchiate. FIRE (levetta, nell'incavo del bordo davanti), jack d'uscita e ingresso DC stanno sui pannelli e arrivano coi fili (J1-J3).
Valori dai netlist di sim/lickshot/ (profondita.cir, giro-att14.cir, mix-uscita.cir) e dal
RISULTATI-lickshot-v02.md. Valori [PROVVISORIO]. Le scelte non scritte nei documenti sono
segnate NOTA (pcb/lickshot/NOTE.md).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import pcbgen
from pcbgen import boxsym

SOIC8 = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
SOIC14 = "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm"
SOIC16 = "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"
DIP8 = "Package_DIP:DIP-8_W7.62mm"
# V3205D/SD: contenitore speciale a 8 piedini (datasheet p. 4, Mechanical Specification): corpo 19,2 mm,
# piedini 1-2 e 8-7 da un capo, 3-4 e 6-5 dall'altro, 15,24 mm fra il piedino 1 e il 4. Non entra in un
# DIP-8: impronta DIP-14 coi soli fori 1, 2, 6, 7, 8, 9, 13, 14 (todo 384, 2026-11-20).
DIP14 = "Package_DIP:DIP-14_W7.62mm"
V3205_PAD = {"1": "1", "2": "2", "3": "6", "4": "7", "5": "8", "6": "9", "7": "13", "8": "14"}
C12 = "Capacitor_SMD:C_1206_3216Metric"
TRIM = "Potentiometer_THT:Potentiometer_Bourns_3266W_Vertical"
POT_FP = "maelcum_fp:Potentiometer_Alpha_RD901F-20_Single_Horizontal"
POT_ANCORA = (0.0, 5.0)        # asse dell'albero sul bordo della scheda (disegno Alpha: 5 mm dai fori)
LED_FP = "LED_THT:LED_D3.0mm_Horizontal_O3.81mm_Z6.0mm"
LED_ANCORA = (1.27, 8.04)      # punta del LED (corpo da y 3,81 a 7,61 + cupola)
# Connettori coi fili (2026-12-23): JST XH, col verso obbligato e misure diverse dove uno scambio fa danni.
# J1 (12 V) a 4 vie, J3 (uscita) a 3: la spina dei 12 V non entra altrove, quella d'uscita non entra in J4.
# In J1 i 12 V e la massa stanno ai due capi: una spina a 2 vie infilata li' non li mette in corto.
# J2 e J4 restano a 2 vie: vanno a due contatti semplici, scambiarli non rompe niente.
def xh(n):
    return "Connector_JST:JST_XH_B%dB-XH-A_1x%02d_P2.50mm_Vertical" % (n, n)



# ---------------------------------------------------------------- simboli (pinout: lickshot.md §4)
TLC2272 = boxsym("TLC2272", [
    ("3", "1IN+", "input"), ("2", "1IN-", "input"), ("5", "2IN+", "input"), ("6", "2IN-", "input"),
    ("4", "VDD-/GND", "power_in")], [
    ("1", "1OUT", "output"), ("7", "2OUT", "output"), ("8", "VDD+", "power_in")], fp=SOIC8,
    desc="Op-amp doppio rail-to-rail. Pinout TI SLOS190H (rev. marzo 2016), Pin Configuration and Functions")
CD4069 = boxsym("CD4069UB", [
    ("1", "1A", "input"), ("3", "2A", "input"), ("5", "3A", "input"), ("9", "4A", "input"),
    ("11", "5A", "input"), ("13", "6A", "input"), ("7", "VSS", "power_in")], [
    ("2", "1Y", "output"), ("4", "2Y", "output"), ("6", "3Y", "output"), ("8", "4Y", "output"),
    ("10", "5Y", "output"), ("12", "6Y", "output"), ("14", "VDD", "power_in")], fp=SOIC14,
    desc="Sei invertitori senza buffer. Pinout TI CD4069UB, Pin Configuration and Functions")
CD4046 = boxsym("CD4046B", [
    ("3", "COMP_IN", "input"), ("14", "SIG_IN", "input"), ("9", "VCO_IN", "input"), ("5", "INH", "input"),
    ("6", "C1A", "passive"), ("7", "C1B", "passive"), ("11", "R1", "passive"), ("12", "R2", "passive"),
    ("8", "VSS", "power_in")], [
    ("4", "VCO_OUT", "output"), ("1", "PH_PULSES", "output"), ("2", "PC1_OUT", "output"),
    ("13", "PC2_OUT", "output"), ("10", "DEMOD_OUT", "output"), ("15", "ZENER", "passive"),
    ("16", "VDD", "power_in")], fp=SOIC16,
    desc="PLL usato solo come VCO. Pinout TI SCHS043B (rev. luglio 2003) p. 1, Terminal assignment")
V3205 = boxsym("V3205D", [
    (V3205_PAD["7"], "IN", "input"), (V3205_PAD["6"], "CP1", "input"), (V3205_PAD["2"], "CP2", "input"),
    (V3205_PAD["8"], "VGG", "input"), (V3205_PAD["1"], "GND", "power_in")], [
    (V3205_PAD["3"], "OUT1", "output"), (V3205_PAD["4"], "OUT2", "output"), (V3205_PAD["5"], "VDD", "power_in")],
    fp=DIP14,
    desc="BBD 4096 stadi. Pinout CoolAudio V3205D/SD datasheet, Pin Configuration (copia cricklewoodelectronics.com). "
         "Numeri = fori della DIP-14 (contenitore speciale, p. 4): piedino 1->1, 2->2, 3->6, 4->7, 5->8, 6->9, 7->13, 8->14")
V3102 = boxsym("V3102", [
    ("7", "OX1", "input"), ("6", "OX2", "output"), ("5", "OX3", "output"), ("3", "GND", "power_in")], [
    ("2", "CP1", "output"), ("4", "CP2", "output"), ("8", "VGG_OUT", "output"), ("1", "VDD", "power_in")],
    fp=DIP8, desc="Clock dei BBD. Pinout dal gemello Panasonic MN3102 p. 107, Terminal Assignments "
                  "(scansione 1998, experimentalistsanonymous.com); da confermare sul foglio CoolAudio (lickshot.md §4)")
POT = boxsym("POT_RD901F_20", [("1", "CCW", "passive"), ("2", "W", "passive")],
             [("3", "CW", "passive")], ref="RV", fp=POT_FP,
             desc="Pot singolo Alpha RD901F-20-15R1, albero parallelo alla scheda. Disegno Alpha TW-700147 (07/10/07); "
                  "1 = capo a sinistra visto dall'albero coi piedini in basso (antiorario): deduzione dalla convenzione, "
                  "da provare col tester sul primo pezzo")


class LickDesign(pcbgen.DesignRiprova):
    """Design del generatore con Freerouting ripetuto (DesignRiprova) e una regola locale: sui
    chip col pin di alimentazione all'angolo (SOIC-14, SOIC-16, DIP-8) il 100n esce in
    verticale dal pin e tocca il courtyard del chip (DRC courtyards_overlap, primo giro del
    2026-11-18). Qui il C si sposta in fuori lungo lo stesso asse finché esce dal riquadro."""

    def _attach(self, fps, ic, caps):
        import pcbnew
        super()._attach(fps, ic, caps)
        ux1, uy1, ux2, uy2 = self._bbox(fps[ic])
        c0 = fps[ic].GetPosition()
        for cref, _ in caps:
            cf = fps[cref]
            for _ in range(40):
                x1, y1, x2, y2 = self._bbox(cf)
                if x2 <= ux1 or x1 >= ux2 or y2 <= uy1 or y1 >= uy2:
                    break
                p = cf.GetPosition()
                dx, dy = p.x - c0.x, p.y - c0.y
                # asse dello spostamento: quello su cui il C sta già più fuori dal chip
                if abs(dy) / max(uy2 - uy1, 1e-6) >= abs(dx) / max(ux2 - ux1, 1e-6):
                    cf.SetPosition(pcbnew.VECTOR2I(p.x, p.y + (1 if dy >= 0 else -1) * pcbnew.FromMM(0.25)))
                else:
                    cf.SetPosition(pcbnew.VECTOR2I(p.x + (1 if dx >= 0 else -1) * pcbnew.FromMM(0.25), p.y))

    scritte = ()        # [(testo, x, y, altezza mm)] in serigrafia, sul lato dei componenti

    def build_pcb(self, layers=4):
        import pcbnew
        path = super().build_pcb(layers)
        b = pcbnew.LoadBoard(path)
        for testo, x, y, h in self.scritte:
            t = pcbnew.PCB_TEXT(b)
            t.SetText(testo)
            t.SetLayer(pcbnew.F_SilkS)
            t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(50.0 + x), pcbnew.FromMM(50.0 + y)))
            t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(h), pcbnew.FromMM(h)))
            t.SetTextThickness(pcbnew.FromMM(h * 0.15))
            b.Add(t)
        for fp in b.GetFootprints():        # la scritta dice già la sigla dei connettori
            if any(s[0].split()[0] == fp.GetReference() for s in self.scritte):
                fp.Reference().SetVisible(False)
        b.Save(path)
        return path


d = LickDesign("lickshot", HERE, "FLETCHER - lickshot rack 1U (dec. 179-198) - bozza v0.3", board=(280, 95), rev="0.3-bozza")
d.gnd = "AGND"
d.route_tries = 6
d.link_pairs = True   # cursore e capo dei trimmer a reostato sulla stessa rete (TMPB, POST)
d.power_nets("+9V", "+5V", "VIN", "VIN5", "RAW12", "AGND")

# pannello: x della scheda = x del pannello - X0 (la scheda va da 85 a 365 mm del pannello)
X0 = 85.0
L, H = 280.0, 95.0             # bordo davanti a y = H
PAN = json.load(open(os.path.join(ROOT, "docs", "pannelli", "lickshot-1u.json")))
COM = {c["nome"]: c for c in PAN["comandi"]}


# incavo per il corpo e i fili della levetta FIRE, che sta nel piano della scheda (asse a 6,5 mm)
d.tacche = [(COM["FIRE"]["x"] - X0 - 9, COM["FIRE"]["x"] - X0 + 9, 22)]


POT_CODICI = {"100k C": "POT-A9F15PC100K-0832", "500k B": "POT-A9F15PB500K-0753", "250k B": "POT-A9F15PB250K-0752",
              "10k B": "POT-A9F15PB10K-0748", "10k A": "POT-A9F15PA10K-0740"}      # Retroamplis, letti il 2026-12-23


def pot(nome, reti, val, nota):
    c = COM[nome]
    return d.part("RV", POT, val, POT_FP, {"1": reti[0], "2": reti[1], "3": reti[2]},
                  place=(c["x"] - X0, H, 0), anchor=POT_ANCORA,
                  note="%s; manopola %s, x %.0f mm sul pannello; Retroamplis %s" % (nota, nome, c["x"], POT_CODICI[val]))


def opa(ref, a, b, note=""):
    """TLC2272: a, b = (ingresso +, ingresso -, uscita)."""
    d.part("U", TLC2272, "TLC2272CD", SOIC8, {3: a[0], 2: a[1], 1: a[2], 5: b[0], 6: b[1], 7: b[2],
                                             8: "+9V", 4: "AGND"}, ref=ref, note=note)
    d.C("+9V", "AGND", "100n")


def trim(a, w, b, val, note):
    return d.part("RV", "Device:R_Potentiometer_Trim", val, TRIM, {1: a, 2: w, 3: b}, note=note)


# ---------------------------------------------------------------- alimentazione (§3.1, RISULTATI §6)

def RR(a, b, v1, v2, mezzo, note=""):
    """Due resistenze comuni in fila al posto di un valore raro (3,07 $ a tipo in fabbrica, dec. 211)."""
    d.R(a, mezzo, v1, note=note)
    d.R(mezzo, b, v2)


d.block = "ALIMENTAZIONE 12 V -> +9 V e +5 V"
d.part("J", "Connector_Generic:Conn_01x04", "ingresso DC (cavo)", xh(4), {1: "RAW12", 4: "AGND"}, ref="J1",
       place=(262, 6, 0), note="NOTA: filo verso la presa DC con blocco sul pannello dietro (dec. 189); "
                                "negativo flottante, la massa arriva dal MONO (RISULTATI §6)")
d.part("J", "Connector_Generic:Conn_01x02", "accensione (cavo)", xh(2), {1: "RAW12", 2: "SW12"}, ref="J4",
       place=(3.5, 55, 90), note="fili verso la levetta ON/OFF sul pannello davanti, a sinistra dopo il nome (dec. 199)")
d.part("D", "Diode:1N5819", "1N5819", "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal", {"A": "SW12", "K": "VIN"},
       note="protezione contro l'inversione (~0,35 V)")
d.CP("VIN", "AGND", "100u 25V")
d.part("U", "Regulator_Linear:L78L09_TO92", "78L09", "Package_TO_SOT_THT:TO-92_Inline_Wide",
       {"VI": "VIN", "VO": "+9V", "GND": "AGND"}, ref="U10", note="9 V per CMOS e op-amp (61 mW)")
d.C("VIN", "AGND", "330n", note="ingresso del 78L09")
d.C("+9V", "AGND", "100n")
d.CP("+9V", "AGND", "10u 25V", fp="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm")
d.R("VIN", "VIN5", "47", note="47 ohm + 100 uF: picchi del clock fuori dal ramo dei 9 V")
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

# ---------------------------------------------------------------- LFO (§3.2, Nold)
d.block = "LFO CD4069UB: trigger di Schmitt + integratore, LED"
d.part("U", CD4069, "CD4069UBM", SOIC14, {1: "SCHIN", 2: "SCHA", 3: "SCHA", 4: "SCH", 5: "INTIN", 6: "RAMP",
                                          9: "LDIN", 8: "LDOUT", 11: "AGND", 13: "AGND", 7: "AGND", 14: "+9V"},
       ref="U1", note="U1A + U1B trigger di Schmitt, U1C integratore di Miller; U1D sente FIRE per il LED (dec. 200); U1E-F ingressi a massa")
d.C("+9V", "AGND", "100n")
d.R("RAMP", "SCHIN", "10k", note="R4 di Nold: soglie 6/22 e 16/22 di VDD con R1")
d.R("SCH", "SCHIN", "22k", note="R1 di Nold")
d.C("RAMP", "INTIN", "1u film", "Capacitor_THT:C_Rect_L7.2mm_W4.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
    note="C1 dell'integratore, film")
d.R("SCH", "VELA", "33k", note="dec. 195 (Nold: 22k): massimo 33 colpi/s")
d.part("D", "Diode:1N4148", "1N4148", "Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal", {"A": "INTIN", "K": "SCH"},
       note="D3: risalita veloce, discesa lenta (il tono cade a ogni colpo)")
d.part("Q", "Transistor_BJT:2N3904", "2N3904", "Package_TO_SOT_THT:TO-92_Inline_Wide",
       {"B": "RAMP", "C": "+9V", "E": "LEDE"}, note="inseguitore del LED sull'uscita dell'integratore")
d.R("LEDE", "LEDA", "10k")
c = COM["LFO"]
d.part("D", "Device:LED", "LED 3 mm rosso alta efficienza", LED_FP, {1: "LEDK", 2: "LEDA"}, place=(c["x"] - X0, H + 4.0, 0),
       anchor=LED_ANCORA, note="NOTA: corrente di picco 0,45 mA, serve un LED ad alta efficienza; a 90 gradi, sporge 4 mm dal bordo per entrare nel pannello; l'altezza Z va fatta coincidere con quella dell'albero dei pot")

d.block = "LED SOLO A FIRE PREMUTO (dec. 200)"
d.C("FIREOUT", "LDIN", "100n", note="il colpo dopo il tasto: c'e solo a FIRE premuto")
d.R("LDIN", "LDOUT", "1M", note="U1D autopolarizzato: amplifica il colpo fino ai rail")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "LDAC", "K": "LDEN"}, note="rivelatore di picco")
# U1D a riposo sta a VDD/2, non a massa: senza il condensatore in serie quei 4,5 V fissi tenevano
# acceso il LED anche a FIRE spento (2026-12-23, sim/lickshot/led-fire-prima.cir e led-fire.cir)
d.C("LDOUT", "LDAC", "1u", C12, note="ferma la tensione fissa di U1D (VDD/2): passa solo il colpo")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "AGND", "K": "LDAC"}, note="ricarica il condensatore in serie a ogni semionda bassa")
d.C("LDEN", "AGND", "470n", note="~50 ms: il LED si spegne ~0,1 s dopo il rilascio")
d.R("LDEN", "AGND", "100k")
d.R("LDEN", "LDB", "100k")
d.part("Q", "Transistor_BJT:2N3904", "2N3904", "Package_TO_SOT_THT:TO-92_Inline_Wide",
       {"B": "LDB", "C": "LEDK", "E": "AGND"}, note="chiude il catodo del LED solo a FIRE premuto")

# ---------------------------------------------------------------- PROFONDITA (§3.3, profondita.cir)
d.block = "BUFFER DELLA RAMPA, VDD/2 e PROFONDITA (TLC2272)"
opa("U3", ("VMIDR", "VMID", "VMID"), ("RAMP", "RAMPB", "RAMPB"),
    note="A: buffer di VDD/2; B: buffer della rampa (ingresso 2,45-6,55 V, sotto i 7,5 V del modo comune)")
d.R("DEPN", "VMID", "10k", note="RG")
d.R("DEPN", "VCODRV", "5k1", note="RF: G 1,51 a 9 V (lickshot.md §6 punto 1)")
d.R("VCODRV", "VCOIN", "10k", note="R in serie al pin 9")
opa("U4", ("DEPW", "DEPN", "VCODRV"), ("VMID", "GN", "COLPO"),
    note="A: PROFONDITA non invertente riferito a VDD/2; B: guadagno del colpo (invertente)")

# ---------------------------------------------------------------- VCO (§3.4)
d.block = "VCO CD4046B (ALTEZZA)"
d.part("U", CD4046, "CD4046BM", SOIC16, {3: "AGND", 14: "AGND", 9: "VCOIN", 5: "AGND", 6: "VCOC", 7: "VCOC2",
                                         11: "VCOR", 4: "VCOOUT", 8: "AGND", 16: "+9V"}, ref="U2",
       note="solo VCO: R2 (pin 12) aperta, fmin = 0; ingressi dei comparatori e inhibit a massa")
d.C("+9V", "AGND", "100n")
d.C("VCOC", "VCOC2", "100n film", "Capacitor_THT:C_Rect_L7.2mm_W3.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
    note="C1 del VCO, film")
d.R("VCOR", "ALTA", "10k", note="R1 fisso: tetto a 700 Hz")

# ---------------------------------------------------------------- colpo e FIRE (§3.5)
d.block = "COLPO: passa-alto 14,5 Hz, guadagno a 0 dBu, FIRE"
d.C("VCOOUT", "HPA", "100n film", "Capacitor_THT:C_Rect_L7.2mm_W3.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
    note="passa-alto 15,9 Hz con 100k")
d.R("HPA", "GN", "100k", note="x0,174 con 15k + 2k4: 0,78 V di plateau. Niente partitore verso VMID: il VCO "
                              "gira sempre e i suoi fronti scuotevano VDD/2 (RISULTATI-scheda §3)")
RR("GN", "COLPO", "15k", "2k4", "GNMEZ", note="0,78 V di plateau = 0 dBu (dec. 187)")
d.part("J", "Connector_Generic:Conn_01x02", "FIRE (cavo)", xh(2), {1: "COLPO", 2: "FIREOUT"}, ref="J2",
       place=(COM["FIRE"]["x"] - X0, H - 28, 90), note="fili verso la levetta FIRE ON-OFF-(ON) sul pannello, i due contatti in parallelo (dec. 201)")
d.R("FIREOUT", "VMID", "100k", note="NOTA: tasto aperto = VOLUME a VDD/2, niente ingresso flottante")

# ---------------------------------------------------------------- VOLUME e somma (§3.5-§3.6, giro-att14.cir)
d.block = "VOLUME, SOMMA DEL GIRO, ATTENUATORE -14 dB (TLC2272)"
opa("U5", ("VOLW", "DRY", "DRY"), ("VMID", "SUMN", "SUM"),
    note="A: buffer dopo VOLUME; B: somma invertente DRY + FB")
d.R("DRY", "SUMN", "10k")
d.R("FB", "SUMN", "10k")
d.R("SUMN", "SUM", "10k")
RR("SUM", "ATT", "20k", "20k", "ATTMEZ", note="attenuatore -14 dB (0,2) prima dei BBD")
d.R("ATT", "VMID", "10k")

# ---------------------------------------------------------------- BBD e clock (§3.6)
d.block = "ECO: un V3205D, un V3102 (TEMPO), dec. 198"
d.C("ATT", "BBD1IN", "1u", C12, note="dal dominio 9 V al BBD a 5 V")
trim("+5V", "BIAS1", "AGND", "10k", "NOTA: polarizzazione dell'ingresso del BBD 1, da tarare sul pezzo")
d.R("BIAS1", "BBD1IN", "100k")
d.C("BIAS1", "AGND", "1u", C12, note="NOTA: tiene pulita la polarizzazione")
d.part("U", V3205, "V3205D", DIP14, {int(V3205_PAD[str(k)]): v for k, v in {
    7: "BBD1IN", 6: "CP1A", 2: "CP2A", 8: "VGGA", 1: "AGND", 3: "B1O1", 4: "B1O2", 5: "+5V"}.items()},
    ref="U20", note="BBD 1; contenitore speciale lungo 19,2 mm sui fori 1-2, 6-9, 13-14 della DIP-14")
d.C("+5V", "AGND", "100n")
d.C("VGGA", "AGND", "2u2", C12, note="VGG del BBD: 2,2 + 1 uF verso massa, vicino a U20.14 (datasheet V3205D p. 4: 3,3 uF)")
d.C("VGGA", "AGND", "1u", C12)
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
opa("U6", ("VMID", "MKN", "POST"), ("VMID", "MXN", "MIX"),
    note="A: make-up; B: mix invertente")
d.R("DRY", "MXN", "10k")
d.R("ECOW", "MXN", "10k")
d.R("MXN", "MIX", "10k")
d.R("MIX", "OUTR", "100")
d.CP("OUTR", "JOUT", "10u 25V", fp="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",
     note="NOTA: elettrolitico col + verso il mix (VDD/2), il jack sta a 0 V")
d.R("JOUT", "AGND", "100k", note="scarica: passa-alto 0,17 Hz sul MONO da 1 MOhm")
d.part("J", "Connector_Generic:Conn_01x03", "uscita (cavo)", xh(3), {1: "JOUT", 3: "AGND"}, ref="J3",
       place=(240, 6, 0), note="NOTA: filo verso il jack mono sul pannello dietro (dec. 187)")

# ---------------------------------------------------------------- giro (giro-att14.cir)
# un chip per circuito (2026-12-18): col buffer in U6 e la saturazione in U7 insieme al mix i passivi
# dei diodi finivano a 62 mm dal loro op-amp (controllo audio A3)
d.block = "GIRO: PASSA-ALTO 150 Hz E SATURAZIONE (TLC2272)"
d.C("POST", "HPN", "100n film", "Capacitor_THT:C_Rect_L7.2mm_W3.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
    note="passa-alto del giro, 150 Hz")
RR("HPN", "VMID", "10k", "680", "HPMEZ")
opa("U7", ("HPN", "GY", "GY"), ("SATD", "SATN", "FB"),
    note="A: buffer dopo il passa-alto; B: guadagno dopo la saturazione")
RR("RIPW", "SATD", "10k", "2k7", "RIPMEZ", note="NOTA: 12,7k/10k = 0,44 (1,1 x 0,4 del netlist) prima dei diodi")
d.R("SATD", "VMID", "10k")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "SATD", "K": "VMID"}, note="saturazione")
d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": "VMID", "K": "SATD"}, note="saturazione")
d.R("SATN", "VMID", "10k")
d.R("SATN", "FB", "15k", note="x2,5 dopo i diodi")

# ---------------------------------------------------------------- comandi del pannello (dec. 196)
d.block = "COMANDI DEL PANNELLO (pot orizzontali)"
pot("ALTEZZA", ("AGND", "AGND", "ALTA"), "100k C",
    "reostato fra pin 3 e cursore: R scende in modo esponenziale, ottave uguali e nota che sale in senso orario "
    "(dec. 194); logaritmico inverso (C): un A coi capi scambiati NON fa la stessa curva")
pot("VELOCITÀ", ("INTIN", "INTIN", "VELA"), "500k B",
    "reostato fra cursore e pin 3: R scende in senso orario, colpi più fitti (modello lineare)")
pot("PROFONDITÀ", ("VMID", "DEPW", "RAMPB"), "10k B", "fra VDD/2 e la rampa (dec. 190)")
pot("VOLUME", ("VMID", "VOLW", "FIREOUT"), "10k A", "legge quadratica del modello")
pot("TEMPO", ("TMPB", "OSC1", "OSC1"), "250k B",
    "reostato fra pin 1 e cursore: ritardo che cresce in senso orario (dec. 193, lineare)")
pot("RIPETIZIONI", ("VMID", "RIPW", "GY"), "10k B", "guadagno del giro fino a 1,1")
pot("LIVELLO ECO", ("VMID", "ECOW", "POST"), "10k A", "eco al quadrato del modello")

d.block = "FORI DI FISSAGGIO"
for k, (x, y) in enumerate(((4, 71), (276, 71), (4, 4), (276, 45)), 1):
    d.part("H", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", {}, ref="H%d" % k,
           place=(x, y, 0), note="NOTA: foro senza pad; massa unica dal MONO (RISULTATI §6)")

d.scritte = [
    ("FLETCHER v0.3", 140, 6, 2.0),
    ("J1 DC 12V", 262, 12.5, 1.2), ("+", 254, 6, 1.5), ("-", 270, 6, 1.5),
    ("J3 OUT", 240, 12.5, 1.2), ("S", 233.5, 6, 1.2), ("G", 246.5, 6, 1.2),
    ("J4 POWER SW", 7, 44.5, 1.0),
    ("J2 FIRE", COM["FIRE"]["x"] - X0, 59, 1.0),
]

d.audio_rules = {
    "sensibili": r"^(SUMN|MKN|MXN|GN|DEPN|SATN|BBD[12]IN|HPN|SATD)$",
    "rumorose": r"^(CP[12][AB]|OSC\d|VGG[AB]|SCH|SCHA|SCHIN|VCOOUT|VCOC2?|RAW12|VIN5?)$",
    "regolatori": ["U10", "U11"],
}

# ---------------------------------------------------------------- pezzi fuori dalla scheda
# bom.csv elenca solo i pezzi saldati: questi servono per finire la macchina (2026-12-23)
FUORI = [
    (1, "zoccolo DIP-14, file a 7,62 mm", "U20 (V3205SD)", "Musikding scrive «16 Pin»: misurare 15,24 mm fra i piedini 1 e 4 prima di ordinare la scheda"),
    (1, "zoccolo DIP-8", "U22 (V3102D / MN3102)", ""),
    (1, "V3205SD di scorta", "U20", ""),
    (1, "V3102D / MN3102 / BL3102 di scorta", "U22", "esaurito da Musikding il 2026-12-23: trovare il clock prima di pagare il V3205SD; mai un MN3101"),
    (7, "manopola per albero liscio da 6,35 mm, con vite", "RV dei comandi", ""),
    (1, "levetta ON-OFF-(ON)", "FIRE, su J2", "dec. 201; i due contatti in parallelo; candidato Multicomp Pro 1MS5T1B1M1QE"),
    (1, "levetta ON-OFF", "accensione, su J4", "dec. 199"),
    (1, "jack 6,35 mm mono da pannello", "uscita, su J3", "dec. 187"),
    (1, "presa DC da pannello con blocco", "alimentazione, su J1", "dec. 189"),
    (1, "alimentatore a spina 12 V DC stabilizzato, isolato", "alimentazione", "dec. 189; polarità da accordare con la presa"),
    (1, "JST XHP-4", "spina di J1", "fili ai posti 1 (+12 V) e 4 (massa), 2 e 3 vuoti"),
    (1, "JST XHP-3", "spina di J3", "fili ai posti 1 (segnale) e 3 (massa), 2 vuoto"),
    (2, "JST XHP-2", "spine di J2 e J4", ""),
    (8, "contatto a crimpare JST SXH-001T-P0.6", "spine J1-J4", "o cavetti XH già crimpati"),
    (4, "distanziale M3 da ~9,35 mm con viti", "H1-H4", "togliere lo spessore del fondo (NOTE.md, scelta 2)"),
]


def bom_fuori():
    with open(os.path.join(HERE, "bom-fuori-scheda.csv"), "w") as f:
        f.write("quantita;pezzo;dove;nota\n")
        for r in FUORI:      # la nota non porta «;», che separa le colonne
            f.write("%d;%s;%s;%s\n" % (r[0], r[1], r[2], r[3].replace(";", ",")))


if __name__ == "__main__":
    bom_fuori()
    d.build(route="--no-route" not in sys.argv)
