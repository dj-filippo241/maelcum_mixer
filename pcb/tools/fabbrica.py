#!/usr/bin/env python3
"""File per JLCPCB (circuito stampato + montaggio) da una scheda gia' a PASSA. Non ordina e non carica niente.
Uso: python3 pcb/tools/fabbrica.py pcb/molly/molly.kicad_pcb [...]
Scrive <scheda>/fabbrica/: gerber.zip, bom-jlc.csv, cpl-jlc.csv, a-mano.csv. Codici dei pezzi: codici_jlc.csv (letti il 2026-12-24).
Prima di ordinare: nell'anteprima di JLCPCB controllare verso e rotazione di chip, diodi, transistor ed elettrolitici."""
import csv, json, math, os, re, subprocess, sys, tempfile, zipfile
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"; Q = os.path.dirname(os.path.abspath(__file__))
COD = {r["valore"]: r for r in csv.DictReader(open(os.path.join(Q, "codici_jlc.csv")), delimiter=";")}
def ohm(v):
    m = re.fullmatch(r"(\d+)([kM]?)(\d*)", v)
    return float(m[1] + "." + (m[3] or "0")) * {"": 1, "k": 1e3, "M": 1e6}[m[2]]
for v, r in COD.items():                     # 0805W8F1002 = 100 x 10^2: la sigla deve dire lo stesso valore
    m = re.fullmatch(r"0805W8F(\d{3})(\w)T5E", r["sigla"])
    if m:
        x = float(m[1]) * {"J": .1, "K": .01}.get(m[2], 10 ** int(m[2]) if m[2].isdigit() else 0)
        assert abs(x / ohm(v) - 1) < .001, "codice sbagliato per %s: %s" % (v, r["sigla"])
sys.path.insert(0, Q)
from sexpr import parse
# gradi da aggiungere alla rotazione KiCad: il pezzo nel catalogo JLCPCB e' orientato in modo diverso dall'impronta (2026-12-24).
# Misurati con pcb/tools/versi_jlc.py (piedini del catalogo contro KiCad) e visti nell'anteprima della FLETCHER. Vince il codice, poi la forma.
GIRA_COD = {"C158012": 180, "C144395": 180, "C157991": 180,   # JST XH 2, 4, 5 vie; 3, 6 e 7 vie: 0
            "C157972": 180, "C158031": 180,   # JST XH 8 e 11 vie: visti girati nell'anteprima dell'AEROL il 2026-12-27
            "C2992430": 180}   # 1N4148 DO-35: nell'anteprima la fascia era dalla parte dell'anodo
GIRA = (("SOIC-", 270), ("DIP-", 270), ("SOT-23", 180), ("SOT-363", 180), ("Potentiometer_Bourns_3266W", 270), ("Potentiometer_Bourns_3224W", 180), ("Relay_DPDT_Omron_G6K-2F", 270))
def verso(cod, fp): return GIRA_COD[cod] if cod in GIRA_COD else next((g for k, g in GIRA if fp.startswith(k)), 0)
def posizioni(pcb):
    """{ref: (x, y, lato, gradi KiCad, impronta)} col centro dei pad: KiCad da' il piedino 1 per i pezzi coi piedini, JLCPCB vuole il centro. y verso l'alto."""
    o = {}
    for e in parse(open(pcb).read()):
        if not (isinstance(e, list) and e[0] == "footprint"): continue
        L = [x for x in e if isinstance(x, list)]; ref = next(x[2] for x in L if x[0] == "property" and x[1] == "Reference"); at = [float(z) for z in next(x for x in L if x[0] == "at")[1:]] + [0.]
        P = [(float(q[1]), float(q[2])) for x in L if x[0] == "pad" for q in x if isinstance(q, list) and q[0] == "at"]
        if not P: continue
        cx, cy = ((min(z) + max(z)) / 2 for z in zip(*P)); r = math.radians(at[2]); f = e[1].split(":")[-1]
        o[ref] = (at[0] + cx * math.cos(r) + cy * math.sin(r), -(at[1] - cx * math.sin(r) + cy * math.cos(r)), "Top" if ["layer", "F.Cu"] in L else "Bottom", at[2] % 360, f)
    return o
def chiave(v, f):
    if "JST_XH" in f: return "xh" + str(int(re.search(r"_1x(\d+)", f)[1]))
    if "3224W" in f: return v + " 3224W"
    if "3266W" in f: return v + " 3266W"
    if "DIP-14" in f: return "DIP14"
    if "DIP-8" in f: return "DIP8"
    if f.startswith("CP_") or "film" in v: return v + " " + re.search(r"_(D[\d.]+mm|W[\d.]+mm)", f)[1]
    return v
def fai(pcb):
    d = os.path.dirname(os.path.abspath(pcb)); n = os.path.basename(pcb)[:-10]; o = os.path.join(d, "fabbrica"); os.makedirs(o, exist_ok=True)
    assert json.load(open(os.path.join(d, "out", "riepilogo.json")))["esito"] == "PASSA", n + ": non e' a PASSA"
    with tempfile.TemporaryDirectory() as t:
        run = lambda *a: subprocess.run([CLI, "pcb", "export", *a, pcb], check=True, capture_output=True)
        run("gerbers", "--no-protel-ext", "-l", "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts", "-o", t + "/")
        run("drill", "--excellon-separate-th", "-o", t + "/")
        with zipfile.ZipFile(os.path.join(o, "gerber.zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for x in sorted(os.listdir(t)): z.write(os.path.join(t, x), x)
        nf = len(os.listdir(t))
    pos = posizioni(pcb)
    B, mano = {}, []
    for r in csv.DictReader(open(os.path.join(d, "bom.csv")), delimiter=";"):
        k = chiave(r["valore"], r["impronta"]); refs = r["riferimenti"].split()
        if k in COD: B.setdefault(k, [r["impronta"], []])[1].extend(refs)
        elif not r["impronta"].startswith(("MountingHole", "PinHeader")): mano.append((len(refs), r["valore"], " ".join(refs), r["impronta"]))
    with open(os.path.join(o, "bom-jlc.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for k, (fp, refs) in sorted(B.items()): w.writerow([COD[k]["sigla"], ",".join(refs), fp, COD[k]["lcsc"]])
    cod = {x: COD[k]["lcsc"] for k, (_, refs) in B.items() for x in refs}; tutti = list(cod); manca = [x for x in tutti if x not in pos]; assert not manca, (n, "senza posizione", manca)
    with open(os.path.join(o, "cpl-jlc.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for x in tutti: p = pos[x]; w.writerow([x, "%.4fmm" % p[0], "%.4fmm" % p[1], p[2], "%g" % ((p[3] + verso(cod[x], p[4])) % 360)])
    with open(os.path.join(o, "a-mano.csv"), "w", newline="") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(["quantita", "valore", "riferimenti", "impronta"]); w.writerows(mano)
    ext = [k for k in B if COD[k]["tipo"] == "extended"]
    print("%s: %d file, %d pezzi montati, %d tipi, extended %d (%s) | a mano: %s" % (n, nf, len(tutti), len(B), len(ext), " ".join(ext), "; ".join("%d %s" % (a, b) for a, b, *_ in mano)))
if __name__ == "__main__":
    for p in sys.argv[1:]: fai(p)
