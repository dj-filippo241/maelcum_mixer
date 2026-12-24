#!/usr/bin/env python3
"""Preventivo per 1 FLETCHER + 1 MOLLY MILLIONS, separate e insieme. Prezzi del 2026-12-24.
V = letto oggi dal venditore; P = dal preventivo del 18/12 (pcb/lickshot/PREVENTIVI.md); S = stima.
Scrive acquisti/preventivo.csv."""
import csv, os
USD = 1 / 1.0678          # cambio BCE del 2026-12-23
IVA = 1.22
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
jl = USD * IVA
R = [  # voce, FLETCHER, MOLLY, insieme (None = somma), segno
    ("Circuiti stampati JLCPCB, 5 per tipo (il minimo)", 41.50 * jl, 46.10 * jl, None, "V, IVA S"),
    ("Montaggio dei pezzi piccoli, 2 per tipo (il minimo)", montaggio(199, 11, P_FL) * jl, montaggio(338, 13, P_MO) * jl, None, "listino V, tipi col sovrapprezzo da catalogo V"),
    ("Spedizione JLCPCB", 30.60 * jl, 30.60 * jl, 38 * jl, "V, insieme S"),
    ("Chip dell'eco e il suo clock", 17.25, 17.25, None, "V, clock esaurito"),
    ("Pot Alpha", 22.85, 23.95, None, "V"),
    ("Altri pezzi da saldare a mano, TME", 15, 16, None, "P / S"),
    ("Manopole, levette, jack, presa, alimentatore, fili", 27 - 4 + 4 + 2.35 * IVA, 8 * 1.35 + 2.79 * IVA + 1.25 + 1.55 + 1.95 + 9.65 + 6 + 4 + 4, None, "levette V, commutatore pulsanti fili S, resto P"),
    ("Spedizioni dei negozi", 45, 45, 45, "S"),
    ("Telaio 1U Modushop", 68.32, 68.32, None, "P"),
    ("Foratura del frontale (10 fori / 13 fori)", 30.50, 42.70, None, "V"),
    ("Stampa del frontale", 36.60, 36.60, None, "V"),
    ("Distanziali e viti", 4, 5, None, "S"),
    ("Spedizione Modushop", 15, 15, 20, "S"),
]
righe = [(v, a, b, a + b if c is None else c, s) for v, a, b, c, s in R]
tot = [sum(r[i] for r in righe) for i in (1, 2, 3)]
elet = [sum(r[i] for r in righe[:8]) for i in (1, 2, 3)]
with open(os.path.join(QUI, "preventivo.csv"), "w", newline="") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["voce", "FLETCHER da sola", "MOLLY da sola", "insieme", "fonte"])
    for r in righe:
        w.writerow([r[0]] + [f"{x:.2f}".replace(".", ",") for x in r[1:4]] + [r[4]])
    w.writerow(["TOTALE"] + [f"{x:.2f}".replace(".", ",") for x in tot] + [""])
for r in righe: print(f"| {r[0]} | {r[1]:.0f} | {r[2]:.0f} | {r[3]:.0f} | {r[4]} |")
print("senza telaio", [round(x) for x in elet], "totale", [round(x) for x in tot])
print("separate", round(tot[0] + tot[1]), "insieme", round(tot[2]), "risparmio", round(tot[0] + tot[1] - tot[2]))
print("frontali forati e decorati in proprio", round(-(30.5 + 42.7 + 36.6 * 2)), " 15 tipi Extended passivi in meno", round(-15 * EXT * jl))
