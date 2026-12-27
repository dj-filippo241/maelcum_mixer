#!/usr/bin/env python3
"""File per JLCPCB delle 15 schede dell'AEROL in quattro pannelli da tagliare lungo le linee (V-cut). Non ordina e non carica niente.
Uso: python3 preamp/fabbrica.py     Esce: preamp/fabbrica/<pannello>/ con gerber.zip, bom-jlc.csv, cpl-jlc.csv, a-mano.csv, <pannello>.kicad_pcb
NASTRO e ALIM stanno da sole: al 24/12 non sono pronte da ordinare (01-progetto.md). Codici: codici_jlc.csv, letti il 2026-12-24."""
import csv, json, os, re, subprocess, sys, tempfile, uuid, zipfile
Q = os.path.dirname(os.path.abspath(__file__)); CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"; sys.path.insert(0, os.path.join(Q, "..", "pcb", "tools")); from sexpr import Q as S, dump, parse
import importlib.util; _m = importlib.util.spec_from_file_location("fabbrica_jlc", os.path.join(Q, "..", "pcb", "tools", "fabbrica.py")); _f = importlib.util.module_from_spec(_m); _m.loader.exec_module(_f); posizioni, verso = _f.posizioni, _f.verso
P = {"taglio": [["TAGLIO 1", "TAGLIO 2"], ["TAGLIO 3", "TAGLIO 4 (MASTER)"]], "eq": [["EQ SUB", "EQ KICK"], ["EQ MID", "EQ HIGH"], ["EQ SUPER", None]],
     "misto": [["KILL", "GROWL"], ["IO", "LED"]], "nastro-alim": [["NASTRO", "ALIM"]]}
# Sigle delle schede nei file per la fabbrica: una lettera per pannello e un numero. JLCPCB confronta le lettere dei nomi in una riga: con
# ESUB_R1 ed EKICK_R1 credeva a tipi diversi e toglieva la riga dal montaggio (visto nell'anteprima il 2026-12-27).
SIGLA = {n: k + str(i) for (k, r) in zip("TEMN", P.values()) for i, n in enumerate([x for riga in r for x in riga if x], 1)}
norma = lambda v: re.sub(r"(\d+)k(\d+)", r"\1.\2k", v)
form = lambda f: re.sub(r"(_3\.9x.*|_L?P[\d.]+mm.*|_\d{4}Metric)", "", f)
COD = {(r["valore"], r["formato"]): r for r in csv.DictReader(open(os.path.join(Q, "codici_jlc.csv")), delimiter=";")}
for (v, f), r in COD.items():               # resistenze UNI-ROYAL: la sigla deve dire lo stesso valore
    m = re.fullmatch(r"0805W8F(\d{3})(\w)T5E", r["sigla"])
    if m and f == "R_0805":
        x = float(m[1]) * {"J": .1, "K": .01}.get(m[2], 10 ** int(m[2]) if m[2].isdigit() else 0); n = re.match(r"([\d.]+)([kM]?)", v)
        assert abs(x / (float(n[1]) * {"": 1, "k": 1e3, "M": 1e6}[n[2]]) - 1) < .001, (v, r["sigla"])
VAR, h = {}, None
for l in csv.reader(open(os.path.join(Q, "montaggio.csv")), delimiter=";"):
    if l and l[0] == "pezzo": h = l[1:]; [VAR.setdefault(x, {}) for x in h]
    elif l: [VAR[x].__setitem__(l[0], v) for x, v in zip(h, l[1:])]
def scheda(n): return "cella-eq" if n is None or n.startswith("EQ") else "taglio" if "TAGLIO" in n else n.lower()
def pezzi(n):
    o = {}
    for r in csv.DictReader(open(os.path.join(Q, "pcb", scheda(n), "bom.csv")), delimiter=";"):
        for x in r["riferimenti"].split(): o[x] = (norma(r["valore"]), form(r["impronta"]))
    for x, v in VAR.get(n, {}).items():
        if v == "NON MONTARE": o.pop(x, None)
        elif x in o: o[x] = (norma(v), o[x][1])
    return o
def codice(v, f):
    if f.startswith("JST"): v = "JST XH %d" % int(re.search(r"1x(\d+)", f)[1])
    if f.startswith("Fuse"): v = "clip"
    if v in ("100n 1% C0G", "47n 1% C0G"): v = v.replace("1% C0G", "C0G 5%, uguali fra loro dentro ogni scheda: comprarne 25, gruppi col capacimetro")
    for a, b in COD:
        if a == v and (b == f or (f.startswith("JST") and b.split("_P2")[0] == f.split("_P2")[0]) or (f.startswith("Fuse") and b.startswith("Fuse"))): return COD[a, b]
    return None
def cli(*a): return subprocess.run([CLI, *a], check=True, capture_output=True)
MUOVI = {"at", "start", "end", "mid", "center", "xy"}
def sposta(e, dx, dy):
    """coordinate assolute di un oggetto della scheda; dentro un'impronta sono relative e restano come sono"""
    for x in e[1:]:
        if isinstance(x, list) and x:
            if x[0] in MUOVI: x[1], x[2] = "%.6f" % (float(x[1]) + dx), "%.6f" % (float(x[2]) + dy)
            if x[0] in ("pts", "polygon", "filled_polygon"): sposta(x, dx, dy)
def rinomina(e, pre):
    for x in e[1:]:
        if isinstance(x, list) and x:
            if x[0] == "net" and len(x) == 2 and x[1]: x[1] = S(pre + x[1])
            elif x[0] == "uuid": x[1] = S(str(uuid.uuid4()))
            else: rinomina(x, pre)
def pannello(nome, righe):
    o = os.path.join(Q, "fabbrica", nome); os.makedirs(o, exist_ok=True); f = os.path.join(o, nome + ".kicad_pcb"); B = None
    y, cpl, bom, mano, W, tagli = 0., [], {}, {}, 0., []
    for iy, riga in enumerate(righe):
        x = 0.
        for n in riga:
            src = os.path.join(Q, "pcb", scheda(n), scheda(n) + ".kicad_pcb"); assert json.load(open(os.path.join(os.path.dirname(src), "out", "riepilogo.json")))["esito"] == "PASSA", n
            s = parse(open(src).read()); bordo = [(float(q[1]), float(q[2])) for e in s if e[0] == "gr_line" and ["layer", "Edge.Cuts"] in e for q in e if q[0] in ("start", "end")]
            ox, oy = (min(c) for c in zip(*bordo)); w, a = (max(c) - min(c) for c in zip(*bordo)); pre = "%s/" % (n or "VUOTA").replace(" ", "_")
            if B is None: B = [e for e in s if not (isinstance(e, list) and e[0] in ("footprint", "segment", "via", "arc", "zone", "gr_text", "gr_line", "gr_arc", "gr_poly", "gr_circle", "gr_rect"))]
            for e in s:
                if isinstance(e, list) and e[0] in ("footprint", "segment", "via", "arc", "zone", "gr_text", "gr_line", "gr_arc", "gr_poly", "gr_circle", "gr_rect") and ["layer", "Edge.Cuts"] not in e:
                    sposta(e, x - ox, y - oy); rinomina(e, pre); B.append(e)
            if n:
                pz = pezzi(n)
                pos = posizioni(src)
                for r, (val, fp) in pz.items():
                    if fp.startswith(("MountingHole", "PinHeader_1x01")): continue
                    c = codice(val, fp); D = SIGLA[n] + "_" + r
                    if not c or not c["lcsc"]: mano.setdefault((val, fp), []).append(n.replace(" ", "_") + "_" + r); continue
                    assert r in pos, (n, r)
                    bom.setdefault((c["lcsc"], c["sigla"], fp, c["tipo"], c["nota"]), []).append(D); q = pos[r]
                    cpl.append([D, "%.4fmm" % (q[0] + x - ox), "%.4fmm" % (q[1] - y + oy), q[2], "%g" % ((q[3] + verso(c["lcsc"], q[4])) % 360)])
            x += w
            if n is not righe[iy][-1] and x < 200 and iy == 0: tagli.append(((x, 0), (x, None)))
        y += a; W = max(W, x)
        if iy < len(righe) - 1: tagli.append(((0, y), (W, y)))
    def seg(p, q, l, sp): B.append(["gr_line", ["start", "%g" % p[0], "%g" % p[1]], ["end", "%g" % q[0], "%g" % q[1]], ["stroke", ["width", str(sp)], ["type", "solid"]], ["layer", S(l)], ["uuid", S(str(uuid.uuid4()))]])
    for p, q in (((0, 0), (W, 0)), ((W, 0), (W, y)), ((W, y), (0, y)), ((0, y), (0, 0))): seg(p, q, "Edge.Cuts", .1)
    for p, q in tagli: seg(p, (q[0], y if q[1] is None else q[1]), "Cmts.User", .2)
    B.append(["gr_text", S("V-CUT along the lines on this layer"), ["at", "%g" % (W / 2), "-4", "0"], ["layer", S("Cmts.User")], ["uuid", S(str(uuid.uuid4()))], ["effects", ["font", ["size", "2", "2"], ["thickness", "0.2"]]]])
    open(f, "w").write(dump(B) + "\n")
    k = scheda(righe[0][0]); pro = json.load(open(os.path.join(Q, "pcb", "growl" if k == "kill" else k, ("growl" if k == "kill" else k) + ".kicad_pro"))); pro.setdefault("meta", {})["filename"] = nome + ".kicad_pro"; json.dump(pro, open(f[:-3] + "pro", "w"), indent=1)   # stesse regole delle schede
    with tempfile.TemporaryDirectory() as t:
        cli("pcb", "drc", "--format", "json", "--severity-all", "-o", t + "/d.json", f); d = json.load(open(t + "/d.json"))
    err = [v["type"] for v in d["violations"] if v["severity"] == "error"]; assert not d["unconnected_items"] and not err, (nome, "DRC", len(d["unconnected_items"]), {e: err.count(e) for e in err})
    with tempfile.TemporaryDirectory() as t:
        cli("pcb", "export", "gerbers", "--no-protel-ext", "-l", "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts,User.Comments", "-o", t + "/", f); cli("pcb", "export", "drill", "--excellon-separate-th", "-o", t + "/", f)
        with zipfile.ZipFile(os.path.join(o, "gerber.zip"), "w", zipfile.ZIP_DEFLATED) as z: [z.write(os.path.join(t, k), k) for k in sorted(os.listdir(t))]
    with open(os.path.join(o, "bom-jlc.csv"), "w", newline="") as g:
        w = csv.writer(g); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"]); [w.writerow([k[1], ",".join(r), k[2], k[0]]) for k, r in sorted(bom.items())]
    with open(os.path.join(o, "cpl-jlc.csv"), "w", newline="") as g: w = csv.writer(g); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]); w.writerows(cpl)
    with open(os.path.join(o, "a-mano.csv"), "w", newline="") as g: w = csv.writer(g, delimiter=";"); w.writerow(["quantita", "valore", "formato", "riferimenti"]); [w.writerow([len(r), k[0], k[1], " ".join(r)]) for k, r in sorted(mano.items())]
    print("%s: %g x %g mm, %d pezzi montati, %d tipi (%d extended), a mano %s" % (nome, W, y, len(cpl), len(bom), len({k[0] for k in bom if k[3] == "extended"}), ", ".join("%d %s" % (len(r), k[0]) for k, r in sorted(mano.items()))))
if __name__ == "__main__":
    for n in sys.argv[1:] or P: pannello(n, P[n])
