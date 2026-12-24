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
# Tutto saldato in fabbrica; telai e frontali li fa Filippo (2026-12-24): qui non ci sono.
# AEROL: 15 schede in 4 pannelli 200 x 200 (49,70 $ per 5), montaggio da montaggio_aerol.py: 879 $ per 2 copie.
# S: 50 $ di pezzi senza prezzo (LM337LM, C0G). Pezzi coi piedini: 3,58 $ a ordine + 0,0173 $ a punto, 2 copie; pezzi S.
def piedini(punti, pezzi, ordini=1): return 3.58 * ordini + 2 * punti * .0173 + 2 * pezzi
A_OPA = 2 * 26 * (2.6423 - .7704)      # OPA1679 al posto di OPA1654, 2 copie
R = [  # voce, FLETCHER, MOLLY, AEROL, insieme (None = somma), segno
    ("Circuiti stampati JLCPCB, 5 per tipo (il minimo)", 41.50 * jl, 46.10 * jl, 4 * 49.70 * jl, None, "V, IVA S"),
    ("Montaggio dei pezzi piccoli, 2 copie (il minimo)", montaggio(199, 11, P_FL) * jl, montaggio(338, 13, P_MO) * jl, (879 + 50) * jl, None, "listino V, tipi rari contati"),
    ("Montaggio dei pezzi coi piedini, 2 copie", piedini(78, 6) * jl, piedini(85, 6) * jl, piedini(546, 22, 4) * jl, None, "listino V, pezzi S"),
    ("Spedizione JLCPCB", 30.60 * jl, 30.60 * jl, 40 * jl, 60 * jl, "V le prime due, resto S"),
    ("Chip dell'eco e il suo clock, da infilare", 17.25, 17.25, 0, None, "V, clock esaurito"),
    ("Pot", 22.85, 23.95, 70, None, "V; AEROL S (22, anche doppi e a scatto)"),
    ("Manopole, levette, jack, prese, alimentatore, LED, fili", 27 + 2.35 * IVA, 8 * 1.35 + 2.79 * IVA + 1.25 + 1.55 + 1.95 + 9.65 + 6 + 4 + 4,
     10 * 1.35 + 12 * 2 + 5 * 2.35 * IVA + 12 + 4 + 30 + 12 + 25, None, "levette V, resto P / S"),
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
print("# valori rari FLETCHER e MOLLY", round(-15 * EXT * jl), "| OPA1679", round(-A_OPA * jl), "| se anche i pezzi coi piedini pagano il tipo (~80)", round(80 * EXT * jl))
