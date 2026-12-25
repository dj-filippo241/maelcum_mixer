#!/usr/bin/env python3
"""ALIM: consumi scheda per scheda, spina, calore dei regolatori.   Uso: python3 preamp/pcb/alim/conti.py
Correnti in mA per ramo, (tipica, massima in temperatura). Fonti (datasheet aperti il 24/12/2026):
OPA1679 TI SBOS855: 2 / 2,8 per canale. OPA1612 (preamp/datasheet.md): 3,6 / 4,5 per canale. TL072H TI: 1,13 / 2,5 per canale [2,5 e' la riga del TL07x: prudente].
LM339B TI: 0,8 / 1,6 per chip. LM3914, gemello del LM3915, TI: 6,1 / 9,2. MCP6562 Microchip: 0,1 / 0,13 per comparatore. Rele' G6K-2F 9,1.
Resistenze verso i rami: netlist delle schede (out/netlist.xml). Righe [ded] = deduzione."""
import math
A4, A2 = (8, 11.2), (7.2, 9.0)
def som(*v): return tuple(sum(x[i] * n for n, x in v) for i in (0, 1))
R317 = (1.25 / .2, 1.30 / .198)                 # partitore del regolatore locale da 4,5 V (200 ohm 1 %)
R337 = (1.25 / .2, 1.30 / .198)
LOC = (1, (.47 + .5 + .2 + .1, .5 + .8 + .26 + .3))      # TAGLIO, EQ: VMID, manopola, MCP6562, 4053 [ded]
def T(n): return som((n, A4), (1, R317), LOC), som((n, A4), (1, R337))
EQ = som((1, A4), (1, A2), (1, R317), LOC), som((1, A4), (1, A2), (1, R337))
KILL = som((1, A4), (1, R317), (2, (.8, 1.6)), (1, (3.2, 9))), som((1, A4), (1, R337))   # 6 resistenze da 4,7k e 5 da 10k; logica [ded]
GROWL = som((3, A4)), som((3, A4))
NASTRO = som((4, A4), (1, (3, 4.5))), som((4, A4))                                  # JFET 1,4-4,5 mA (rapporto A1)
IO = som((2, A4), (1, (9.1, 9.6)), (1, (1.1, 2))), som((2, A4))                     # rele', soglie, LM393
LED = som((12, (1.13, 2.5)), (1, (6.1, 9.2)), (1, (1.25 / .22, 1.3 / .218)), (5, (.8, 1.6)), (1, (.8, 3)), (5, (3.1, 6.2)), (5, (1.84, 3.7))), som((12, (1.13, 2.5)))
#      TL072H              LM3915            partitore 5 V                 LM339          tiraggi        LED di banda: 1 o 2 accesi   meter: 5 o 10 da 1,84
ALIM = (1.25 / .12 + 3.2, 1.3 / .1188 + 3.3), (1.25 / .12 + 3.2, 1.3 / .1188 + 3.3)
B = [("TAGLIO 1", 1, T(2)), ("TAGLIO 2, 3, 4", 3, T(3)), ("CELLA EQ", 5, EQ), ("KILL", 1, KILL), ("GROWL", 1, GROWL), ("NASTRO", 1, NASTRO), ("IO", 1, IO), ("LED", 1, LED), ("ALIM", 1, ALIM)]
print("| Scheda | Copie | + tipica | + massima | - tipica | - massima |\n|---|---|---|---|---|---|")
tot = [0] * 4
for n, q, (p, m) in B:
    r = [*p, *m]; tot = [a + q * b for a, b in zip(tot, r)]; print("| %s | %d | %s |" % (n, q, " | ".join("%.0f" % (q * x) for x in r)))
# segnale: classe AB, corrente media per ramo = Vpicco / (pi R) per ogni uscita; 114 uscite, 3 kohm a testa [ded].
# musica: 0 dBu tipico; forte = un terzo del tono continuo a +18 dBu su tutte le uscite insieme (il tono intero e' il limite, non succede)
seg = 114 * 1.1 / math.pi / 3, 114 * 8.7 / math.pi / 3 / 3, 114 * 8.7 / math.pi / 3
print("| segnale | | %.0f | %.0f | %.0f | %.0f |" % (seg[:2] * 2))
fermo = tot; tot = [t + seg[i % 2] for i, t in enumerate(tot)]
print("| **totale** | | %s |" % " | ".join("**%.0f**" % t for t in tot))
print("Limite teorico, tono a +18 dBu su ogni uscita: + %.0f, - %.0f mA" % (fermo[1] + seg[2], fermo[3] + seg[2]))

VUOTO = 1.20      # tensione a vuoto del PA-30 rispetto ai 17,5 V sotto carico: NON pubblicata, si misura col tester (17 V~ +10...25 % provati, vedi sotto)
RSER = 1.5        # R92 e R93, fra condensatori e regolatori
def spina(ku, il, vuoto=None, vf=.5, c=6600e-6, f=50):
    """Yamaha PA-30, 17,5-0-17,5 V 1,4 A (manuale MG206C): onda intera, un avvolgimento alla volta per ramo.
    Ritorna minimo e media all'ingresso del regolatore, corrente efficace di un avvolgimento"""
    emf = 17.5 * (vuoto or VUOTO); rs = (emf - 17.5) / 1.4
    vp = vm = 24.; dt = 1e-5; N = int(1 / f / dt); q = s = 0; mn = 99
    for k in range(40 * N):
        e = emf * math.sqrt(2) * ku * math.sin(2 * math.pi * f * k * dt); a = abs(e)
        ip = max(0, (a - vf - vp) / (rs + .06)); im = max(0, (a - vf - vm) / (rs + .06))
        vp += (ip - il[0]) * dt / c; vm += (im - il[1]) * dt / c
        if k >= 39 * N: mn = min(mn, vp - il[0] * RSER, vm - il[1] * RSER); q += (ip if e > 0 else im) ** 2; s += vp - il[0] * RSER
    return mn, s / N, math.sqrt(q / N)
def tabella():
    tip, mas = (tot[0] / 1e3, tot[2] / 1e3), (tot[1] / 1e3, tot[3] / 1e3)
    print("\n| Rete | Carico | minimo prima del regolatore | medio | scarto minimo su 17 V | avvolgimento, A efficaci (limite 1,4) | calore U1 | calore U2 |\n|---|---|---|---|---|---|---|---|")
    peggio = 0
    for ku in (.9, 1, 1.1):
        for n, il in (("tipico", tip), ("massimo", mas), ("progetto 0,55 A", (.55, .55))):
            a, b, i = spina(ku, il); p = [(b - 16.3) * x for x in il]                   # 16,3 V: uscita piu' bassa con la tolleranza
            if n == "massimo": peggio = max(peggio, max(p))
            print("| %d %% | %s | %.1f | %.1f | %.1f | %.2f | %.1f W | %.1f W |" % (ku * 100, n, a, b, a - 17, i, *p))
    return peggio, tip, mas
P, tip, mas = tabella(); P5 = max(P, (spina(1.1, (.55, .55))[1] - 16.3) * .55)
print("\nCaso peggiore per regolatore: %.1f W (carico massimo), %.1f W (0,55 A)" % (P, P5))
# catena termica, gradi per watt. RthJC 4 (onsemi LM337, tab. Thermal, TO-220): si usa 5. Per regolatore: foglio isolante 2, barra 0,2. Giunto barra-fianco 0,3 [ded]
# fianco 350 x 122 mm, alluminio 10 mm (pagina Audiophonics), solo faccia esterna. h = 8 W/m2K stretto nel rack, 12 all'aria [ded].
# Le schede scaldano tutte le pareti alla pari; sopra e sotto si contano chiusi da altri apparecchi: restano 0,19 m2.
def silicio(Ta, h, p1, p2, il):
    f = Ta + 17 * sum(il) / (h * .19) + (p1 + p2) / (h * .35 * .122); b = f + (p1 + p2) * .3; return f, b, b + max(p1, p2) * 7.2
print("\n| Ambiente | Attorno | Rete e carico | fianco | barra | silicio (limite 125) |\n|---|---|---|---|---|---|")
for Ta in (25, 40):
    for dove, h in (("all'aria", 12), ("chiuso nel rack", 8)):
        for n, ku, il in (("100 %, tipico", 1, tip), ("110 %, tipico", 1.1, tip), ("110 %, massimo", 1.1, mas)):
            v = spina(ku, il)[1] - 16.3; print("| %d | %s | %s | %.0f | %.0f | %.0f |" % (Ta, dove, n, *silicio(Ta, h, v * il[0], v * il[1], il)))
print("\nSenza barra, in aria a 40 gradi: silicio %.0f gradi (65 gradi/W, onsemi): si spegne" % (40 + P * 65))
print("\n| A vuoto | scarto minimo, rete 90 % massimo | avvolgimento, A | calore U1, rete 110 % massimo | silicio a 40 gradi, rack chiuso |\n|---|---|---|---|---|")
for v in (1.10, 1.15, 1.20, 1.25):
    lo = spina(.9, mas, v); hi = spina(1.1, mas, v); w = [(hi[1] - 16.3) * x for x in mas]
    print("| +%.0f %% | %.1f V | %.2f | %.1f W | %.0f |" % ((v - 1) * 100, lo[0] - 17, max(lo[2], hi[2]), w[0], silicio(40, 8, *w, mas)[2]))
