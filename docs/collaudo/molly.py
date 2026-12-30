#!/usr/bin/env python3
"""Foglio di collaudo di MOLLY MILLIONS (todo 734): molly.html e .pdf.   Uso: python3 docs/collaudo/molly.py
I punti vengono da pcb/molly/molly.kicad_pcb: se una rete cambia, lo script si ferma.
Numeri: sim/molly/RISULTATI-molly.md; dall'eco in poi quelli della FLETCHER (fletcher.py). «Stima» = deduzione."""
from comune import *
PAD = piedini("pcb/molly/molly.kicad_pcb")
P = {"M": ("J1.4", "AGND", "massa"), "A": ("D1.1", "VIN", "12 V dopo il diodo"), "B": ("U10.1", "+9V", "9 V"), "C": ("U11.1", "+5V", "5 V"),
     "D": ("RV9.1", "VMIDA", "metà alimentazione, suono"), "N": ("RV8.1", "VMID", "metà alimentazione, LFO"), "E": ("RV9.2", "VOLW", "sirena dopo VOLUME"), "F": ("RV10.3", "POST", "eco dopo la taratura"),
     "G": ("RV2.2", "BIAS1", "punto di lavoro dell'eco"), "H": ("U20.14", "VGGA", "tensione VGG del chip dell'eco"), "K": ("U20.9", "CP1A", "clock, fase 1"), "L": ("U20.2", "CP2A", "clock, fase 2")}
controlla(PAD, [v[:2] for v in P.values()] + [("J1.1", "RAW12"), ("J4.1", "RAW12"), ("J4.2", "SW12"), ("J3.1", "JOUT"), ("J3.3", "AGND"), ("J2.1", "COLPO"), ("J2.2", "FIREOUT"), ("J2.5", "LEDK"), ("J2.6", "AGND"), ("J5.5", "WSEL"), ("J6.1", "INVP"), ("J7.2", "RPB")])
assert not [p for p, v in PAD.items() if v[2] == "RAW12" and p not in ("J1.1", "J4.1")]      # con J4 staccato i 12 V non toccano altro
for p, n in (("RV1.2", "TUNE"), ("RV2.2", "BIAS1"), ("RV3.2", "BBD1OUT"), ("RV4.2", "TMPB"), ("RV5.2", "POST")): assert PAD[p][2] == n, p
d = {"M": (9, 1), "A": (-7, -2), "B": (-6, 5), "C": (6, 5), "D": (-6, -5), "N": (-6, -5), "E": (0, -8), "F": (0, -8), "G": (6, -5), "H": (6, -5), "K": (8, 1), "L": (-9, 3)}
M = mappa(PAD, "M0 0H360V95H0Z", "-4 -4 368 110", {k: (v[0],) + d[k] for k, v in P.items()},
    [("J1.1", "J1.4", "J1 · 12 V", 0, 8), ("J3.1", "J3.3", "J3 · uscita", 0, 8), ("J4.1", "J4.2", "J4 · accensione", 11, -8), ("J2.1", "J2.6", "J2 · TRIGGER", 0, -4.5), ("J5.1", "J5.5", "J5 · ONDA", 0, -4.5), ("J6.1", "J6.2", "J6 · INVERTI", 3, -4.5), ("J7.1", "J7.2", "J7 · RIPARTI", -3, -4.5), ("U20.1", "U20.8", "U20", 0, 1), ("U22.1", "U22.5", "U22", 0, 5)],
    [("RV1.2", "RV1", -10, 1), ("RV2.2", "RV2", -10, 1), ("RV3.2", "RV3", 0, -4), ("RV4.2", "RV4", 0, -4), ("RV5.2", "RV5", 10, 1)],
    [(r + ".2", t, 102) for r, t in (("RV6", "PITCH"), ("RV7", "VELOCITÀ"), ("RV8", "PROFONDITÀ"), ("RV9", "VOLUME"), ("RV10", "VOL. ECO"), ("RV11", "FEEDBACK"), ("RV12", "RIPETIZIONI"))], 1.15)
H = """<p>Scheda v0.1. Serve un tester; per la taratura della nota basta un accordatore sul telefono. Segui l'ordine e fermati alla prima riga che non torna. <b>Nessuna scheda è stata ancora provata:</b> i numeri vengono da simulazioni e calcoli. «Stima» vuol dire che il margine è una deduzione.</p>""" + M + """
<p><small>Scheda vista dall'alto, manopole verso di te. Puntini neri = piedini da toccare: """ + ", ".join("<b>%s</b> %s (%s)" % (k, n, p.replace(".", " piedino ")) for k, (p, _, n) in P.items()) + """. RV1-RV5 = le viti di taratura.</small></p>
<div class="stop"><b>Fermati e stacca la spina</b> se la corrente supera 120 mA, se un pezzo scotta o se senti odore. Prima di toccare i puntali in volt, controlla che il filo rosso del tester <b>non sia nella presa degli ampere</b>: farebbe un corto.</div>
<h2>1. Spento, zoccoli U20 e U22 vuoti, manopole e LED già saldati</h2>""" + tab([
 ("Spina dell'alimentatore", "Alimentatore nella presa, spina J1 <b>staccata dalla scheda</b>: rosso sul posto 1, nero sul posto 4", "+12 V (11,4-12,6)", "Segno meno: i fili sono scambiati. Non infilare J1"),
 ("Corto sui 12 V", "Alimentatore staccato, J4 staccato: ohm fra i due capi di J1", "Circuito aperto (OL)", "Saldature di J1 e J4"),
 ("Corto sui 9 V", "Ohm, rosso su B, nero su M. Aspetta che il numero si fermi", "Sopra 500 Ω (stima)", "Sotto 100 Ω c'è un corto: non accendere"),
 ("Corto sui 5 V", "Ohm, rosso su C, nero su M", "Sopra 500 Ω (stima)", "Sotto 100 Ω c'è un corto: non accendere"),
 ("Uscita", "Ohm fra i posti 1 e 3 di J3, cavo del jack staccato", "100 kΩ", "Zero: corto in J3"),
 ("Levetta TRIGGER", "Spina di J2 staccata: ohm fra i fili 1 e 2, poi 5 e 6", "Su 0 Ω, centro aperto, giù 0 Ω, tutte e due le coppie", "Contatti dei due lati da mettere in parallelo"),
 ("ONDA", "Spina di J5 staccata: ohm fra il filo 5 e i fili 1, 2, 3, 4", "0 Ω con un filo solo per posizione: triangolo, sega, quadra, seno", "Fili scambiati sul commutatore"),
 ("Pulsanti", "Spine di J6 e J7 staccate", "INVERTI resta chiuso dopo la pressione. RIPARTI chiude solo mentre premi", "Pulsanti o spine scambiati"),
]) + """<h2>2. Prima accensione, zoccoli ancora vuoti</h2>
<p>Stacca la spina J4. Metti il tester in <b>ampere, presa da 10 A</b>, e appoggia i puntali sui due piedini di J4: è il tester a chiudere il circuito e ad accendere la scheda.</p>""" + tab([
 ("Corrente", "Fra i due piedini di J4", "Fino a 50 mA: 0,05 sul display (stima)", "Oltre 0,12: stacca subito"),
 ("12 V dopo il diodo", "Ricollega J4 e la levetta di accensione. <b>Volt continui, filo rosso nella presa dei volt.</b> Nero su M, rosso su A", "11,65 V (11,0-12,3)", "Zero: levetta, J4 o verso di D1"),
 ("9 V", "Rosso su B", "9 V (8,6-9,4)", "Regolatore U10, o un corto dopo"),
 ("5 V", "Rosso su C", "5 V (4,75-5,25)", "Regolatore U11, o un corto dopo"),
 ("Le due metà", "Rosso su D, poi su N", "Metà del valore letto su B, uguali fra loro: 4,5 V", "D: U3. N: U8. Tutte e due: R2, R3"),
 ("Punto di lavoro dell'eco", "Rosso su G, gira la vite RV2", "Va da 0 a 5 V: <b>lasciala a 2,5 V</b>", "RV2 saldato male"),
]) + """<h2>3. Chip dell'eco</h2>
<p>Spegni e aspetta che A scenda sotto 0,5 V. Tocca un metallo a terra, poi infila U22 (il clock) e U20 (l'eco). Il piedino 1 di ogni chip va sul foro 1 dello zoccolo: controlla la tacca. U20 ha solo 8 piedini: usa i fori 1, 2, 6, 7, 8, 9, 13 e 14.</p>""" + tab([
 ("Corrente", "Come al punto 2", "Fino a 75 mA in tutto (stima)", "Chip al contrario: stacca subito"),
 ("5 V", "Nero su M, rosso su C", "Ancora 4,75-5,25 V", "Chip al contrario o guasto"),
 ("VGG", "Rosso su H", "4,67 V", "Zero o 5 V: U22"),
 ("Clock", "Rosso su K, poi su L, volt continui", "Circa 2,5 V tutti e due (stima)", "0 o 5 V fissi: U22 non oscilla"),
]) + """<h2>4. La sirena, senza eco</h2>
<p>Collega l'uscita a un canale col volume <b>basso</b>. VOLUME ECO e FEEDBACK a zero, VOLUME al massimo, TRIGGER in su. Il primo giro dell'LFO dopo l'accensione parte più in basso: a VELOCITÀ minima dura fino a 20 secondi, è normale.</p>""" + tab([
 ("Livello", "PROFONDITÀ a zero, PITCH a un quarto. Volt <b>alternati</b>, nero su D, rosso su E", "0,78 V, oppure circa 0,87 V con un tester economico, che sbaglia sull'onda quadra", "Zero: levetta, U2, U14 o U3"),
 ("<b>RV1, intonazione</b>", "PROFONDITÀ a zero, PITCH a metà, accordatore", "<b>424 Hz</b>: un Sol diesis un po' alto (+36 centesimi). Gira RV1 finché ci arrivi", "Fuori corsa: Q1 o C20"),
 ("PITCH", "PROFONDITÀ a zero, da un capo all'altro", "Da circa 60 a circa 3.300 Hz. Agli estremi si sposta di qualche semitono con la temperatura", "Al contrario: pot scambiato"),
 ("VELOCITÀ", "PROFONDITÀ a metà, conta i giri", "Da uno ogni 10 secondi a circa 30 al secondo (±8 %)", "Fermo: U1 o Q3"),
 ("ONDA", "VELOCITÀ bassa, PROFONDITÀ a metà", "Triangolo: sale e scende. Sega: sale e ricade di colpo. Quadra: due note. Seno: come il triangolo, più morbido", "Una sola sbagliata: U5 o U6"),
 ("INVERTI", "Onda a sega, premi", "La sega scende e risale di colpo", "Nessun effetto: J6 o U7"),
 ("RIPARTI", "VELOCITÀ bassa, premi più volte", "L'onda torna subito all'inizio. Tenerlo premuto non la blocca", "J7 e J6 scambiati"),
 ("PROFONDITÀ", "Dal minimo al massimo", "Da nota ferma a 2 ottave sopra e 2 sotto", "U7"),
 ("LED", "TRIGGER su, poi al centro", "Segue l'onda, solo a trigger acceso", "Sempre spento: verso del LED o fili 5 e 6 di J2"),
 ("TRIGGER al centro", "Ascolta", "Silenzio", "Si sente ancora: levetta"),
]) + """<h2>5. Le quattro viti dell'eco, in quest'ordine</h2><ol>
<li>""" + o + """ <b>RV3, fischio del clock.</b> TRIGGER al centro, FEEDBACK a zero, VOLUME ECO e RIPETIZIONI al massimo. Si sente un fischio attorno a 5 kHz: gira RV3 fino al punto più basso. Un resto di fischio è previsto, il livello non lo sappiamo.</li>
<li>""" + o + """ <b>RV5, livello dell'eco.</b> TRIGGER in su, VOLUME al massimo, PITCH a un quarto, PROFONDITÀ, RIPETIZIONI e FEEDBACK a zero. Volt alternati, nero su D. Leggi E, sposta il rosso su F e gira RV5 finché leggi <b>lo stesso numero</b>. La vite copre la differenza prevista fra un chip e l'altro (±4 dB).</li>
<li>""" + o + """ <b>RV2, pulizia dell'eco.</b> Parti da 2,5 V. Stessi comandi, VOLUME ECO al massimo: gira poco, di qua e di là, e resta dove l'eco è meno sporca. Poi ricontrolla RV5.</li>
<li>""" + o + """ <b>RV4, tempo massimo.</b> RIPETIZIONI al massimo, un colpo breve di TRIGGER, registralo in Live e misura fra colpo ed eco: circa 405 ms. RV4 sposta solo 14 ms. Fra 330 e 480 ms (stima) è il pot, non un guasto.</li></ol>
<div class="pg"></div><h2>6. Prova finale</h2>""" + tab([
 ("FEEDBACK a metà", "Un colpo breve", "L'eco si spegne in poco più di un secondo", "Non si spegne: RV5 troppo alto"),
 ("FEEDBACK al massimo", "Un colpo breve", "L'eco si tiene da sola senza crescere all'infinito", "Si spegne: RV5 troppo basso"),
 ("Tutto al massimo", "TRIGGER tenuto un secondo, le quattro onde", "Forte e saturo, senza buchi. Margine simulato sulla FLETCHER: 3,4 dB", "Segna quale manopola lo provoca"),
 ("Mezz'ora accesa", "Rimisura A, B e C. Sfiora U10 e U11. Rileggi la nota a metà PITCH", "Stessi numeri. La nota a metà si sposta di pochi Hz", "Scotta: spegni e rimisura la corrente"),
], ("", "Prova", "Come", "Cosa deve succedere", "Se non torna")) + """
<p style="margin-top:2.5mm"><b>Segna qui:</b> corrente senza chip ______ mA · coi chip ______ mA · A ______ B ______ C ______ D ______ N ______ · nota a metà ______ Hz · E ______ F ______ · eco massima ______ ms · data ____________</p>
<p><small>Fonti: nota, velocità, onde, temperatura e primo giro, sim/molly/RISULTATI-molly.md e docs/fase4/molly.md §4. Dal TRIGGER in poi il circuito è quello della FLETCHER: valgono i numeri del suo foglio. Correnti: conto della FLETCHER (RISULTATI-lickshot-v02 §6) più quattro op-amp doppi, due TLC555 e il LED: stima. ±8 % di VELOCITÀ: differenza fra i due transistor di Q3 (pcb/molly/NOTE.md).</small></p>"""
stampa("molly", "MOLLY MILLIONS, foglio di collaudo", H)
