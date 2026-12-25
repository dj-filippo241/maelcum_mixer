#!/usr/bin/env python3
"""Fori del frontale di AEROL, letti da pannello/pannello.svg (approvato da Filippo il 24/12/2026: qui si legge soltanto).
Uso: python3 preamp/frontale/fori.py   Esce: fori.csv, fori.svg (disegno quotato), fori.dxf (1:1 in mm), e il controllo delle distanze.
Misure in mm dall'angolo in alto a sinistra, viste da davanti."""
import csv, json, math, os, re
import xml.etree.ElementTree as ET
Q = os.path.dirname(os.path.abspath(__file__)); NS = "{http://www.w3.org/2000/svg}"
L_INT, H_INT = 415, 120         # interno del telaio (modushop.biz, 1SL03350N, letto il 24/12/2026: 120 x 415 x 350)
# ingombro dietro e foro minimo, dai datasheet (preamp/frontale/LEGGIMI.md)
PEZZI = {"pot": dict(nome="Alpha RV16AF-10", serve=7.0, perche="filetto M7 x 0,75"),
         "pot doppio": dict(nome="Alpha RV16A01F-10", serve=7.0, perche="filetto M7 x 0,75"),
         "levetta": dict(nome="C&K 7107SYZQE", serve=6.35, perche="foro .250 del datasheet"),
         "LED banda": dict(nome="bicolore 3 mm, NON SCELTO", serve=3.25, perche="corpo 3,0 +-0,25"),
         "LED meter": dict(nome="3 mm, NON SCELTO", serve=3.25, perche="corpo 3,0 +-0,25")}
# incavo cieco dal RETRO per il dente dei pot (dec. 218): dente 2,8 x 1,2 mm, sporge 2,0, a 7,8 dal centro, a sinistra visto da davanti coi terminali in basso (disegno Alpha p. 2 e 4)
INC_X, INC_D, INC_P, DENTE, SPESSORE = -7.8, 3.2, 2.5, 2.0, 4.0
def tipo(n):
    if n.startswith("LED"): return "LED banda"
    if n.startswith("METER"): return "LED meter"
    if n.startswith("KILL"): return "levetta"
    return "pot doppio" if n in ("GROWL", "NASTRO") else "pot"
def leggi():
    r = ET.parse(os.path.join(Q, "..", "pannello", "pannello.svg")).getroot(); liv = {g.get("id"): g for g in r.findall(NS + "g")}
    f = liv["FONDO"].find(NS + "rect"); W, H = float(f.get("width")), float(f.get("height")); com = {}
    for e in liv["COMANDI"]:                    # posizione del disegno: il primo cerchio; manopola: il cerchio pieno
        cc = [e] if e.tag == NS + "circle" else e.findall(NS + "circle")
        k = cc[1] if e.tag == NS + "g" and not e.get("id").startswith("KILL") else cc[0]
        com[e.get("id")] = (float(k.get("cx")), float(k.get("cy")), 2 * float(k.get("r")))
    fori = []
    for c in liv["FORATURA"].iter(NS + "circle"):
        n = c.get("id")[5:]; fori.append(dict(nome=n, tipo=tipo(n), x=float(c.get("cx")), y=float(c.get("cy")), foro=2 * float(c.get("r")), sopra=com.get(n, (0, 0, 0))[2]))
    asole = [tuple(float(a.get(k)) for k in ("x", "y", "width", "height")) for a in liv["FORI_RACK"].iter(NS + "rect")]
    return W, H, com, fori, asole
def corpi(f):
    """ingombro dietro: cerchi (x, y, r) e rettangoli (x0, y0, x1, y1). Pot coi terminali in basso."""
    x, y, t = f["x"], f["y"], f["tipo"]
    if t.startswith("pot"): return [("c", x, y, 8.5), ("r", x - 7.5, y, x + 7.5, y + 13.5)]
    if t == "levetta": return [("r", x - 3.43, y - 6.35, x + 3.43, y + 6.35)]
    return [("c", x, y, 2.0)]                   # collare del LED: 4,0
def scatola(c): return (c[1] - c[3], c[2] - c[3], c[1] + c[3], c[2] + c[3]) if c[0] == "c" else c[1:]
def dist(a, b):
    if a[0] == b[0] == "c": return math.dist(a[1:3], b[1:3]) - a[3] - b[3]
    if a[0] == "c": a, b = b, a
    if b[0] == "c":
        dx = max(a[1] - b[1], 0, b[1] - a[3]); dy = max(a[2] - b[2], 0, b[2] - a[4]); return math.hypot(dx, dy) - b[3]
    dx = max(a[1] - b[3], 0, b[1] - a[3]); dy = max(a[2] - b[4], 0, b[2] - a[4]); return math.hypot(dx, dy) if dx or dy else -1
if __name__ == "__main__":
    W, H, com, fori, asole = leggi(); err = []; it = lambda v, n=2: f"{v:.{n}f}".replace(".", ",")
    # 1. il disegno e i fori dicono la stessa cosa?
    if set(com) != {f["nome"] for f in fori}: err.append("comandi e fori diversi: %s" % (set(com) ^ {f["nome"] for f in fori}))
    s = max(math.dist(com[f["nome"]][:2], (f["x"], f["y"])) for f in fori); print("comandi %d, fori %d, scarto massimo fra comando e foro %.3f mm" % (len(com), len(fori), s))
    if s > .01: err.append("foro fuori centro")
    J = {p["nome"].replace(" / ", "_").replace(" ", "_"): (p["x"], p["y"]) for p in json.load(open(os.path.join(Q, "..", "pannello", "coordinate.json")))["pezzi"]}
    print("coordinate.json contro svg: scarto massimo %.3f mm" % max(math.dist(J[f["nome"]], (f["x"], f["y"])) for f in fori))
    # 2. distanze dietro il frontale
    x0, x1, y0, y1 = (W - L_INT) / 2, (W + L_INT) / 2, (H - H_INT) / 2, (H + H_INT) / 2; lati, alto, cop = [], [], []
    for i, f in enumerate(fori):
        bb = [scatola(c) for c in corpi(f)]
        lati += [(min(b[0] for b in bb) - x0, f["nome"] + " / fianco sinistro"), (x1 - max(b[2] for b in bb), f["nome"] + " / fianco destro")]
        alto += [(min(b[1] for b in bb) - y0, f["nome"] + " / coperchio"), (y1 - max(b[3] for b in bb), f["nome"] + " / fondo")]
        for g in fori[i + 1:]: cop.append((min(dist(a, b) for a in corpi(f) for b in corpi(g)), f["nome"] + " / " + g["nome"], f["tipo"] == g["tipo"] == "LED meter"))
    for t, v in (("fianchi", lati), ("coperchio e fondo (telaio centrato sul frontale)", alto), ("fra i corpi dietro, meter escluso", [c for c in cop if not c[2]]), ("fra i collari del meter", [c for c in cop if c[2]])):
        v = sorted(v)[:3]; print("%s: %s" % (t, "; ".join("%.2f %s" % c[:2] for c in v)))
        if v[0][0] < 1: err.append("sotto 1 mm: " + v[0][1])
    # davanti: cappucci e fori
    d = sorted((math.dist((a["x"], a["y"]), (b["x"], b["y"])) - (a["sopra"] + b["sopra"]) / 2, a["nome"] + " / " + b["nome"]) for i, a in enumerate(fori) for b in fori[i + 1:] if a["tipo"] != "LED meter" or b["tipo"] != "LED meter")
    print("davanti, fra i pezzi: %.2f %s" % d[0])
    b = sorted((min(f["x"] - f["foro"] / 2, W - f["x"] - f["foro"] / 2, f["y"] - f["foro"] / 2, H - f["y"] - f["foro"] / 2), f["nome"]) for f in fori); print("bordo del frontale, dal foro: %.2f %s" % b[0])
    for t, p in PEZZI.items():
        q = {f["foro"] for f in fori if f["tipo"] == t}; g = min(q) - p["serve"]
        print("%-11s foro nell'svg %s, serve almeno %s (%s), gioco %+.2f" % (t, sorted(q), p["serve"], p["perche"], g))
    # incavi: gioco attorno al dente, alluminio che resta, distanza dai fori
    inc = [(f["nome"], f["x"] + INC_X, f["y"]) for f in fori if f["tipo"].startswith("pot")]; resta = SPESSORE - INC_P
    vic = min((math.dist((x, y), (f["x"], f["y"])) - INC_D / 2 - f["foro"] / 2, n + " / " + f["nome"]) for n, x, y in inc for f in fori)
    print("incavi %d: gioco sul dente %.2f di diametro e %.1f in fondo, restano %.1f mm davanti; foro piu' vicino %.2f %s" % (len(inc), INC_D - math.hypot(2.8, 1.2), INC_P - DENTE, resta, *vic))
    if INC_D < math.hypot(2.8, 1.2) or INC_P < DENTE + .3 or resta < 1 or vic[0] < 1: err.append("incavo del dente sbagliato")
    # 3. tabella
    ordine = sorted(fori, key=lambda f: (f["x"], f["y"]))
    with open(os.path.join(Q, "fori.csv"), "w", newline="") as h:
        w = csv.writer(h, delimiter=";"); w.writerow(["comando", "tipo", "x da sinistra", "y dall'alto", "y dal basso", "diametro foro (svg)", "minimo dal datasheet", "pezzo", "manopola"])
        for f in ordine: w.writerow([f["nome"], f["tipo"], it(f["x"]), it(f["y"]), it(H - f["y"]), it(f["foro"]), it(PEZZI[f["tipo"]]["serve"]), PEZZI[f["tipo"]]["nome"], it(f["sopra"], 0) if f["tipo"].startswith("pot") else ""])
        for k, (x, y, a, b_) in enumerate(asole, 1): w.writerow(["ASOLA_RACK_%d" % k, "asola", it(x + a / 2), it(y + b_ / 2), it(H - y - b_ / 2), "%s x %s" % (it(a, 1), it(b_, 1)), "", "vite rack", ""])
        for n, x, y in sorted(inc, key=lambda t: t[1:]): w.writerow(["INCAVO_" + n, "incavo cieco DAL RETRO, profondo %s" % it(INC_P, 1), it(x), it(y), it(H - y), it(INC_D), "", "dente antirotazione del pot", ""])
    # 4. DXF 1:1
    e = []
    def lin(a, b, c, d_, l): e.append("0\nLINE\n8\n%s\n10\n%.3f\n20\n%.3f\n11\n%.3f\n21\n%.3f" % (l, a, H - b, c, H - d_))
    for a in ((0, 0, W, 0), (W, 0, W, H), (W, H, 0, H), (0, H, 0, 0)): lin(*a, "CONTORNO")
    for x, y, a, b_ in asole:
        r = b_ / 2; lin(x + r, y, x + a - r, y, "ASOLE"); lin(x + r, y + b_, x + a - r, y + b_, "ASOLE")
        for cx, p, q in ((x + r, 90, 270), (x + a - r, 270, 90)): e.append("0\nARC\n8\nASOLE\n10\n%.3f\n20\n%.3f\n40\n%.3f\n50\n%d\n51\n%d" % (cx, H - y - r, r, p, q))
    LIV = {"pot": "POT", "pot doppio": "POT", "levetta": "LEVETTE", "LED banda": "LED_PROVVISORI", "LED meter": "LED_PROVVISORI"}
    for f in fori: e.append("0\nCIRCLE\n8\n%s\n10\n%.3f\n20\n%.3f\n40\n%.3f" % (LIV[f["tipo"]], f["x"], H - f["y"], f["foro"] / 2))
    for n, x, y in inc: e.append("0\nCIRCLE\n8\nINCAVI_RETRO_PROF_2.5\n10\n%.3f\n20\n%.3f\n40\n%.3f" % (x, H - y, INC_D / 2))
    open(os.path.join(Q, "fori.dxf"), "w").write("0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n70\n4\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n" + "\n".join(e) + "\n0\nENDSEC\n0\nEOF\n")
    # 5. disegno quotato
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + 60}mm" height="{H + 76}mm" viewBox="-30 -32 {W + 60} {H + 76}" font-family="Helvetica,Arial,sans-serif"><rect x="-30" y="-32" width="{W + 60}" height="{H + 76}" fill="#fff"/>']
    T = lambda x, y, s, z=2.6, c="#222", a="middle", rot="": o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{z}" fill="{c}" text-anchor="{a}"{rot and f" transform=%srotate({rot} {x:.2f} {y:.2f})%s" % (chr(34), chr(34))}>{s}</text>')
    P = lambda d_, c="#b8322a", w=.15, dash="": o.append(f'<path d="{d_}" stroke="{c}" stroke-width="{w}" fill="none"{f" stroke-dasharray=%s{dash}%s" % (chr(34), chr(34)) if dash else ""}/>')
    T(0, -26, "AEROL, frontale visto da davanti: centri dei fori in mm dall'angolo in alto a sinistra", 4.2, a="start")
    o.append(f'<rect width="{W}" height="{H}" fill="#faf9fc" stroke="#111" stroke-width=".4"/><rect x="{x0:.2f}" y="{y0:.2f}" width="{L_INT}" height="{H_INT}" fill="none" stroke="#2f6db5" stroke-width=".25" stroke-dasharray="3 1.5"/>')
    def spargi(v, passo):
        """posti delle etichette: ordinati, mai piu' vicini di `passo`"""
        p = list(v)
        for _ in range(400):
            for i in range(len(p) - 1):
                g = passo - (p[i + 1] - p[i])
                if g > 1e-3: p[i] -= g / 2; p[i + 1] += g / 2
        return p
    su = sorted({f["x"] for f in fori if f["y"] < 50}); giu = sorted({f["x"] for f in fori if f["y"] >= 50} | {x + a / 2 for x, y, a, _ in asole})
    for v, lato in ((su, -1), (giu, 1)):
        for x, p in zip(v, spargi(v, 3.6)):
            yy = [f["y"] for f in fori if f["x"] == x and (f["y"] < 50) == (lato < 0)] or [94.8]; bordo = 0 if lato < 0 else H
            P(f"M{x} {(min if lato < 0 else max)(yy):.2f}V{bordo + lato * 3}L{p:.2f} {bordo + lato * 7}"); T(p + .9, bordo + lato * 8 if lato < 0 else bordo + 8, it(x), 2.5, "#b8322a", "start" if lato < 0 else "end", "-90")
    sx = sorted({f["y"] for f in fori if f["tipo"] != "LED meter" and f["x"] < 420} | {y + b_ / 2 for x, y, a, b_ in asole}); dx = sorted({f["y"] for f in fori if f["x"] > 420})
    for v, bordo, lato in ((sx, 0, -1), (dx, W, 1)):
        for y, p in zip(v, spargi(v, 3.1)):
            xx = [f["x"] for f in fori if f["y"] == y and (f["x"] > 420) == (lato > 0)] or [asole[0][0]]
            P(f"M{(min if lato < 0 else max)(xx):.2f} {y}H{bordo + lato * 3}L{bordo + lato * 7} {p:.2f}"); T(bordo + lato * 8, p + .9, it(y), 2.5, "#b8322a", "end" if lato < 0 else "start")
    for x, y, a, b_ in asole: o.append(f'<rect x="{x}" y="{y}" width="{a}" height="{b_}" rx="{b_ / 2}" fill="#fff" stroke="#111" stroke-width=".3"/>')
    for f in fori:
        x, y, r = f["x"], f["y"], f["foro"] / 2
        if f["tipo"].startswith("pot"): o.append(f'<circle cx="{x}" cy="{y}" r="{f["sopra"] / 2}" fill="none" stroke="#999" stroke-width=".15" stroke-dasharray="1 1"/>')
        for c in corpi(f):
            b_ = scatola(c); o.append(f'<circle cx="{c[1]}" cy="{c[2]}" r="{c[3]}" fill="none" stroke="#9db7d6" stroke-width=".15"/>' if c[0] == "c" else f'<rect x="{b_[0]:.2f}" y="{b_[1]:.2f}" width="{b_[2] - b_[0]:.2f}" height="{b_[3] - b_[1]:.2f}" fill="none" stroke="#9db7d6" stroke-width=".15"/>')
        o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="#111" stroke-width=".3"/>'); P(f"M{x - r - .8} {y}h{2 * r + 1.6}M{x} {y - r - .8}v{2 * r + 1.6}", "#111", .1)
        if f["tipo"] != "LED meter":
            a, _, b2 = f["nome"].replace("TAGLIO_", "TAGLIO ").replace("_", " ", 1).partition(" ")
            if f["tipo"] == "LED banda": T(x - 3, y + .8, "LED " + b2, 2, a="end")
            elif f["tipo"] == "levetta": T(x + 4.4, y + .6, "KILL", 2, a="start"); T(x + 4.4, y + 3, b2, 2, a="start")
            else: T(x, y - 5.6, f["nome"].replace("_", " ") if a != "TAGLIO" else "TAGLIO", 2)
            if a == "TAGLIO": T(x, y + 6.6, f["nome"][7:].replace("_", " / "), 2)
    for n, x, y in inc: o.append(f'<circle cx="{x:.2f}" cy="{y}" r="{INC_D / 2}" fill="none" stroke="#c77a1e" stroke-width=".25" stroke-dasharray=".6 .4"/>')
    T(443.8, 98, "METER 1", 2); T(443.8, 35, "METER 10", 2)
    b0 = H + 24; P(f"M0 {b0}H{W}M0 {b0 - 2}v4M{W} {b0 - 2}v4", w=.25); T(W / 2, b0 - 1.2, it(W, 1), 3, "#b8322a"); P(f"M{W + 21} 0V{H}M{W + 19} 0h4M{W + 19} {H}h4", w=.25); T(W + 20, H / 2, it(H, 1), 3, "#b8322a", rot="-90")
    P(f"M{x0} {b0 + 7}H{x1}M{x0} {b0 + 5}v4M{x1} {b0 + 5}v4", "#2f6db5", .25); T(W / 2, b0 + 6, f"interno del telaio 415 (da x {it(x0, 1)} a x {it(x1, 1)})", 3, "#2f6db5")
    P(f"M0 {b0 + 14}h100M0 {b0 + 12}v4M100 {b0 + 12}v4", "#111", .25); T(102, b0 + 15, "barra di controllo: 100 mm", 2.8, a="start")
    T(0, b0 + 19, "Fori: 22 pot 7,2 · 5 levette 6,5 · 15 LED 3,1 (si allargano se il LED non entra) · 4 asole rack 10 x 6,8. Tratteggio grigio: manopola. Azzurro: corpo dietro. Arancione: incavo cieco DAL RETRO, 3,2 profondo 2,5, 7,8 a sinistra del pot.", 2.8, a="start")
    o.append("</svg>"); open(os.path.join(Q, "fori.svg"), "w").write("\n".join(o)); print("PASSA" if not err else "\n".join(err))
