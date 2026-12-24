"""Legge docs/pannelli/molly-1u.svg (il primo cerchio di ogni comando e' il centro) e scrive:
molly-1u.json = posizioni per la scheda (pcb/molly/molly.py); molly-1u-fori.dxf = fori del pannello in mm, 1:1.
Fori PROVVISORI (livello PROVVISORI del DXF): RIPARTI e INVERTI, finche' non c'e' il pezzo in mano."""
import json, os, re
import xml.etree.ElementTree as ET
Q = os.path.dirname(os.path.abspath(__file__)); W, H = 482.6, 44.45
POT = (7.2, "Alpha RD901F-20, boccola M7")
FORI = {k: POT for k in ("PITCH", "VELOCITA", "PROFONDITA", "VOLUME", "VOLUME_ECO", "FEEDBACK", "RIPETIZIONI")}
FORI.update(ONDA=(9.6, "Lorlin CK1026, boccola 9,52 mm; la spina antirotazione si taglia"), RIPARTI=(12.2, "PROVVISORIO: tipo PBS-11 a molla"),
            INVERTI=(12.2, "PROVVISORIO: tipo PBS-11A con ritenuta"), TRIGGER=(6.5, "Multicomp Pro DPDT, 1/4-40 UNS"),
            ACCENSIONE=(6.5, "levetta con boccola da 1/4 di pollice"), LED_LFO=(3.2, "LED da 3 mm"))
com = {}
for g in ET.parse(os.path.join(Q, "molly-1u.svg")).iter("{http://www.w3.org/2000/svg}g"):
    n = re.sub(r"_x5F_", "_", g.get("id", ""))
    if n in FORI:
        c = g.find("{http://www.w3.org/2000/svg}circle")
        com[n] = dict(x=float(c.get("cx")), y=float(c.get("cy")), foro=FORI[n][0], pezzo=FORI[n][1])
assert set(com) == set(FORI), "mancano: %s" % (set(FORI) - set(com))
json.dump(dict(pannello=dict(w=W, h=H), comandi=com), open(os.path.join(Q, "molly-1u.json"), "w"), ensure_ascii=False, indent=1)
e = []
def linea(x1, y1, x2, y2, l="CONTORNO"): e.append("0\nLINE\n8\n%s\n10\n%.3f\n20\n%.3f\n11\n%.3f\n21\n%.3f" % (l, x1, H - y1, x2, H - y2))
def cerchio(x, y, d, l): e.append("0\nCIRCLE\n8\n%s\n10\n%.3f\n20\n%.3f\n40\n%.3f" % (l, x, H - y, d / 2))
def arco(x, y, r, a, b): e.append("0\nARC\n8\nFORI\n10\n%.3f\n20\n%.3f\n40\n%.3f\n50\n%d\n51\n%d" % (x, H - y, r, a, b))
for a in ((0, 0, W, 0), (W, 0, W, H), (W, H, 0, H), (0, H, 0, 0)): linea(*a)
for x in (8.75, W - 8.75):
    for y in (6.35, H - 6.35):      # asola 10 x 6,8
        linea(x - 1.6, y - 3.4, x + 1.6, y - 3.4, "FORI"); linea(x - 1.6, y + 3.4, x + 1.6, y + 3.4, "FORI")
        arco(x - 1.6, y, 3.4, 90, 270); arco(x + 1.6, y, 3.4, 270, 90)
for n, c in com.items(): cerchio(c["x"], c["y"], c["foro"], "PROVVISORI" if "PROVV" in c["pezzo"] else "FORI")
open(os.path.join(Q, "molly-1u-fori.dxf"), "w").write("0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n70\n4\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n" + "\n".join(e) + "\n0\nENDSEC\n0\nEOF\n")
print(len(com), "comandi;", ", ".join("%s %.0f" % (k, v["x"]) for k, v in com.items()))
