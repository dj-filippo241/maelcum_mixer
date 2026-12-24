#!/usr/bin/env python3
"""Preventivo per 1 FLETCHER + 1 MOLLY MILLIONS + 1 AEROL, separate e insieme. Prezzi del 2026-12-24.
V = letto oggi dal venditore; P = dal preventivo del 18/12 (pcb/lickshot/PREVENTIVI.md); S = stima.
Scrive acquisti/preventivo.csv."""
import csv, os
USD = 1 / 1.0678          # cambio BCE del 2026-12-23
IVA = 1.22
jl = USD * IVA             # da dollari a euro con IVA
QUI = os.path.dirname(os.path.abspath(__file__))
EXT = 3.07                # $ per ogni tipo «Extended», per scheda diversa


def montaggio(punti, tipi_ext, pezzi):
    """JLCPCB Economic, minimo 2 schede: attivazione, stencil, conferma, punti, tipi Extended, pezzi (2 schede). In $."""
    return 8.18 + 1.53 + 0.45 + 2 * punti * 0.0016 + tipi_ext * EXT + pezzi


# pezzi per 2 schede, $: TLC2272 0,3764 (0,3002 da 50), 3224W 1,4474, CD4069 0,2148, CD4046 0,686 (19/11), 4013 0,238,
# TLC555 0,229, BCM857 0,1709; passivi stimati 1,5 e 2,5
P_FL = 10 * .3764 + 2 * 1.4474 + 2 * .2148 + 2 * .686 + 1.5
P_MO = 18 * .3764 + 4 * 1.4474 + 2 * .238 + 4 * .229 + 4 * .1709 + 2.5
# tipi Extended. FLETCHER: 7 passivi (10k7 110k 12k7 19k1 40k2 3u3 47/1206) + 4; MOLLY: gli stessi 7 + 750k + 5
# AEROL: 15 schede da 8 disegni (100 x 100, 8 $ per 5 copie), saldate a mano. Pezzi dalla distinta vera (preamp/lista-spesa.csv):
# prezzi dal catalogo JLCPCB, minimo 0,40 $ a riga. S: 10 LM337LM 12, LM3915 3, elettrolitici 15, C0G da scegliere 15 + 4,
# connettori e spine 35, pezzi senza prezzo 6.
A_CHIP, A_COND, A_RES, A_STIMA = 110.33, 19.62, 46.44, 90
A_OPA = 26 * (2.6423 - .7704)          # OPA1679 al posto di OPA1654
a_pezzi = (A_CHIP + A_COND + A_RES + A_STIMA) * jl
R = [  # voce, FLETCHER, MOLLY, AEROL, insieme (None = somma), segno
    ("Circuiti stampati JLCPCB, 5 per tipo (il minimo)", 41.50 * jl, 46.10 * jl, 8 * 8 * jl, None, "V, IVA S"),
    ("Montaggio dei pezzi piccoli in fabbrica (AEROL: a mano)", montaggio(199, 11, P_FL) * jl, montaggio(338, 13, P_MO) * jl, 0, None, "listino V, tipi col sovrapprezzo da catalogo V"),
    ("Spedizione JLCPCB", 30.60 * jl, 30.60 * jl, 40 * jl, 60 * jl, "V le prime due, resto S"),
    ("Chip dell'eco e il suo clock", 17.25, 17.25, 0, None, "V, clock esaurito"),
    ("Pezzi piccoli e chip dell'AEROL", 0, 0, a_pezzi, None, "2/3 catalogo V, 1/3 S"),
    ("Pot", 22.85, 23.95, 70, None, "V; AEROL S (22, anche doppi e a scatto)"),
    ("Altri pezzi da saldare a mano, TME", 15, 16, 0, None, "P / S"),
    ("Manopole, levette, jack, prese, alimentatore, LED, fili", 27 + 2.35 * IVA, 8 * 1.35 + 2.79 * IVA + 1.25 + 1.55 + 1.95 + 9.65 + 6 + 4 + 4,
     10 * 1.35 + 12 * 2 + 5 * 2.35 * IVA + 12 + 4 + 30 + 12 + 10, None, "levette V, resto P / S"),
    ("Spedizioni dei negozi", 45, 45, 70, 75, "S"),
    ("Telaio Modushop, 1U / 1U / 3U", 68.32, 68.32, 100.04, None, "P / P / V"),
    ("Foratura del frontale (10 / 13 / 42 fori)", 30.50, 42.70, 73.20, None, "V"),
    ("Stampa del frontale", 36.60, 36.60, 36.60, None, "V; per il 3U da confermare"),
    ("Distanziali e viti", 4, 5, 15, None, "S"),
    ("Spedizione Modushop", 15, 15, 18, 30, "S"),
]
righe = [(v, a, b, c, a + b + c if t is None else t, s) for v, a, b, c, t, s in R]
tot = [sum(r[i] for r in righe) for i in range(1, 5)]
with open(os.path.join(QUI, "preventivo.csv"), "w", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["voce", "FLETCHER da sola", "MOLLY da sola", "AEROL da solo", "insieme", "fonte"])
    for r in righe + [("TOTALE", *tot, "")]:
        w.writerow([r[0]] + [f"{x:.2f}".replace(".", ",") for x in r[1:5]] + [r[5]])
for r in righe: print("| " + r[0] + " | " + " | ".join(f"{x:.0f}" for x in r[1:5]) + f" | {r[5]} |")
print("| **Totale** | " + " | ".join(f"**{x:.0f}**" for x in tot) + " | |")
el = [sum(r[i] for r in righe[:9]) for i in range(1, 5)]
print("# senza telaio", [round(x) for x in el], "somma separate", round(sum(tot[:3])), "risparmio insieme", round(sum(tot[:3]) - tot[3]))
print("# valori rari -> comuni", round(-15 * EXT * jl), "| OPA1679", round(-A_OPA * jl), "| frontali in proprio", round(-(30.5 + 42.7 + 73.2 + 36.6 * 3)))
print("# TL072 al posto dei TLC2272", round(-(28 * (.3764 - .1628) + 2 * EXT) * jl))
