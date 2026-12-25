#!/usr/bin/env python3
"""Disposizione delle 15 schede nel telaio 3U, su due piani.   Uso: python3 preamp/telaio.py   Esce: telaio.svg
Telaio: Slim Line 3U 350, interno 415 x 350 x 120 mm (scheda Audiophonics; il produttore non l'ho letto). y = 0 e' il frontale.
Ogni scheda e' girata col lato dei comandi verso il frontale. ALIM: lato dei regolatori verso il fianco destro, a 4,9 mm. Riserve: 45 mm dietro il frontale (pot, levette), 40 davanti al retro (XLR)."""
import os
L, P, H, FRONTE, RETRO, GIOCO = 415, 350, 120, 45, 40, 3
def fila(nomi, y, larg=100, prof=100, x0=None):
    tot = sum(larg for _ in nomi) + GIOCO * (len(nomi) - 1); x = (L - tot) / 2 if x0 is None else x0; out = []
    for n in nomi: out.append((n, x, y, larg, prof)); x += larg + GIOCO
    return out
PIANI = {"PIANO BASSO": fila(["TAGLIO %d" % i for i in range(1, 5)], FRONTE) + fila(["IO"], 205, x0=4) + fila(["ALIM"], 205, x0=L - 100 - 4.9),
         "PIANO ALTO": fila(["EQ " + b for b in "SUB KICK MID HIGH SUPER".split()], FRONTE, 80) + fila(["KILL", "GROWL", "NASTRO", "LED"], 205)}
# altezze: piedini 8, scheda 1,6, pezzo piu' alto (condensatori dell'ALIM 18 x 40 [tipico]); il piano alto sta a 62
ALTO = 62; err = []
if 8 + 1.6 + 40 + 5 > ALTO: err.append("ALIM tocca il piano alto")
if ALTO + 2 + 8 + 1.6 + 15 > H: err.append("piano alto troppo alto")
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -30 {2 * L + 60} {P + 75}" font-family="Helvetica,Arial,sans-serif"><rect x="-10" y="-30" width="{2 * L + 60}" height="{P + 75}" fill="#fff"/>']
COL = dict(TA="#f6dfa4", EQ="#f6dfa4", IO="#cfe6d2", AL="#f3c9bd")
for k, (nome, sch) in enumerate(PIANI.items()):
    X = k * (L + 40); o.append(f'<g transform="translate({X} 0)"><text x="0" y="-12" font-size="13" font-weight="700">{nome}</text><rect width="{L}" height="{P}" fill="#f7f7f5" stroke="#222" stroke-width="1.5"/>')
    o.append(f'<rect width="{L}" height="{FRONTE}" fill="#e8def2"/><text x="{L / 2}" y="27" font-size="10" text-anchor="middle">dietro il frontale: pot, levette, LED</text><rect y="{P - RETRO}" width="{L}" height="{RETRO}" fill="#e6e6e2"/><text x="{L / 2}" y="{P - 16}" font-size="10" text-anchor="middle">{"XLR ingresso e uscita a sinistra, presa PA-30 a destra" if k == 0 else "retro"}</text>')
    for i, (n, x, y, a, b) in enumerate(sch):
        if x < 0 or x + a > L or y < FRONTE or y + b > P - RETRO: err.append("fuori: " + n)
        for m, u, v, c, d in sch[i + 1:]:
            if x < u + c and u < x + a and y < v + d and v < y + b: err.append("sovrapposte: %s / %s" % (n, m))
        o.append(f'<rect x="{x:.1f}" y="{y}" width="{a}" height="{b}" rx="2" fill="{COL.get(n[:2], "#dde7f3")}" stroke="#222"/><text x="{x + a / 2:.1f}" y="{y + b / 2 + 4}" font-size="11" font-weight="700" text-anchor="middle">{n}</text>')
    if k == 0: o.append(f'<text x="{L / 2}" y="250" font-size="10" text-anchor="middle" fill="#444"><tspan x="{L / 2}">vuoto fra IO e ALIM:</tspan><tspan x="{L / 2}" dy="13">la corrente dei raddrizzatori</tspan><tspan x="{L / 2}" dy="13">resta lontana dall\'ingresso</tspan></text>')
    o.append("</g>")
o.append(f'<text x="0" y="{P + 22}" font-size="11">Interno {L} x {P} x {H} mm. Piano alto a {ALTO} mm dal fondo. I due regolatori dell\'ALIM si avvitano al fianco destro con la barra da 8 mm (pcb/alim/staffa.svg), con isolante.</text></svg>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "telaio.svg"), "w").write("\n".join(o))
print("%d schede" % sum(map(len, PIANI.values())), "PASSA" if not err else err)
