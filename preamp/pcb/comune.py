"""Pezzi comuni delle schede del PREAMP: posti scelti a mano, connettori, alimentazione, 4053, comparatore con manopola.
La TAGLIO (gia' a PASSA) non lo usa: ha le stesse funzioni nel suo file."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "pcb", "tools"))
from pcbgen import DesignRiprova, boxsym
from celle_vca import opa4 as _opa4, opa2, SOIC8, C12, TRIM, diode
C08, R08 = "Capacitor_SMD:C_0805_2012Metric", "Resistor_SMD:R_0805_2012Metric"
CP6 = "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm"
P01 = " 0.1%"
def opa4(*a, **k):
    """OPA1679 al posto dell'OPA1654 (dec. 211): stessi piedini (TI SBOS855E, OUT A 1 ... OUT D 14, V+ 4, V- 11), 4,5 nV, 16 MHz, un terzo del prezzo"""
    return _opa4(*a, value="OPA1679IDR", **k)
def val(x): return "%gk" % round(x / 1e3, 3) if x >= 1e3 else "%g" % x
def cap(c): return "%gn" % round(c * 1e9, 3) + " 1% C0G"

HC4053 = boxsym("CD74HC4053", [
    ("14", "ACOM", "passive"), ("15", "BCOM", "passive"), ("4", "CCOM", "passive"),
    ("11", "S0", "input"), ("10", "S1", "input"), ("9", "S2", "input"), ("6", "E_N", "input")], [
    ("13", "A1", "passive"), ("12", "A0", "passive"), ("1", "B1", "passive"), ("2", "B0", "passive"),
    ("3", "C1", "passive"), ("5", "C0", "passive"),
    ("16", "VCC", "power_in"), ("8", "GND", "power_in"), ("7", "VEE", "power_in")],
    fp="Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", desc="Triplo SPDT. Pinout TI SCHS122O tabella 4-3 (2026-12-20)")

def stab_vicini(clus):
    """i 10 pF di stabilita' (C101 in su) prendono per primi il posto accanto all'ingresso dell'op-amp"""
    return {u: sorted(v, key=lambda t: not re.match(r"C1\d\d$", t[0])) for u, v in clus.items()}
NOMI = {"AGND": "0V", "PGND": "0V", "+18V": "+17", "-18V": "-17", "CHASSIS": "TEL", None: "vuoto"}
def scritte(d, b):
    """Serigrafia: nome della scheda in alto e il nome di ogni filo nella striscia fra connettore e bordo.
    Le reti si chiamano ancora +-18V, la tensione vera e' 17 V: si scrive quella."""
    import pcbnew
    mm = pcbnew.FromMM; W, H = d.board; X0 = Y0 = 50.0
    def testo(t, x, y, h, rot=0, largo=None):
        q = pcbnew.PCB_TEXT(b); q.SetText(t); q.SetLayer(pcbnew.F_SilkS)
        w = min(h, largo / max(len(t), 1) / 1.02) if largo else h
        q.SetTextSize(pcbnew.VECTOR2I(mm(w), mm(h))); q.SetTextThickness(mm(max(.12, min(w, h) * .15)))
        q.SetTextAngleDegrees(rot); q.SetPosition(pcbnew.VECTOR2I(mm(X0 + x), mm(Y0 + y))); b.Add(q)
    testo("AEROL " + d.name.upper(), W / 2, 1.9, 1.5)
    for p in d.parts:
        if not p.ref.startswith("J"): continue
        fp = b.FindFootprintByReference(p.ref); pads = [q for q in fp.Pads() if q.GetNumber()]
        xs = [q.GetPosition().x / 1e6 - X0 for q in pads]; ys = [q.GetPosition().y / 1e6 - Y0 for q in pads]
        for q, x, y in zip(pads, xs, ys):
            n = p.nets.get(q.GetNumber()); t = NOMI.get(n, n)
            if max(ys) - min(ys) > 1: testo(t, 2.4 if x < W / 2 else W - 2.1, y, 1.0, 0, 3.4)
            else: testo(t, x, H - 5.6, 1.0, 0, 2.3)

class Scheda(DesignRiprova):
    """d.posti = {chip: (x, y)}: il chip coi suoi passivi va intero a quel posto (centro del chip, mm)."""
    posti = {}
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.gnd = "AGND"; self.link_pairs = self.cluster_fuori = self.fanout_more = self.lato_dal_pad = True
        self.power_nets("+18V", "-18V", "AGND", width=0.6); self.power_nets("+4V5", "-4V5", width=0.4)
    def _clusters(self, groups): return stab_vicini(super()._clusters(groups))
    def _place_near(self, fps, free, groups, fixed_boxes, X0, Y0, W, H, mm, gap):
        import pcbnew
        persi = [p.ref for p in free if p.ref not in self.posti]
        if persi: self.notes.append("pezzi senza posto: " + " ".join(persi))
        for ref, (x, y) in self.posti.items():
            c = fps[ref].GetPosition(); v = pcbnew.VECTOR2I(mm(X0 + x) - c.x, mm(Y0 + y) - c.y)
            for r in [ref] + [q for q, _ in groups.get(ref, [])]: fps[r].Move(v)
            g = self._gbox(fps, ref, groups); self.notes.append("gruppo %s: x %.0f-%.0f, y %.0f-%.0f" % (ref, g[0] - X0, g[2] - X0, g[1] - Y0, g[3] - Y0))
        return not persi
    def fisso(self, pre, sym, v, fp, a, b, x, y, rot=0, note=""): self.part(pre, sym, v, fp, {1: a, 2: b}, note=note, place=(x, y, rot))
    def Rf(self, a, b, v, x, y, rot=0, note=""): self.fisso("R", "Device:R", v, R08, a, b, x, y, rot, note)
    def xh(self, ref, nets, nome, place):
        n = len(nets)
        self.part("J", "Connector_Generic:Conn_01x%02d" % n, nome, "Connector_JST:JST_XH_B%dB-XH-A_1x%02d_P2.50mm_Vertical" % (n, n), {i + 1: x for i, x in enumerate(nets)}, ref=ref, place=place)
    zone = ()       # colate extra dopo il routing: (rete, x0, y0, x1, y1) in mm, sui due strati esterni, sopra quella di AGND
    def pours(self, pcb):
        if self.zone:
            import pcbnew
            mm = pcbnew.FromMM; b = pcbnew.LoadBoard(pcb)
            for rete, x0, y0, x1, y1 in self.zone:
                for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                    z = self._zone(b, b.FindNet(rete), layer, 50.0, 50.0, *self.board, mm, pcbnew, prio=1)
                    o = z.Outline(); o.RemoveAllContours(); o.NewOutline()
                    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): o.Append(mm(50 + x), mm(50 + y))
            b.Save(pcb)
        super().pours(pcb)
        import pcbnew
        b = pcbnew.LoadBoard(pcb); scritte(self, b); b.Save(pcb)
    def fori(self, telaio=()):
        """telaio = numeri dei fori con la corona a CHASSIS: il distanziale di metallo li unisce al telaio"""
        W, H = self.board
        for i, (x, y) in enumerate(((4, 4), (W - 4, 4), (4, H - 4), (W - 4, H - 4))):
            if i + 1 in telaio:
                self.part("H", "Mechanical:MountingHole_Pad", "CHASSIS", "MountingHole:MountingHole_3.2mm_M3_Pad", {1: "CHASSIS"}, ref="H%d" % (i + 1), place=(x, y, 0), note="foro di fissaggio, a CHASSIS"); continue
            self.part("H", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3", {}, ref="H%d" % (i + 1), place=(x, y, 0))
    def stab(self, *coppie):
        """10 pF C0G fra ingresso invertente e uscita: compensa la capacita' d'ingresso dell'op-amp (preamp/pcb/stabilita.py).
        Sigle da C101 in su: le altre non cambiano numero."""
        for a, b in coppie:
            self._stab = getattr(self, "_stab", 100) + 1
            self.part("C", "Device:C", "10p C0G", C08, {1: a, 2: b}, ref="C%d" % self._stab, note="stabilita' dell'op-amp")
    def misure(self, reti, x0=26, passo=12):
        for n, net in enumerate(reti):
            self.part("TP", "Connector_Generic:Conn_01x01", net, "Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical", {1: net}, ref="TP%d" % (n + 1), place=(x0 + passo * n, self.board[1] - 3.5, 0))
    def alimentazione(self, up="U8", um="U9"):
        """striscia in alto: elettrolitici e +-4,48 V dai +-18"""
        C, f = "Device:C", self.fisso
        f("C", "Device:C_Polarized", "47u 35V", CP6, "+18V", "AGND", 18, 8); f("C", "Device:C_Polarized", "47u 35V", CP6, "AGND", "-18V", 27, 8)
        self.part("U", "Regulator_Linear:LM317L_SO8", "LM317LDR2G", SOIC8, {1: "+18V", 2: "+4V5", 3: "+4V5", 6: "+4V5", 7: "+4V5", 4: "ADJP"}, ref=up, place=(41, 7, 0))
        self.Rf("+4V5", "ADJP", "200 1%", 38.5, 12); self.Rf("ADJP", "AGND", "510 1%", 43, 12, note="1,25 (1 + 510/200) = 4,44 V")
        self.part("U", "Regulator_Linear:LM337L_SO8", "LM337LM/NOPB", SOIC8, {1: "-4V5", 2: "-18V", 3: "-18V", 6: "-18V", 7: "-18V", 4: "ADJN"}, ref=um, place=(62, 7, 0))
        self.Rf("-4V5", "ADJN", "200 1%", 59.5, 12); self.Rf("ADJN", "AGND", "510 1%", 64, 12)
        f("C", C, "1u 50V X7R", C12, "+18V", "AGND", 34.5, 7, 90); f("C", C, "1u 50V X7R", C12, "AGND", "-18V", 68.5, 7, 90)
        f("C", C, "10u 16V X7R", C12, "+4V5", "AGND", 46.9, 7, 90); f("C", C, "10u 16V X7R", C12, "AGND", "-4V5", 56.1, 7, 90)
        self.part("C", "Device:C_Polarized", "10u 25V", "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", {1: "AGND", 2: "-4V5"}, ref="C90", place=(51.5, 7, 0), note="elettrolitico: il LM337L lo chiede per non oscillare (TI SNVS780E); coi soli ceramici no")
        self.part("C", "Device:C_Polarized", "10u 25V", "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", {1: "+4V5", 2: "AGND"}, ref="C91", place=(51.5, 13.5, 0), note="smorza il LM317L coi ceramici (onsemi LM317L, External Capacitors)")
    def hc(self, ref, a, b, c, gates, note=""):
        """a, b, c = (comune, contatto attivo, contatto a riposo)"""
        self.part("U", HC4053, "CD74HC4053M96", "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", {
            14: a[0], 13: a[1], 12: a[2], 15: b[0], 1: b[1], 2: b[2], 4: c[0], 3: c[1], 5: c[2],
            11: gates[0], 10: gates[1], 9: gates[2], 6: "AGND", 16: "+4V5", 8: "AGND", 7: "-4V5"}, ref=ref, note=note)
        self.C("+4V5", "AGND", "100n"); self.C("AGND", "-4V5", "100n")
