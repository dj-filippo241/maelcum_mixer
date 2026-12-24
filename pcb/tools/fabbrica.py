#!/usr/bin/env python3
"""File per JLCPCB (circuito stampato + montaggio) da una scheda gia' a PASSA. Non ordina e non carica niente.
Uso: python3 pcb/tools/fabbrica.py pcb/molly/molly.kicad_pcb [...]
Scrive <scheda>/fabbrica/: gerber.zip, bom-jlc.csv, cpl-jlc.csv, a-mano.csv. Codici dei pezzi: codici_jlc.csv (letti il 2026-12-24).
Prima di ordinare: nell'anteprima di JLCPCB controllare verso e rotazione di chip, diodi, transistor ed elettrolitici."""
import csv, json, os, re, subprocess, sys, tempfile, zipfile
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
        nf = len(os.listdir(t)); run("pos", "--format", "csv", "--units", "mm", "-o", os.path.join(t, "pos.csv"))
        pos = {r["Ref"]: r for r in csv.DictReader(open(os.path.join(t, "pos.csv")))}
    B, mano = {}, []
    for r in csv.DictReader(open(os.path.join(d, "bom.csv")), delimiter=";"):
        k = chiave(r["valore"], r["impronta"]); refs = r["riferimenti"].split()
        if k in COD: B.setdefault(k, [r["impronta"], []])[1].extend(refs)
        elif not r["impronta"].startswith(("MountingHole", "PinHeader")): mano.append((len(refs), r["valore"], " ".join(refs), r["impronta"]))
    with open(os.path.join(o, "bom-jlc.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for k, (fp, refs) in sorted(B.items()): w.writerow([COD[k]["sigla"], ",".join(refs), fp, COD[k]["lcsc"]])
    tutti = [x for _, refs in B.values() for x in refs]; manca = [x for x in tutti if x not in pos]; assert not manca, (n, "senza posizione", manca)
    with open(os.path.join(o, "cpl-jlc.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for x in tutti: p = pos[x]; w.writerow([x, p["PosX"] + "mm", p["PosY"] + "mm", "Top" if p["Side"] == "top" else "Bottom", p["Rot"]])
    with open(os.path.join(o, "a-mano.csv"), "w", newline="") as f:
        w = csv.writer(f, delimiter=";"); w.writerow(["quantita", "valore", "riferimenti", "impronta"]); w.writerows(mano)
    ext = [k for k in B if COD[k]["tipo"] == "extended"]
    print("%s: %d file, %d pezzi montati, %d tipi, extended %d (%s) | a mano: %s" % (n, nf, len(tutti), len(B), len(ext), " ".join(ext), "; ".join("%d %s" % (a, b) for a, b, *_ in mano)))
for p in sys.argv[1:]: fai(p)
