#!/usr/bin/env python3
"""Foglio di collaudo di AEROL, il preamp (todo 734): aerol.html e .pdf.   Uso: python3 docs/collaudo/aerol.py
Punti di misura dalle schede in preamp/pcb/, correnti da preamp/pcb/alim/conti.py: se una rete cambia, lo script si ferma.
Numeri: preamp/pcb/*/NOTE.md, preamp/pcb/nastro/RISULTATI.md. «Stima» = deduzione."""
import contextlib, io      # sulle schede le reti si chiamano ancora +18V e -18V, ma portano 17 V
from comune import *
B = {n: piedini("preamp/pcb/%s/%s.kicad_pcb" % (n, n)) for n in ("alim", "io", "taglio", "kill", "cella-eq", "growl", "nastro", "led")}
A = B["alim"]
P = {"M": ("J2.2", "AGND", "massa"), "A": ("C1.1", "RAW+", "ramo positivo prima della resistenza R92"), "B": ("U1.3", "RIN+", "ramo positivo dopo R92"), "C": ("J2.1", "+18V", "uscita +17 V"),
     "D": ("C3.2", "RAW-", "ramo negativo prima della resistenza R93"), "E": ("U2.2", "RIN-", "ramo negativo dopo R93"), "F": ("J2.5", "-18V", "uscita -17 V"), "G": ("J1.2", "PGND", "massa dei condensatori")}
controlla(A, [v[:2] for v in P.values()] + [("J1.1", "AC1"), ("J1.4", "AC2")])
for s, l in {"io": (("J2.1", "XH"), ("J2.2", "XC"), ("J2.3", "CHASSIS"), ("J3.1", "YH"), ("J3.2", "YC"), ("J5.1", "SEND"), ("J6.1", "RET")), "taglio": (("TP1.1", "GATES"), ("TP2.1", "TRI"), ("TP5.1", "AGND"), ("J6.1", "KILL_N")), "kill": (("J4.1", "OUT"), ("J2.1", "HP_IN"), ("J2.3", "SUM_IN"), ("J6.5", "KSW5")),
             "cella-eq": (("J2.1", "IN"), ("J2.3", "OUT"), ("TP5.1", "AGND")), "growl": (("J2.1", "IN"), ("J6.1", "OUT")), "nastro": (("J2.1", "DY1"), ("J6.1", "OUT"), ("TP5.1", "AGND"))}.items():
    for p, n in l: assert B[s][p][2] == n, (s, p, B[s][p])
for s in ("taglio", "kill", "cella-eq"): assert B[s]["U8.2"][2] == "+4V5" and B[s]["U9.1"][2] == "-4V5"
assert B["nastro"]["RV1.2"][2] == "LTR" and B["cella-eq"]["RV1.2"][2] == "CT" and B["taglio"]["U7.8"][2] == "+4V5" and B["taglio"]["U7.4"][2] == "AGND"
sys.path[:0] = [os.path.join(R, "preamp", "pcb", "alim")]
with contextlib.redirect_stdout(io.StringIO()): import conti
mV = lambda ma: "%d" % round(ma * conti.RSER)
corr = "".join("<tr><td></td><td>%s</td><td>%s</td><td>%s</td></tr>" % (n + (" (una delle tre)" if n.startswith("TAGLIO 2") else " (una delle cinque)" if n == "CELLA EQ" else ""), mV(p[0]) + " / " + mV(p[1]), mV(m[0]) + " / " + mV(m[1])) for n, q, (p, m) in conti.B if n != "ALIM")
d = {"M": (0, 9), "C": (-9, 0), "F": (0, -9), "A": (-9, -4), "B": (10, 3), "D": (9, -4), "E": (10, 3), "G": (0, 10)}
j = [("J%d.1" % k, "J%d.5" % k, "J%d" % k, 0, 1) for k in range(3, 9)]
M = mappa(A, "M0 0H100V100H0Z", "-3 -3 106 106", {k: (v[0],) + d[k] for k, v in P.items()}, [("J1.1", "J1.4", "", 0, 1), ("J2.1", "J2.5", "", 0, 1)] + j + [("U1.1", "U1.3", "", 0, 1), ("U2.1", "U2.3", "", 0, 1)],
          sotto=[("J1.2", "J1", A["J1.2"][1] - 5), ("U1.2", "U1", A["U1.2"][1] + 6), ("U2.2", "U2", A["U2.2"][1] + 6)], k=.95)
db = lambda x: 10 ** (x / 20)
V = lambda x: ("%.2f" % x).replace(".", ",")
H = """<p>Quindici schede da provare una alla volta. Servono un tester, un computer con la scheda audio e un paio di cavetti. Fermati alla prima riga che non torna. <b>Nessuna scheda è stata ancora provata:</b> i numeri vengono da simulazioni e calcoli. «Stima» vuol dire che il margine è una deduzione.</p>
<div class="stop"><b>Fermati e stacca la spina</b> se un pezzo scotta, se senti odore, se un numero di corrente supera il doppio di quello scritto. Prima di infilare o togliere una spina, <b>spegni e aspetta che A e D siano sotto 1 V</b>: i condensatori grandi restano carichi. Prima di misurare i volt, controlla che il filo rosso del tester non sia nella presa degli ampere.</div>
<h2>1. Alimentatore Yamaha PA-30, da solo</h2>""" + tab([
 ("I tre piedini", "Spina staccata da tutto. Volt <b>alternati</b> fra centro e un lato, poi fra centro e l'altro lato", "Due numeri uguali, fra 17,5 e 22 V (stima: a vuoto non è pubblicato). Fra i due lati il doppio", "Piedini diversi dal previsto: segna quali sono, non collegare"),
 ("Tensione a vuoto", "Lo stesso numero", "Scrivilo: ______ V. I conti usano 21 V", "Sopra 22 V: fermati, si cambiano R92 e R93"),
]) + """<h2>2. Scheda ALIM, spenta e senza altre schede</h2><div class="due"><div>""" + M + """</div><div>
<p><small>Scheda vista da sopra, col nome dei punti da toccare: """ + ", ".join("<b>%s</b> %s (%s)" % (k, n, p.replace(".", " piedino ")) for k, (p, _, n) in P.items()) + """.</small></p>""" + tab([
 ("Isolanti di U1 e U2", "Ohm fra l'aletta e il telaio, tutte e due, <b>cavi staccati</b>", "Circuito aperto", "Foglio o boccola rotti: non accendere"),
 ("Le due masse", "Ohm fra G e M", "Quasi 0 Ω", "R90 e R91 non montate"),
 ("Corto sul +17", "Ohm, rosso su C, nero su M", "Sale e resta sopra 500 Ω (stima)", "Sotto 100 Ω: non accendere"),
 ("Corto sul -17", "Ohm, rosso su M, nero su F", "Sale e resta sopra 500 Ω (stima)", "Sotto 100 Ω: non accendere"),
 ("Interruttore", "Ohm sui due poli", "Si aprono <b>tutti e due</b>", "Con un polo solo mezza alimentazione resta viva"),
]) + """</div></div><h2>3. Scheda ALIM, accesa e senza altre schede</h2>""" + tab([
 ("Condensatori", "Volt continui, nero su M, rosso su A, poi su D", "Circa +28 e -28 V (24-31, stima)", "Uno solo a zero: F1, F2 o J1"),
 ("+17 V", "Rosso su C", "+17 V (16,3-17,7)", "U1, o un corto dopo. Oltre 18: non collegare le schede"),
 ("-17 V", "Rosso su F", "-17 V (16,3-17,7)", "U2. Oltre 18: non collegare le schede"),
 ("Spie", "Guarda D12 e D13", "Verdi tutte e due", "Manca un ramo"),
 ("Ronzio", "Volt alternati fra C e M, poi fra F e M", "Pochi millivolt (stima)", "Condensatori o diodi"),
]) + """<div class="pg"></div><h2>4. Le altre schede, una alla volta</h2>
<p><b>La corrente si legge senza aprire fili:</b> R92 e R93 sono da 1,5 Ω. Volt continui, scala dei millivolt, un puntale su A e uno su B: ogni 1,5 mV sono 1 mA. Lo stesso fra D ed E per il ramo negativo. Con la sola ALIM leggi circa """ + mV(conti.ALIM[0][0]) + """ mV. Segna il numero, spegni, aggiungi una scheda, riaccendi: conta <b>quanto è salito</b>.</p>
<div class="due"><table><tr><th></th><th>Scheda</th><th>A-B, mV<br>tipico / massimo</th><th>D-E, mV<br>tipico / massimo</th></tr>""" + corr + "<tr><td></td><td><b>Tutte insieme, senza musica</b></td><td><b>%s / %s</b></td><td><b>%s / %s</b></td></tr>" % (mV(conti.fermo[0]), mV(conti.fermo[1]), mV(conti.fermo[2]), mV(conti.fermo[3])) + """</table><div>
<p><b>Per ogni scheda, prima di accendere:</b> controlla i valori di <i>montaggio.csv</i> (i quattro TAGLI e le cinque EQ sembrano uguali ma non lo sono) e che la spina J1 abbia +17 sul posto 1 e -17 sul posto 5.</p>
<p><b>Appena accesa:</b> rimisura C e F. Devono restare a 17 V. Se scendono, spegni: la scheda ha un corto.</p>
<p><b>Ordine:</b> IO, TAGLIO 4, TAGLIO 1, 2 e 3, KILL, le cinque EQ, GROWL, NASTRO, LED. Il TAGLIO 4 viene per primo perché fa l'orologio per tutti gli altri.</p>
<p><b>Due schede per uscita</b> della ALIM, da J2 a J8.</p></div></div>""" + tab([
 ("Tensioni locali: 4 TAGLI, 5 EQ, KILL", "Nero su AGND. Rosso sul piedino 2 di U8, poi sul piedino 1 di U9", "+4,44 e -4,44 V (4,2-4,7)", "U8 o U9 di quella scheda"),
 ("Orologio, TAGLIO 4", "Volt continui, nero su TP5, rosso su TP2", "Circa 2,2 V fissi (stima). Con l'oscilloscopio: triangolo da 0,2 a 4,3 V a 250 kHz", "0 o 4,4 V: l'orologio è fermo, R34, R35 e C21"),
 ("Manopola, TAGLIO 4", "Rosso su TP1, gira la manopola", "Sale senza salti da circa 1,2 a 4,2 V; 2,2 V a metà", "Fermo: U7 o i fili di J4"),
 ("Orologio sulle altre", "Collega il filo TRI, rosso su TP2 (TAGLI) o sul posto 1 di J6 (EQ)", "Lo stesso numero del TAGLIO 4", "Un filo TRI a massa ferma tutto"),
 ("Manopole, altri TAGLI ed EQ", "Rosso su TP1, gira FREQ o POSITION", "Sale senza salti girando a destra", "Al contrario: fili 1 e 3 scambiati"),
 ("Relè della IO", "Accendi e ascolta", "Un clic dopo circa 1,5 secondi; un altro appena spegni", "Filo ACS fra ALIM J9 e IO J7"),
]) + """<div class="pg"></div><h2>5. Il suono, tutto collegato</h2>
<p>Manda un tono dal computer all'XLR d'ingresso e misura in volt <b>alternati</b> fra i piedini 2 e 3 degli XLR. Regola il computer finché all'ingresso leggi <b>0,775 V</b>, cioè 0 dBu. Un tester normale è affidabile fino a circa 400 Hz: sopra, registra l'uscita al computer e confronta i livelli. Partenza: INGRESSO a tre quarti, GAIN sullo scatto, GROWL e NASTRO a zero, kill aperti. Casse spente.</p>""" + tab([
 ("INGRESSO a 3/4", "Tono 100 Hz, uscita", "0,77 V, uguale all'ingresso (stima ±0,05: ogni EQ non ancora tarata sposta un po')", "Zero: relè o un cavo. Segui il tono scheda per scheda"),
 ("INGRESSO", "Destra, metà, sinistra", "%s V · %s V · zero" % (V(.775 * db(5.9)), V(.775 * db(-6.1))), "Al contrario: fili di J4 scambiati"),
 ("I cinque kill", "Tutti giù", "Silenzio", "Quale via resta: TAGLIO 1-4 (bande 1-4), KILL (SUPER)"),
 ("Kill uno per uno", "Musica, solo una via aperta", "Si sente solo la sua zona. Lo scatto non fa colpi forti", "Fili di J5 o J6 scambiati fra le bande"),
 ("Tagli", "Musica, gira piano e poi in fretta", "Il confine fra le due vie si sposta, senza gradini. <b>Segna colpi o fruscio</b>: è uno dei dubbi aperti", "—"),
]) + """<h2>6. Le sei viti</h2><ol>
<li>""" + o + """ <b>RV1 di ogni CELLA EQ, il centro.</b> GAIN sullo scatto, POSITION e WIDTH a metà. Tono nella banda: <b>SUB 50 Hz, KICK 180 Hz, MID 600 Hz, HIGH 2 kHz, SUPER 7,7 kHz</b>. Confronta posto 1 e posto 3 di J2, nero su TP5. Gira RV1 finché sono uguali. Per le ultime tre usa la registrazione al computer.</li>
<li>""" + o + """ <b>RV1 della NASTRO, il livello.</b> Tono 120 Hz, nero su TP5, rosso sul posto 1 di J6. NASTRO a zero: porta il livello a <b>0,775 V</b> con INGRESSO. NASTRO al massimo: gira RV1 finché leggi <b>""" + V(.775 * db(5.7)) + """ V</b> (+5,7 dB). Procedura dedotta dalla simulazione: l'ultima parola è l'orecchio.</li></ol>
<table style="margin-top:1.5mm"><tr><th></th><th>Dopo la taratura, GAIN al massimo</th><th>SUB</th><th>KICK</th><th>MID</th><th>HIGH</th><th>SUPER</th></tr><tr><td>""" + o + "</td><td>Quanto sale il tono della banda</td>" + "".join("<td>+%s dB (×%s)</td>" % (x, V(db(x)).rstrip("0").rstrip(",")) for x in (15, 15, 15, 12, 9)) + "</tr><tr><td>" + o + """</td><td>GAIN tutto a sinistra</td><td colspan="5">Il tono della banda quasi sparisce (sotto -50 dB)</td></tr></table>
<h2>7. Effetti e luci</h2>""" + tab([
 ("GROWL al massimo", "Tono 60 Hz a 0,775 V sul posto 1 di J6 della GROWL con la manopola a zero, poi al massimo", "Circa %s V (+8,3 dB), suono ruvido" % V(.775 * db(8.3)), "Pot o ponte J5 sui posti 1-2"),
 ("Ponti della NASTRO", "Guarda PT1 e PT2", "Chiusi <b>tutti e due</b>. Si muovono insieme, a macchina spenta", "Uno solo aperto: suono sbagliato sui bassi"),
 ("LED delle bande", "Tono nella banda, alza piano", "Verde a -18 dBu (0,09 V), giallo a +12 (3 V), rosso a +18 (6 V). Restano accesi anche a kill chiuso: è voluto", "Colori scambiati: fili G e R di J4"),
 ("Meter", "Tono 100 Hz, alza piano", "Dieci LED, uno ogni 3 dB, da -6 a +21 dBu", "Ordine sbagliato: fili di J5"),
]) + """<h2>8. Prova finale</h2>""" + tab([
 ("Fruscio", "Ingresso chiuso, casse accese piano, uguale volume di sempre", "Fruscio basso, niente ronzio", "Ronzio: masse degli XLR al telaio, R90 e R91"),
 ("Spegnimento", "Casse piano, spegni a musica ferma", "Nessun colpo", "Segnalo: è uno dei dubbi aperti"),
 ("Calore", "Un'ora accesa, rack chiuso, musica forte. Termometro sul fianco vicino a U1", "Sotto 70 gradi", "Oltre 70: serve aria nel rack"),
 ("Tensioni a caldo", "Rimisura C e F", "Ancora 17 V", "Se calano a scatti il regolatore si protegge dal caldo"),
], ("", "Prova", "Come", "Cosa deve succedere", "Se non torna")) + """
<p style="margin-top:2.5mm"><b>Segna qui:</b> PA-30 a vuoto ______ V · A ______ D ______ C ______ F ______ · A-B ______ mV · D-E ______ mV · fianco ______ °C · data ____________</p>
<p><small><b>Da fare con un oscilloscopio, non col tester:</b> residuo a 250 kHz sulle uscite dei TAGLI, onda quadra su IO, TAGLI, EQ, GROWL e NASTRO per la stabilità. Fonti: preamp/pcb/*/NOTE.md; correnti da preamp/pcb/alim/conti.py; GROWL e NASTRO da preamp/pcb/nastro/RISULTATI.md. Margine dei 17 V: regolatore ±4 %.</small></p>"""
stampa("aerol", "AEROL, foglio di collaudo", H)
