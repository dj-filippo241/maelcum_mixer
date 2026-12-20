#!/usr/bin/env python3
"""Costo dei materiali di UN preamp mono. Scrive la tabella in 01-progetto.md fra i segni COSTO.   Uso: python3 preamp/costo.py
Prezzi IVA esclusa, minimo-massimo. Fonte: B = docs/09-budget.md (stesso pezzo, lettura del 22/10/2026),
V = letto dal venditore il 20/12/2026, S = stima senza preventivo."""
import os
IVA = 1.22
G = {
 "Elettronica": [
  ("OPA1654, 4 amplificatori per chip", 30, 1.60, 2.80, "B", "sulle schede disegnate: 27; l'EQ a JFET ne voleva 3 in piu'"),
  ("OPA1612, doppi", 5, 5.50, 7.50, "B", "uno per cella EQ"),
  ("TL072H, doppi", 6, .40, .90, "S", "LED e meter"),
  ("JFET doppio abbinato LSK389", 10, 4, 8, "B", "celle dell'EQ"),
  ("CD74HC4053, interruttori dei tagli", 8, .30, .60, "V", "Mouser da 0,35 a 0,63 $"),
  ("orologio a 250 kHz, triangolo, 4 comparatori veloci", 1, 5, 12, "S", ""),
  ("condensatori 1 % dei tagli", 22, .60, 2.00, "S", "C0G o film"),
  ("ADG1434, interruttori dei kill", 2, 6, 10, "B", "come la scheda LA"),
  ("comparatori e logica dei kill, LED, LM3915", 1, 8, 18, "S", ""),
  ("regolatori locali, LM317L / LM337L", 10, .90, 1.60, "S", "una coppia per TAGLIO, EQ e KILL"),
  ("trimmer multigiro", 12, .80, 2.00, "S", ""),
  ("altri passivi, diodi, ferriti (~520 pezzi)", 1, 50, 85, "S", ""),
  ("XLR Neutrik", 2, 1.80, 4.50, "B", "ingresso, uscita"),
  ("rele' di silenzio all'accensione", 1, 2, 4, "B", "")],
 "Comandi": [
  ("potenziometri singoli", 20, .90, 2.00, "B", "4 tagli, 5 GAIN, 5 POSITION, 5 WIDTH, ingresso"),
  ("potenziometri doppi, GROWL e NASTRO", 2, 1.10, 2.50, "B", ""),
  ("levette dei kill ON-OFF-(ON)", 5, 6, 12, "B", ""),
  ("manopole", 22, 1.10, 3.00, "S", "")],
 "Alimentazione": [
  ("alimentatore a spina 18 V alternata, 2 A", 1, 18, 32, "S", "letti ~14 € da 1 A e 24,90 $ il ricambio 18 V del dbx 266"),
  ("raddrizzatori, condensatori, regolatori, presa, interruttore", 1, 15, 28, "S", "scheda ALIM")],
 "Circuiti stampati": [
  ("8 disegni da 100 x 100 mm, 5 copie l'uno", 8, 4, 8, "V", "confronto prezzi pcbtools.eu: 4 $ a 2 strati, 8 $ a 4 strati"),
  ("spedizione e dazio delle schede", 1, 25, 45, "S", "")],
 "Telaio": [
  ("Modushop Slim Line 03/350, 3U, frontale 4 mm", 1, 82, 82, "V", "lo spazio non e' un limite: si puo' salire a 4U"),
  ("materiali per forare e stampare il frontale", 1, 15, 35, "S", "lavoro di Filippo"),
  ("cavetti fra le schede, distanziali, viti", 1, 50, 90, "S", "di piu' che con due schede grandi")],
 "Spedizioni": [("5-6 ordini", 1, 60, 110, "S", "")],
 "Prova e correzioni": [
  ("secondo giro di schede: 3 disegni con spedizione", 1, 37, 69, "S", "la schedina di prova e' la scheda TAGLIO stessa"),
  ("pezzi di ricambio", 1, 40, 80, "S", "")]}
# scelte confermate il 20/12 e passate in simulazione: differenza sul totale, IVA esclusa (EQ: compreso il secondo filtro a 60 kHz)
OPZ = [("EQ con gli interruttori dei tagli", -(10*4 + 3*1.6 + 6*.8) + 6, -(10*8 + 3*2.8 + 6*2) + 12),
       ("kill con chip comuni", -2*6 + 1.2, -2*10 + .6)]
eu = lambda x: f"{x:,.0f} €".replace(",", ".")
r = ["| Voce | Qtà | Totale, IVA esclusa | Fonte | Note |", "|---|---|---|---|---|"]; tot = {}
for g, v in G.items():
    a = sum(q * lo for _, q, lo, _, _, _ in v); b = sum(q * hi for _, q, _, hi, _, _ in v); tot[g] = (a, b)
    r.append(f"| **{g}** | | **{eu(a)} – {eu(b)}** | | |")
    r += [f"| {n} | {q} | {eu(q*lo)} – {eu(q*hi)} | {f} | {t} |" for n, q, lo, hi, f, t in v]
P = "Prova e correzioni"; base = [sum(t[i] for g, t in tot.items() if g != P) for i in (0, 1)]; pieno = [base[i] + tot[P][i] for i in (0, 1)]
con = [pieno[i] + sum(o[1 + i] for o in OPZ) for i in (0, 1)]
r += ["", "| Totale per un esemplare | IVA esclusa | IVA inclusa |", "|---|---|---|"]
r += [f"| {n} | {eu(x[0])} – {eu(x[1])} | **{eu(x[0]*IVA)} – {eu(x[1]*IVA)}** |" for n, x in (("se funziona al primo giro", base), ("con correzioni e ricambi", pieno), ("**versione scelta**: idem, con EQ a interruttori e kill comuni", con))]
r += ["", "Risparmi delle due scelte, IVA inclusa: " + "; ".join(f"{n} {eu(-x*IVA)} – {eu(-y*IVA)}" for n, x, y in OPZ) + "."]
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "01-progetto.md"); s = open(f).read()
i, j = s.index("<!-- COSTO -->"), s.index("<!-- /COSTO -->"); open(f, "w").write(s[:i] + "<!-- COSTO -->\n" + "\n".join(r) + "\n" + s[j:])
print("\n".join(r[-7:])); print({g: tuple(round(x) for x in t) for g, t in tot.items()})
