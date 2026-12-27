#!/usr/bin/env python3
"""Preventivo per 1 FLETCHER + 1 MOLLY MILLIONS + 1 AEROL, separate e insieme. Prezzi del 2026-12-24.
V = letto oggi dal venditore; P = dal preventivo del 18/12 (pcb/lickshot/PREVENTIVI.md); S = stima.
Scrive acquisti/preventivo.csv."""
import csv, os
USD = 1 / 1.0678          # cambio BCE del 2026-12-23
IVA = 1.22
jl = USD * IVA             # da dollari a euro con IVA
QUI = os.path.dirname(os.path.abspath(__file__))


# Tutto saldato in fabbrica; telai e frontali li fa Filippo (2026-12-24): qui non ci sono.
# AEROL: 15 schede in 4 pannelli (preamp/fabbrica.py; prezzo del 200 x 200, 49,70 $ per 5, usato per tutti), montaggio da montaggio_aerol.py: 695 $ per 2 copie.
# AEROL: euro letti su JLCPCB il 27/12 coi file veri, 5 stampati e 2 montati per pannello, senza IVA (stampato, montaggio e pezzi).
AEROL = {"TAGLIO": (46.39, 183.71),
         "EQ": (50.96, 189.96), "KILL GROWL IO LED": (46.39, 209.23), "NASTRO ALIM": (34.91, 123.55)}
# S: 50 $ di pezzi senza prezzo (LM337LM, C0G). Pezzi coi piedini: 3,58 $ a ordine + 0,0173 $ a punto, 2 copie; pezzi S.
def piedini(punti, pezzi, ordini=1): return 3.58 * ordini + 2 * punti * .0173 + 2 * pezzi
R = [  # voce, FLETCHER, MOLLY, AEROL, insieme (None = somma), segno
    ("Circuiti stampati JLCPCB, 5 per tipo (il minimo)", 41.50 * jl, 46.10 * jl, sum(x[0] for x in AEROL.values()) * IVA, None, "V, IVA S"),
    # FLETCHER e MOLLY: letti su JLCPCB il 24/12 coi file veri, senza IVA (59,31 e 79,58 euro). AEROL: tabella sopra.
    ("Montaggio e pezzi, 2 copie (il minimo)", 59.31 * IVA, 79.58 * IVA, sum(x[1] for x in AEROL.values()) * IVA + 50 * jl, None, "V; AEROL + 50 $ S per i pezzi a mano; IVA S"),
    ("Spedizione JLCPCB", 30.60 * jl, 30.60 * jl, 40 * jl, 60 * jl, "V le prime due, resto S"),
    ("Chip dell'eco e il suo clock, da infilare", 17.25, 17.25, 0, None, "V"),
    ("Pot", 22.85, 23.95, 70, None, "V; AEROL S (22, anche doppi e a scatto)"),
    ("Manopole, levette, jack, prese, alimentatore, LED, fili", 27 + 2.35 * IVA, 8 * 1.35 + 2.79 * IVA + 1.25 + 1.55 + 1.95 + 9.65 + 6 + 4 + 4,
     10 * 1.35 + 12 * 2 + 5 * 2.35 * IVA + 12 + 4 + 53 + 12 + 25, None, "levette e PA-30 V, resto P / S"),
    ("Spedizioni dei negozi", 35, 35, 45, 50, "S"),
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
print("# somma separate", round(sum(tot[:3])), "risparmio insieme", round(sum(tot[:3]) - tot[3]))
