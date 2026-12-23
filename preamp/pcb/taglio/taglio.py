"""TAGLIO: un taglio continuo del PREAMP (todo 641). Scheda unica da 100 x 100, montata quattro volte.

Catena: IN -> filtro a variabili di stato del 4o ordine (4 integratori a resistenza commutata)
  -> HP_OUT (verso il taglio dopo) e BAND (banda bassa) -> kill sul nodo di somma
  SUM_IN (somma dei tagli prima) -> allpass del 2o ordine (2 integratori) -> + banda -> SUM_OUT.
Orologio: triangolo 0,25-4,25 V a 250 kHz dalla scheda che fa da MASTER, un comparatore per scheda.
Fonti: preamp/sim/genera_netlist.py, RISULTATI-tagli-continui.md, RISULTATI-eq-kill.md, valori.py.
Valori [PROVVISORIO]. Pinout: CD74HC4053 TI SCHS122O tab. 4-3; MCP6562 Microchip DS20002139E p. 1.
Montata come taglio 4 e MASTER (la prima, per il banco); le varianti stanno in NOTE.md.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "pcb", "tools"))
sys.path.insert(0, HERE)
from pcbgen import DesignRiprova, boxsym, libsym
from celle_vca import opa4, SOIC8, C12
from valori import righe, SOMME
sys.path.append(os.path.join(HERE, ".."))
from comune import scritte, stab_vicini

T = 4
V = righe()[T]
def val(x): return ("%gk" % round(x / 1e3, 3) if x >= 1e3 else "%g" % x)
def cap(c): return ("%gn" % round(c * 1e9, 3)) + " 1% C0G"

# centro di ogni chip in mm: gli interruttori accanto agli op-amp che servono. Col piazzamento automatico i nodi a massa
# virtuale arrivavano a 78 mm, accanto all'impulso a 250 kHz (2026-12-20)
POSTI = {"U1": (35, 28), "U4": (59, 27), "U2": (24.5, 52), "U3": (31, 77), "U5": (59, 65), "U7": (81, 30)}

class Taglio(DesignRiprova):
    def _clusters(self, groups): return stab_vicini(super()._clusters(groups))
    def pours(self, pcb):
        super().pours(pcb)
        import pcbnew
        b = pcbnew.LoadBoard(pcb); scritte(self, b); b.Save(pcb)
    def _place_near(self, fps, free, groups, fixed_boxes, X0, Y0, W, H, mm, gap):
        """I gruppi (chip coi suoi passivi) vanno interi ai posti di POSTI."""
        import pcbnew
        persi = [p.ref for p in free if p.ref not in POSTI]
        if persi: self.notes.append("pezzi senza posto: " + " ".join(persi))
        for ref, (x, y) in POSTI.items():
            c = fps[ref].GetPosition(); v = pcbnew.VECTOR2I(mm(X0 + x) - c.x, mm(Y0 + y) - c.y)
            for r in [ref] + [q for q, _ in groups.get(ref, [])]: fps[r].Move(v)
            g = self._gbox(fps, ref, groups); self.notes.append("gruppo %s: x %.0f-%.0f, y %.0f-%.0f" % (ref, g[0] - X0, g[2] - X0, g[1] - Y0, g[3] - Y0))
        return not persi

d = Taglio("taglio", HERE, "PREAMP TAGLIO: continuous crossover, one split", board=(100, 100), rev="0.1-bozza")
d.gnd = "AGND"
d.link_pairs = True
d.cluster_fuori = True
d.fanout_more = True
d.lato_dal_pad = True     # SOIC-16

HC4053 = boxsym("CD74HC4053", [
    ("14", "ACOM", "passive"), ("15", "BCOM", "passive"), ("4", "CCOM", "passive"),
    ("11", "S0", "input"), ("10", "S1", "input"), ("9", "S2", "input"), ("6", "E_N", "input")], [
    ("13", "A1", "passive"), ("12", "A0", "passive"), ("1", "B1", "passive"), ("2", "B0", "passive"),
    ("3", "C1", "passive"), ("5", "C0", "passive"),
    ("16", "VCC", "power_in"), ("8", "GND", "power_in"), ("7", "VEE", "power_in")],
    fp="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", desc="Triplo SPDT. Pinout TI SCHS122O tabella 4-3 (2026-12-20)")

C08 = "Capacitor_SMD:C_0805_2012Metric"
R08, CP6 = "Resistor_SMD:R_0805_2012Metric", "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm"
def fisso(pre, sym, v, fp, a, b, x, y, rot=0, note=""): d.part(pre, sym, v, fp, {1: a, 2: b}, note=note, place=(x, y, rot))

def hc(ref, a, b, c, gates, note="", at=None):
    """a, b, c = (comune, contatto attivo, contatto a riposo)"""
    d.part("U", HC4053, "CD74HC4053M96", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", {
        14: a[0], 13: a[1], 12: a[2], 15: b[0], 1: b[1], 2: b[2], 4: c[0], 3: c[1], 5: c[2],
        11: gates[0], 10: gates[1], 9: gates[2], 6: "AGND", 16: "+4V5", 8: "AGND", 7: "-4V5"}, ref=ref, note=note, place=at and (*at, 0))
    if at:
        fisso("C", "Device:C", "100n", C08, "+4V5", "AGND", at[0] + 5.8, at[1] - 4.45)
        fisso("C", "Device:C", "100n", C08, "AGND", "-4V5", at[0] - 5.8, at[1] + 3.18)
    else:
        d.C("+4V5", "AGND", "100n"); d.C("AGND", "-4V5", "100n")

def xh(ref, nets, nome, place):
    n = len(nets)
    d.part("J", "Connector_Generic:Conn_01x%02d" % n, nome, "Connector_JST:JST_XH_B%dB-XH-A_1x%02d_P2.50mm_Vertical" % (n, n),
           {i + 1: x for i, x in enumerate(nets)}, ref=ref, place=place)

def integ(a, m, o, x):
    """integratore: R dalla sorgente al comune dell'interruttore, C attorno all'op-amp"""
    d.R(a, x, val(V["R"]) + " 0.1%"); d.C(m, o, cap(V["C"]), C12, note="1% o scelti a gruppi col capacimetro")

P01 = " 0.1%"
def stab(n, a, b): d.part("C", "Device:C", "10p C0G", C08, {1: a, 2: b}, ref="C%d" % n, note="stabilita' dell'op-amp")   # preamp/pcb/stabilita.py
d.power_nets("+18V", "-18V", "AGND", width=0.6)
d.power_nets("+4V5", "-4V5", width=0.4)

d.block = "CONNETTORI (JST XH, ognuno di misura diversa dove un errore fa danni)"
xh("J1", ["+18V", "AGND", "AGND", "AGND", "-18V"], "alimentazione +-18", (8, 26, 90))
xh("J2", ["IN", "AGND", "SUM_IN", "AGND"], "ingressi", (8, 82, 90))
xh("J3", ["HP_OUT", "AGND", "SUM_OUT", "AGND", "BAND", "AGND"], "uscite", (93, 18, 270))
xh("J4", ["POT_A", "POT_W", "POT_B"], "manopola FREQ 10k lin", (93, 45, 270))
xh("J5", ["TRI", "AGND"], "triangolo 250 kHz", (93, 66, 270))
xh("J6", ["KILL_N", "AGND"], "kill (a massa = banda spenta)", (93, 82, 270))
for i, (x, y) in enumerate(((4, 4), (96, 4), (4, 96), (96, 96))):
    d.part("H", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", {}, ref="H%d" % (i + 1), place=(x, y, 0))

d.block = "ALIMENTAZIONE +-18 e +-4,5"      # posti fissi: striscia lungo il bordo in alto
fisso("C", "Device:C_Polarized", "47u 35V", CP6, "+18V", "AGND", 18, 8)
fisso("C", "Device:C_Polarized", "47u 35V", CP6, "AGND", "-18V", 27, 8)
d.part("U", "Regulator_Linear:LM317L_SO8", "LM317LDR2G", SOIC8, {1: "+18V", 2: "+4V5", 3: "+4V5", 6: "+4V5", 7: "+4V5", 4: "ADJP"}, ref="U8", place=(41, 7, 0))
fisso("R", "Device:R", "240 1%", R08, "+4V5", "ADJP", 38.5, 12); fisso("R", "Device:R", "620 1%", R08, "ADJP", "AGND", 43, 12, note="1,25 (1 + 620/240) = 4,48 V")
d.part("U", "Regulator_Linear:LM337L_SO8", "LM337LM/NOPB", SOIC8, {1: "-4V5", 2: "-18V", 3: "-18V", 6: "-18V", 7: "-18V", 4: "ADJN"}, ref="U9", place=(62, 7, 0))
fisso("R", "Device:R", "240 1%", R08, "-4V5", "ADJN", 59.5, 12); fisso("R", "Device:R", "620 1%", R08, "ADJN", "AGND", 64, 12)
fisso("C", "Device:C", "1u 50V X7R", C12, "+18V", "AGND", 34.5, 7, 90); fisso("C", "Device:C", "1u 50V X7R", C12, "AGND", "-18V", 68.5, 7, 90)
fisso("C", "Device:C", "10u 16V X7R", C12, "+4V5", "AGND", 46.9, 7, 90); fisso("C", "Device:C", "10u 16V X7R", C12, "AGND", "-4V5", 56.1, 7, 90)
d.part("C", "Device:C_Polarized", "10u 25V", "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", {1: "AGND", 2: "-4V5"}, ref="C90", place=(51.5, 7, 0), note="elettrolitico: il LM337L lo chiede per non oscillare (TI SNVS780E); coi soli ceramici no")
d.part("C", "Device:C_Polarized", "10u 25V", "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", {1: "+4V5", 2: "AGND"}, ref="C91", place=(51.5, 13.5, 0), note="smorza il LM317L coi ceramici (onsemi LM317L, External Capacitors)")

d.block = "FILTRO: somma e primi tre integratori"
d.R("IN", "SV", "10k" + P01); d.R("SV", "V", "10k" + P01)
d.R("SV", "B2", val(SOMME["RB2"]) + P01); d.R("SV", "B4", "10k" + P01)
d.R("PV", "B1", val(SOMME["RB1"]) + P01); d.R("PV", "B3", val(SOMME["RB1"]) + P01); d.R("PV", "AGND", val(SOMME["RPG"]) + P01)
for a, m, o, x in (("V", "M1", "B1", "X1"), ("B1", "M2", "B2", "X2"), ("B2", "M3", "B3", "X3")): integ(a, m, o, x)
stab(101, "SV", "V")
opa4(d, "U1", ("PV", "SV", "V"), ("AGND", "M1", "B1"), ("AGND", "M2", "B2"), ("AGND", "M3", "B3"))
d.R("IN", "AGND", "1M", note="ingresso definito a cavo staccato")
G = ("GATES",) * 3
hc("U4", ("X1", "M1", "AGND"), ("X2", "M2", "AGND"), ("X3", "M3", "AGND"), G)

d.block = "FILTRO: quarto integratore, uscita alta, somma con kill"
integ("B3", "M4", "B4", "X4")
d.R("V", "SH", "10k" + P01); d.R("SH", "HPO", "10k" + P01); d.R("HPO", "HP_OUT", "22", note="stacca la capacita' del cavo")
d.R("B4", "XK", "10k" + P01)
d.R("W", "SS", "10k" + P01); d.R("C1", "SS", val(SOMME["RS1"]) + P01); d.R("C2", "SS", "10k" + P01)
d.R("SS", "SUMO", "10k" + P01); d.R("SUMO", "SUM_OUT", "22")
d.R("SUM_IN", "SW", "10k" + P01); d.R("SW", "W", "10k" + P01); d.R("SW", "C2", "10k" + P01)
d.R("PW", "C1", val(SOMME["RC1"]) + P01); d.R("PW", "AGND", val(SOMME["RWG"]) + P01)
d.R("B4", "BAND", "1k", note="prelievo per il LED della banda, prima del kill")
stab(102, "SH", "HPO"); stab(103, "SS", "SUMO"); stab(104, "SW", "W")
opa4(d, "U2", ("AGND", "M4", "B4"), ("AGND", "SH", "HPO"), ("AGND", "SS", "SUMO"), ("PW", "SW", "W"))

d.block = "COMPENSAZIONE DI FASE e triangolo"
integ("W", "M5", "C1", "X5"); integ("C1", "M6", "C2", "X6")
opa4(d, "U3", ("AGND", "M5", "C1"), ("AGND", "M6", "C2"), ("VMID", "TM", "TRO"), ("AGND", "SPARE", "SPARE"),
     note="la sezione C fa il triangolo solo sulla scheda MASTER; la D e' di riserva")
d.R("SQ", "TM", "4k87 1%", note="solo MASTER; regola la frequenza"); d.C("TM", "TRO", "220p C0G", note="MASTER 220p; sulle altre 0 ohm")
d.R("TRO", "TRI", "100", note="solo MASTER")
d.R("+4V5", "VMID", "4k7 1%"); d.R("VMID", "AGND", "4k7 1%"); d.C("VMID", "AGND", "1u 25V X7R")

hc("U5", ("X4", "M4", "AGND"), ("X5", "M5", "AGND"), ("X6", "M6", "AGND"), G)

d.block = "COMPARATORI e manopola"
d.part("U", "Comparator:MCP6562", "MCP6562-E/SN", SOIC8, {3: "CTL", 2: "TRIC", 1: "GATE", 5: "HYS", 6: "VMID", 7: "SQ", 8: "+4V5", 4: "AGND"}, ref="U7",
       note="A: impulso; B: onda quadra del triangolo (solo MASTER, altrove resta fermo)")
d.C("+4V5", "AGND", "100n")
d.R("TRI", "TRIC", "10k", note="limita la corrente se il triangolo esce da 0-4,5 V (massimo 2 mA)")
d.R("TRO", "HYS", "10k 1%"); d.R("SQ", "HYS", "11k3 1%", note="ampiezza 2,24 x 10/11,3 = +-2 V")
fisso("R", "Device:R", val(V["RT"]) + " 1%", R08, "+4V5", "POT_A", 86, 43); fisso("R", "Device:R", val(V["RB"]) + " 1%", R08, "AGND", "POT_B", 86, 50)
d.R("POT_W", "POT_B", val(V["RL"]) + " 1%", note="piega la corsa: meta' manopola vicino alla media geometrica")
d.R("POT_W", "CTL", "1k"); d.C("CTL", "AGND", "100n X7R", C12, note="toglie il fruscio del cursore")
d.R("GATE", "GATES", "47"); fisso("R", "Device:R", "10k", R08, "KILL_N", "+4V5", 64.8, 47.9, note="senza cavo la banda e' accesa")

d.block = "KILL"
hc("U6", ("XK", "SS", "AGND"), ("AGND",) * 3, ("AGND",) * 3, ("KILL_N", "AGND", "AGND"), note="due sezioni libere a massa", at=(59, 46))
d.block = "PUNTI DI MISURA"
for n, net in enumerate(("GATES", "TRI", "B4", "SUMO", "AGND")):
    d.part("TP", "Connector_Generic:Conn_01x01", net, "Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical", {1: net}, ref="TP%d" % (n + 1), place=(26 + 12 * n, 96.5, 0))

d.audio_rules = {
    "sensibili": r"^(SV|PV|SH|SS|SW|PW|M\d)$",
    "cavo": r"^(POT_[ABW]|KILL_N)$",
    "rumorose": r"^(GATES?|SQ|TRI|TRO|TRIC|HYS|[+-]4V5)$",
    "regolatori": ["U8", "U9"],
}

if __name__ == "__main__":
    d.build(route="--no-route" not in sys.argv)
