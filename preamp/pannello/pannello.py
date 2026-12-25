#!/usr/bin/env python3
"""Pannello del PREAMP, PROPOSTA da modificare (Filippo, 2026-12-20).   Uso: python3 preamp/pannello/pannello.py
Parte dal 5-way ridisegnato da Filippo (docs/pannelli/moduli-filippo-2026-11-10.pdf, posizioni in coordinate.json): stessa banda
(LED, GAIN 24 mm, levetta a destra, POSITION e WIDTH sotto), stessa colonna GROWL / NASTRO / meter. In piu' solo cio' che il preamp
ha gia' deciso: i quattro TAGLI, ognuno a cavallo delle due bande che divide, e INGRESSO. Misure in mm, origine = angolo in alto a sinistra.
Esce: pannello.svg (livelli di Illustrator = gruppi), coordinate.json. Il controllo finale cerca pezzi che si toccano."""
import json, math, os
Q = os.path.dirname(os.path.abspath(__file__))
W, H, OX = 482.6, 132.5, 16.3                  # frontale 19" 3U; OX = orecchia: l'area dei moduli di Filippo e' larga 450
C = dict(fondo="#e8def2", anello="#6a6a65", gain="#2a2f3a", pos="#2f2a3a", width="#2a3a37", sat="#3a332a", taglio="#2b2a33",
         ingr="#262626", indice="#f4f4f0", lev="#8a8a84", leva="#1f1f1e", testo="#1d1d1b", soft="#6b6b66")
FN = 'font-family="Helvetica Neue, Helvetica, Arial, sans-serif"'
BANDE = ["SUB", "KICK", "MID", "HIGH", "SUPER"]
TAGLI = [("40", "120", "SUB / KICK"), ("120", "500", "KICK / MID"), ("500", "2,7k", "MID / HIGH"), ("2,7k", "10k", "HIGH / SUPER")]
com, scr, fori, pezzi = [], [], [], []
xid = lambda s: s.replace(" / ", "_").replace(" ", "_")

def testo(x, y, t, s=2.7, col="testo", a="middle", b=False):
    scr.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{s}" text-anchor="{a}" fill="{C[col]}" {FN}{" font-weight=" + chr(34) + "bold" + chr(34) if b else ""}>{t}</text>')
def foro(nome, x, y, dia): fori.append(f'<circle id="foro_{xid(nome)}" cx="{x:.2f}" cy="{y:.2f}" r="{dia / 2:.2f}"/>')
def manopola(nome, x, y, dia, col, eti, scatto=False, capi=None):
    x += OX; r = dia / 2; g = [f'<g id="{xid(nome)}">', f'<circle cx="{x:.2f}" cy="{y}" r="{r + 1.6:.2f}" fill="none" stroke="{C["anello"]}" stroke-width=".25" stroke-dasharray=".6 1.2"/>']
    if scatto: g.append(f'<line x1="{x:.2f}" y1="{y - r - 2.8:.2f}" x2="{x:.2f}" y2="{y - r - 1.2:.2f}" stroke="{C["testo"]}" stroke-width=".5"/>')
    g += [f'<circle cx="{x:.2f}" cy="{y}" r="{r}" fill="{C[col]}"/>', f'<line x1="{x:.2f}" y1="{y - r * .25:.2f}" x2="{x:.2f}" y2="{y - r + 1:.2f}" stroke="{C["indice"]}" stroke-width=".8" stroke-linecap="round"/></g>']
    com.extend(g); testo(x, y + r + 5, eti, 2.9 if dia > 20 else 2.5, b=dia > 20); foro(nome, x, y, 7.2)
    if capi:
        q = (r + 4.2) * math.sin(math.radians(45))
        testo(x - q, y + q + 1, capi[0], 2.2, "soft", "end"); testo(x + q, y + q + 1, capi[1], 2.2, "soft", "start")
    pezzi.append(dict(tipo="manopola", nome=nome, x=round(x, 2), y=y, diametro=dia, scatto=scatto, raggio=r + 1.6))
def levetta(nome, x, y):
    x += OX; com.append(f'<g id="{xid(nome)}"><circle cx="{x:.2f}" cy="{y}" r="3.4" fill="{C["lev"]}" stroke="{C["leva"]}" stroke-width=".35"/><circle cx="{x:.2f}" cy="{y}" r="1.5" fill="{C["leva"]}"/></g>')
    testo(x, y - 6.5, "FISSO", 2.1, "soft"); testo(x, y + 7, "MOLLA", 2.1, "soft"); foro(nome, x, y, 6.5)
    pezzi.append(dict(tipo="levetta", nome=nome, x=round(x, 2), y=y, raggio=4.5))
def led(nome, x, y, col):
    x += OX; com.append(f'<circle id="{xid(nome)}" cx="{x:.2f}" cy="{y}" r="1.5" fill="{col}"/>'); foro(nome, x, y, 3.1)
    pezzi.append(dict(tipo="led", nome=nome, x=round(x, 2), y=y, raggio=1.6))

X0, PASSO, YT, YG, YB = 84, 66, 28, 74, 108.5
manopola("INGRESSO", 32, YG, 24, "ingr", "INGRESSO", capi=("muto", "+6"))
for i, b in enumerate(BANDE):
    x = X0 + PASSO * i
    testo(x + OX, 24, b, 3.6, b=True); led("LED " + b, x, 30, "#41a04c")
    manopola("GAIN " + b, x, YG, 24, "gain", "GAIN", True); levetta("KILL " + b, x + 24, YG - 11)
    manopola("POSITION " + b, x - 14.75, YB, 15, "pos", "POSITION"); manopola("WIDTH " + b, x + 14.75, YB, 15, "width", "WIDTH")
for i, (a, z, n) in enumerate(TAGLI): manopola("TAGLIO " + n, X0 + PASSO * (i + .5), YT, 24, "taglio", "TAGLIO", capi=(a, z))
manopola("GROWL", 408, 38, 24, "sat", "GROWL"); manopola("NASTRO", 408, 92, 24, "sat", "NASTRO")
ZONE = ["#3f6fd2"] + ["#3f9d4a"] * 4 + ["#e6d23a"] * 2 + ["#e0a526", "#d2452f", "#8e3fd2"]
for i in range(10): led("METER %d" % (i + 1), 427.5, 92.5 - 6 * i, ZONE[i])
testo(427.5 + OX, 99.5, "USCITA", 2.2, "soft")

rack = [f'<rect x="{x - 5:.2f}" y="{y - 3.4:.2f}" width="10" height="6.8" rx="3.4"/>' for x in (8.75, W - 8.75) for y in (37.7, 94.8)]
quote = [f'<g stroke="#b8322a" stroke-width=".25" fill="none"><path d="M0 {H + 8}H{W}M0 {H + 6}v4M{W} {H + 6}v4"/><path d="M-8 0V{H}M-10 0h4M-10 {H}h4"/><path d="M0 {H + 18}h100M0 {H + 16}v4M100 {H + 16}v4"/></g>',
  f'<g font-size="3" fill="#b8322a" {FN}><text x="{W / 2}" y="{H + 7}" text-anchor="middle">482,6 mm</text><text x="-9" y="{H / 2}" text-anchor="middle" transform="rotate(-90 -9 {H / 2})">132,5 mm (3U)</text>'
  f'<text x="104" y="{H + 19}">barra di controllo: 100 mm. Se misura altro, l\'importazione ha cambiato scala.</text>'
  f'<text x="0" y="{H + 27}">Fori PROVVISORI: pot 7,2 (Alpha 16 mm, M7), levetta 6,5 (C&amp;K 7107, 1/4-40), LED 3,1 mm. Da provare coi pezzi in mano.</text></g>']
liv = lambda n, r: f'<g id="{n}">\n' + "\n".join(r) + "\n</g>"
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W + 30}mm" height="{H + 45}mm" viewBox="-15 -10 {W + 30} {H + 45}">',
  liv("FONDO", [f'<rect id="frontale" width="{W}" height="{H}" fill="{C["fondo"]}" stroke="#1b1b19" stroke-width=".35"/>']),
  liv("FORI_RACK", ['<g fill="#fff" stroke="#1b1b19" stroke-width=".3">'] + rack + ["</g>"]), liv("COMANDI", com), liv("SCRITTE", scr),
  liv("FORATURA", ['<g fill="none" stroke="#d2202f" stroke-width=".2">'] + fori + ["</g>"]), liv("QUOTE", quote), "</svg>"]
open(os.path.join(Q, "pannello.svg"), "w").write("\n".join(svg))
json.dump(dict(nota="mm dall'angolo in alto a sinistra del frontale", larghezza=W, altezza=H, pezzi=pezzi), open(os.path.join(Q, "coordinate.json"), "w"), indent=1, ensure_ascii=False)
LIB = (W - 415) / 2                             # telaio Slim Line 3U: 415 mm liberi fra i fianchi
CORPO = dict(manopola=9, levetta=5, led=3)      # mezza larghezza di cio' che sta dietro il frontale
err, vic = [], (9e9, "")
for i, a in enumerate(pezzi):
    if not LIB + CORPO[a["tipo"]] < a["x"] < W - LIB - CORPO[a["tipo"]]: err.append("dietro batte sul fianco: " + a["nome"])
    if a["y"] - a["raggio"] < 8 or a["y"] + a["raggio"] > H - 8 or a["x"] < OX + 7.5 + a["raggio"] or a["x"] > W - OX - 7.5 - a["raggio"]: err.append("troppo vicino al bordo: " + a["nome"])
    for b in pezzi[i + 1:]:
        l = math.dist((a["x"], a["y"]), (b["x"], b["y"])) - a["raggio"] - b["raggio"]
        if not (a["nome"][:5] == b["nome"][:5] == "METER"): vic = min(vic, (l, a["nome"] + " / " + b["nome"]))
        if l < 1: err.append("si toccano: %s / %s (%.1f)" % (a["nome"], b["nome"], l))
n = lambda t: sum(p["tipo"] == t for p in pezzi)
print("%d manopole, %d levette, %d LED; spazio minimo %.1f mm (%s)" % (n("manopola"), n("levetta"), n("led"), *vic)); print("PASSA" if not err else "\n".join(err))
