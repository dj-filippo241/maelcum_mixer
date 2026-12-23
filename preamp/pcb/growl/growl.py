"""GROWL del PREAMP (todo 641): accoppiamento in alternata, pad -6 dB, secondo filtro a 60 kHz, GROWL a bande.

Circuito scelto da Filippo (dec. 165, 175), copiato da pcb/five-way/five-way.py, in mono. Uscita DY1: -6 dB e INVERTITA.
Differenze dal 5-way, tutte nei pot: un doppio lineare 10k+10k normale.
 Miscela con carico 3,65k sul cursore (t^1,74); spinta dei bassi come partitore + buffer + 1k (era un reostato);
 spinta dei medi: fissa a +3 dB (scelta di Filippo del 18/12/2026, GROWL MEDI = FISSI +3), J5 col ponticello.
Livelli: dentro -6 dBu come nel 5-way (dec. 73). Valori [PROVVISORIO].
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..")]
from comune import *
CF = "Capacitor_SMD:C_1812_4532Metric"
d = Scheda("growl", HERE, "PREAMP GROWL: AC coupling, 60 kHz filter, three-band saturator", board=(100, 100), rev="0.1-bozza")
d.posti = {"U1": (50, 23), "U2": (48, 45), "U3": (49, 68)}
def R(a, b, v, **k): d.R(a, b, v + (P01 if "%" not in v else ""), **k)
def film(a, b, v, **k): d.C(a, b, v + " film", CF, **k)
def c0g(a, b, v, **k): d.C(a, b, v + " 1% C0G", C12, **k)
def np(a, b, v, **k): d.C(a, b, v + " 25V bipolare", CP6, **k)
def dd(a, k, x, y): d.part("D", "Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", {"A": a, "K": k}, place=(x, y, 0))

d.block = "CONNETTORI"
d.xh("J1", ["+18V", "AGND", "AGND", "AGND", "-18V"], "alimentazione +-18", (8, 26, 90))
d.xh("J2", ["IN", "AGND"], "ingresso", (8, 45, 90)); d.xh("J6", ["OUT", "AGND", "AGND"], "uscita", (8, 70, 90))
d.xh("J3", ["DDG", "DWG", "AGND", "GLOW", "GLW", "GLB"], "GROWL 10k+10k lin", (93, 20, 270))
d.xh("J5", ["GMID", "GMR", "AGND"], "spinta medi: ponte 1-2", (93, 62, 270))
d.fori()
d.block = "ALIMENTAZIONE"
d.fisso("C", "Device:C_Polarized", "47u 35V", CP6, "+18V", "AGND", 18, 6); d.fisso("C", "Device:C_Polarized", "47u 35V", CP6, "AGND", "-18V", 27, 6)

d.block = "INGRESSO: alternata, pad -6 dB, 60 kHz; somma del GROWL"
np("IN", "INC", "22u", note="toglie la continua dei tagli e dell'EQ: -3 dB a 0,4 Hz")
R("INC", "F1", "9.53k"); R("F1", "AGND", "9.53k", note="pad -6 dB"); d.R("IN", "AGND", "1M"); c0g("F1", "AGND", "560p")
R("FB", "F3", "1.33k"); R("F3", "F4", "1.33k"); c0g("F3", "E5", "3.9n"); c0g("F4", "AGND", "1n")
R("E5", "DS1N", "2k2"); R("DBG", "DS1N", "2k2"); R("DS1N", "DY1", "2k2")
R("DWG", "AGND", "3.65k", note="carico del cursore: meta' corsa 30 %")
d.stab(("DS1N", "DY1"))
opa4(d, "U1", ("F1", "FB", "FB"), ("F4", "E5", "E5"), ("AGND", "DS1N", "DY1"), ("DWG", "DBG", "DBG"))
d.block = "GROWL: bassi sotto 250 Hz, medi fino a 2,5 kHz"
for t, a, z in (("GA", "E5", "GLP1"), ("GB", "GLP1", "GLOW")):
    R(a, t + "1", "9k31"); R(t + "1", t + "2", "9k31"); film(t + "1", z, "100n"); film(t + "2", "AGND", "47n")
R("E5", "GRP", "10k"); R("GRP", "AGND", "10k"); R("GLOW", "GRN", "10k"); R("GRN", "GREST", "10k")
R("GREST", "GMC", "9k31"); c0g("GMC", "AGND", "6.8n")
d.stab(("GRN", "GREST"))
opa4(d, "U2", ("GA2", "GLP1", "GLP1"), ("GB2", "GLOW", "GLOW"), ("GRP", "GRN", "GREST"), ("GMC", "GMID", "GMID"))
d.block = "GROWL: saturatori e miscela"
d.Rf("GLB", "AGND", "1.1k 1%", 85, 31, 90); R("GLW", "AGND", "3.65k", note="spinta dei bassi: da circa 0 a +20 dB"); R("GLD", "GLGN", "1k"); R("GLGN", "GLOUT", "47k")
dd("GLGN", "GLA1", 26, 83); R("GLA1", "GLOUT", "470")
dd("GLOUT", "GLB1", 38, 83); dd("GLB1", "GLB2", 50, 83); dd("GLB2", "GLB3", 62, 83); R("GLB3", "GLGN", "470")
R("GMR", "GMGN", "7.15k", note="medi fissi a +3 dB: scelta di Filippo del 18/12/2026"); R("GMGN", "GMOUT", "10k")
dd("GMGN", "GMA1", 74, 83); dd("GMA1", "GMA2", 26, 88); dd("GMA2", "GMA3", 38, 88); R("GMA3", "GMOUT", "4k7")
dd("GMOUT", "GMB1", 50, 88); dd("GMB1", "GMB2", 62, 88); dd("GMB2", "GMB3", 74, 88); R("GMB3", "GMGN", "4k7")
np("GLOUT", "GLAC", "22u"); R("GLAC", "GDN", "11k1"); np("GMOUT", "GMAC", "10u"); R("GMAC", "GDN", "14k", note="pari livello a piccolo segnale con la spinta a +3 dB")
R("GLOW", "GDN", "10k"); R("GMID", "GDN", "10k"); R("GDN", "DDG", "10k")
d.stab(("GLGN", "GLOUT"), ("GMGN", "GMOUT"), ("GDN", "DDG"))
opa4(d, "U3", ("AGND", "GLGN", "GLOUT"), ("GLW", "GLD", "GLD"), ("AGND", "GMGN", "GMOUT"), ("AGND", "GDN", "DDG"))
d.block = "USCITA"; d.Rf("DY1", "OUT", "22", 17, 70, 90)
d.block = "PUNTI DI MISURA"; d.misure(("E5", "GLOW", "GMID", "DY1", "AGND"))
d.audio_rules = {"sensibili": r"^(DS1N|G[LM]GN|GDN|GRN)$", "cavo": r"^(DWG|GLW|GMR)$", "rumorose": r"^NESSUNA$", "regolatori": []}
if __name__ == "__main__": d.build(route="--no-route" not in sys.argv)
