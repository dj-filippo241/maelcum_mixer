#!/usr/bin/env python3
"""Costo dei materiali di UN preamp mono. Scrive la tabella in 01-progetto.md fra i segni COSTO.   Uso: python3 preamp/costo.py
Prezzi IVA esclusa, minimo-massimo. Fonte: B = docs/09-budget.md (stesso pezzo, lettura del 22/10/2026),
V = letto dal venditore il 20/12/2026, S = stima senza preventivo."""
import os
IVA = 1.22
G = {
 "Elettronica": [
  ("OPA1654, 4 amplificatori per chip", 36, 1.60, 2.80, "B", "tagli 10, kill e somma 2, EQ e colore 18, LED e meter 6"),
  ("OPA1612 e OPA1642, doppi", 12, 5.50, 7.50, "B", "scheda LB 8, ricevitore 1, ingresso e uscita bilanciati 3"),
  ("JFET doppio abbinato LSK389", 10, 4, 8, "B", "celle dell'EQ"),
  ("CD74HC4053, interruttori dei tagli", 8, .30, .60, "V", "Mouser da 0,35 a 0,63 $"),
  ("orologio a 250 kHz, triangolo, 4 comparatori veloci", 1, 5, 12, "S", ""),
  ("condensatori 1 % dei tagli", 22, .60, 2.00, "S", "C0G o film"),
  ("ADG1434, interruttori dei kill", 2, 6, 10, "B", "come la scheda LA"),
  ("comparatori e logica dei kill, LED, LM3915", 1, 8, 18, "S", ""),
  ("regolatori locali, LT3045 / LT3094", 1, 14, 22, "B", "piu' 78L/79L, LM317/337, BD139/140"),
  ("trimmer multigiro", 12, .80, 2.00, "S", ""),
  ("altri passivi, diodi, ferriti (~520 pezzi)", 1, 50, 85, "S", ""),
  ("XLR Neutrik", 2, 1.80, 4.50, "B", "ingresso, uscita"),
  ("rele' di silenzio all'accensione", 1, 2, 4, "B", "")],
 "Comandi": [
  ("potenziometri singoli", 20, .90, 2.00, "B", "4 tagli, 5 GAIN, 5 POSITION, 5 WIDTH, ingresso"),
  ("potenziometri doppi, GROWL e NASTRO", 2, 1.10, 2.50, "B", ""),
  ("levette dei kill ON-OFF-(ON)", 5, 6, 12, "B", ""),
  ("manopole", 22, 1.10, 3.00, "S", "")],
 "Alimentatore interno": [
  ("toroidale ~80 VA con schermo", 1, 30, 55, "S", ""),
  ("ponte, condensatori, pre-regolatori, aletta", 1, 25, 45, "S", ""),
  ("presa IEC con filtro, interruttore, fusibile", 1, 15, 30, "B", "")],
 "Circuiti stampati": [
  ("quattro schede nuove, 5 copie l'una (minimo)", 1, 165, 330, "S", "tagli+kill, EQ+colore, comandi, ingresso+uscita+alimentatore")],
 "Telaio": [
  ("Modushop Slim Line 03/350, 3U, frontale 4 mm", 1, 82, 82, "V", ""),
  ("forature e stampa del frontale", 1, 90, 220, "S", "~40 fori"),
  ("cablaggio, distanziali, viti", 1, 35, 70, "S", "")],
 "Spedizioni": [("5-6 ordini", 1, 60, 110, "S", "")],
 "Prova e correzioni": [
  ("schedina di prova di un taglio", 1, 40, 80, "S", "chiarisce disturbo a 250 kHz e colpo della manopola"),
  ("secondo giro di schede, 60 %", 1, 99, 198, "S", "come nel budget del mixer"),
  ("pezzi di ricambio", 1, 40, 80, "S", "")]}
eu = lambda x: f"{x:,.0f} €".replace(",", ".")
r = ["| Voce | Qtà | Totale, IVA esclusa | Fonte | Note |", "|---|---|---|---|---|"]; tot = {}
for g, v in G.items():
    a = sum(q * lo for _, q, lo, _, _, _ in v); b = sum(q * hi for _, q, _, hi, _, _ in v); tot[g] = (a, b)
    r.append(f"| **{g}** | | **{eu(a)} – {eu(b)}** | | |")
    r += [f"| {n} | {q} | {eu(q*lo)} – {eu(q*hi)} | {f} | {t} |" for n, q, lo, hi, f, t in v]
P = "Prova e correzioni"; base = [sum(t[i] for g, t in tot.items() if g != P) for i in (0, 1)]; pieno = [base[i] + tot[P][i] for i in (0, 1)]
r += ["", "| Totale per un esemplare | IVA esclusa | IVA inclusa |", "|---|---|---|"]
r += [f"| {n} | {eu(x[0])} – {eu(x[1])} | **{eu(x[0]*IVA)} – {eu(x[1]*IVA)}** |" for n, x in (("se funziona al primo giro", base), ("con prova, correzioni e ricambi", pieno))]
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "01-progetto.md"); s = open(f).read()
i, j = s.index("<!-- COSTO -->"), s.index("<!-- /COSTO -->"); open(f, "w").write(s[:i] + "<!-- COSTO -->\n" + "\n".join(r) + "\n" + s[j:])
print("\n".join(r[-4:])); print({g: tuple(round(x) for x in t) for g, t in tot.items()})
