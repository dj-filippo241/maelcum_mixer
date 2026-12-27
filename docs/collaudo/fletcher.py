#!/usr/bin/env python3
"""Foglio di collaudo della FLETCHER (todo 714): docs/collaudo/fletcher.html e .pdf, due facciate A4.
Uso: python3 docs/collaudo/fletcher.py     I punti di misura vengono da pcb/lickshot/lickshot.kicad_pcb: se una rete cambia, lo script si ferma.
Numeri: sim/lickshot/RISULTATI-scheda.md, RISULTATI-lickshot-v02.md, proto-max/coefficienti/lickshot.py. Quelli segnati «stima» sono deduzioni."""
import math, os, subprocess, sys
Q = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(Q, "..", "..")
sys.path[:0] = [os.path.join(R, "pcb", "tools"), os.path.join(R, "proto-max", "coefficienti")]
from sexpr import parse
import lickshot as M
PAD, POT = {}, {}
for e in parse(open(os.path.join(R, "pcb", "lickshot", "lickshot.kicad_pcb")).read()):
    if not (isinstance(e, list) and e[0] == "footprint"): continue
    L = [x for x in e if isinstance(x, list)]; ref = next(x[2] for x in L if x[0] == "property" and x[1] == "Reference")
    at = [float(z) for z in next(x for x in L if x[0] == "at")[1:]] + [0.]; r = math.radians(at[2])
    for p in L:
        if p[0] != "pad" or p[1] == "": continue
        q = {z[0]: z[1:] for z in p if isinstance(z, list)}
        if "net" in q:
            x, y = float(q["at"][0]), float(q["at"][1])
            PAD[ref + "." + p[1]] = (at[0] + x * math.cos(r) + y * math.sin(r) - 50, at[1] - x * math.sin(r) + y * math.cos(r) - 50, q["net"][-1], p[2])
# sigla: (piedino, rete attesa, nome)
P = {"M": ("J1.4", "AGND", "massa"), "A": ("D1.1", "VIN", "12 V dopo il diodo"), "B": ("U10.1", "+9V", "9 V"), "C": ("U11.1", "+5V", "5 V"),
     "D": ("RV8.1", "VMID", "metà alimentazione"), "E": ("RV8.2", "VOLW", "colpo dopo VOLUME"), "F": ("RV11.3", "POST", "eco dopo la taratura"),
     "G": ("RV1.2", "BIAS1", "punto di lavoro dell'eco"), "H": ("U20.14", "VGGA", "tensione VGG del chip dell'eco"),
     "K": ("U20.9", "CP1A", "clock, fase 1"), "L": ("U20.2", "CP2A", "clock, fase 2")}
for s, (p, n, _) in P.items():
    assert PAD[p][2] == n and PAD[p][3] == "thru_hole", (s, p, PAD[p])
for p, n in (("J1.1", "RAW12"), ("J4.1", "RAW12"), ("J4.2", "SW12"), ("J3.1", "JOUT"), ("J3.3", "AGND"), ("J2.1", "COLPO"), ("J2.2", "FIREOUT")): assert PAD[p][2] == n, p
assert not [p for p, v in PAD.items() if v[2] == "RAW12" and p not in ("J1.1", "J4.1")]      # con J4 staccato i 12 V non toccano altro
fmin, fmax = M.f0(0), M.f0(100); lmin, lmax = 1 / M.periodo_lfo(0), 1 / M.periodo_lfo(100)
def mappa():
    s = ['<svg viewBox="-6 -4 292 108"><path class="b" d="M0 0H280V95H%gV73H%gV95H0Z"/>' % (168, 150)]
    def box(a, b, t, m=3):
        x = sorted((PAD[a][0], PAD[b][0])); y = sorted((PAD[a][1], PAD[b][1]))
        s.append('<rect class="c" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (x[0] - m, y[0] - m, x[1] - x[0] + 2 * m, y[1] - y[0] + 2 * m))
        if t: s.append('<text class="n" x="%.1f" y="%.1f">%s</text>' % ((x[0] + x[1]) / 2, y[0] - m - 1.2, t))
    box("J1.1", "J1.4", ""); s.append('<text class="n" x="262" y="16">J1 · 12 V (+ a sinistra)</text>')
    box("J3.1", "J3.3", ""); s.append('<text class="n" x="222" y="8">J3 · uscita</text>')
    box("J4.1", "J4.2", ""); s.append('<text class="n" x="13" y="41">J4 · accensione</text>')
    box("J2.1", "J2.2", "J2 · FIRE"); box("U20.1", "U20.8", ""); box("U22.1", "U22.5", "")
    s.append('<text class="n" x="229" y="31.5">U20</text><text class="n" x="226" y="55.5">U22</text>')
    for r_, t, dx, dy in (("RV1.2", "RV1", -9, 1), ("RV2.2", "RV2", -9, 1), ("RV3.2", "RV3", 9, 1), ("RV4.2", "RV4", -10, 1)):
        x, y = PAD[r_][:2]; s.append('<rect class="t" x="%.1f" y="%.1f" width="9" height="5"/><text class="n" x="%.1f" y="%.1f">%s</text>' % (x - 4.5, y - 2.5, x + dx, y + dy, t))
    for r_, t in (("RV5", "ALTEZZA"), ("RV6", "VELOCITÀ"), ("RV7", "PROFONDITÀ"), ("RV8", "VOLUME"), ("RV9", "TEMPO"), ("RV10", "RIPETIZ."), ("RV11", "LIV. ECO")):
        s.append('<text class="n" x="%.1f" y="102">%s</text>' % (PAD[r_ + ".2"][0], t))
    lato = {"D": (-6, -4), "E": (0, -7), "F": (0, -7), "G": (6, -4), "H": (6, -4), "K": (7, 1), "L": (-7, 1), "M": (7, 0), "A": (7, -3), "B": (-4, 6), "C": (-7, 0)}
    for k, (p, _, _) in P.items():
        x, y = PAD[p][:2]; dx, dy = lato[k]
        s.append('<line class="l" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/><circle class="p" cx="%.1f" cy="%.1f" r="1.1"/><circle class="k" cx="%.1f" cy="%.1f" r="3"/><text class="s" x="%.1f" y="%.1f">%s</text>' % (x, y, x + dx, y + dy, x, y, x + dx, y + dy, x + dx, y + dy + 1.4, k))
    return "".join(s) + "</svg>"
def tab(righe, testa=("", "Che cosa misuri", "Dove metti i puntali", "Numero giusto", "Se non torna")):
    return "<table><tr>" + "".join("<th>%s</th>" % x for x in testa) + "</tr>" + "".join("<tr>" + "".join("<td>%s</td>" % x for x in r) + "</tr>" for r in righe) + "</table>"
o = "<i class=q></i>"
H = """<!doctype html><html lang="it"><meta charset="utf-8"><title>Collaudo della FLETCHER</title><style>
@page{size:A4;margin:10mm 11mm}*{box-sizing:border-box}body{font:9pt/1.3 Helvetica,Arial,sans-serif;color:#111;margin:0 auto;max-width:188mm}
h1{font-size:16pt;margin:0 0 1mm}h2{font-size:10.5pt;margin:3mm 0 1mm;border-top:1.2pt solid #111;padding-top:1.2mm}p{margin:0 0 1.2mm}
table{width:100%;border-collapse:collapse;font-size:8.4pt}td,th{border-bottom:.5pt solid #999;padding:.9mm 1.2mm;text-align:left;vertical-align:top}th{font-size:7.6pt}
td:first-child{width:6mm}.q{display:inline-block;width:3.4mm;height:3.4mm;border:.8pt solid #111}.stop{border:1.4pt solid #111;padding:1.6mm 2mm;margin:1.5mm 0}
svg{width:100%;display:block}.b{fill:#f4f4f4;stroke:#111;stroke-width:.6}.c,.t{fill:#fff;stroke:#555;stroke-width:.4}.t{fill:#ddd}.n{font-size:3.3px;text-anchor:middle}
.p{fill:#111}.k{fill:#111}.s{font-size:4px;font-weight:bold;fill:#fff;text-anchor:middle}.l{stroke:#111;stroke-width:.4}.pg{break-before:page}ol{margin:0;padding-left:5mm}li{margin-bottom:.8mm}small{font-size:7.6pt}
</style><h1>FLETCHER, foglio di collaudo</h1>
<p>Scheda v0.3. Serve un tester. Segui l'ordine e fermati alla prima riga che non torna. <b>Nessuna scheda è stata ancora provata:</b> i numeri vengono da simulazioni e calcoli. «Stima» vuol dire che il margine è una deduzione.</p>
""" + mappa() + """
<p><small>Scheda vista dall'alto, manopole verso di te. Puntini neri = piedini da toccare: """ + ", ".join("<b>%s</b> %s (%s)" % (k, n, p.replace(".", " piedino ")) for k, (p, _, n) in P.items()) + """. RV1-RV4 = le viti di taratura.</small></p>
<div class="stop"><b>Fermati e stacca la spina</b> se la corrente supera 100 mA, se un pezzo scotta o se senti odore. Prima di toccare i puntali in volt, controlla che il filo rosso del tester <b>non sia nella presa degli ampere</b>: farebbe un corto.</div>
<h2>1. Spento, zoccoli U20 e U22 vuoti, manopole e LED già saldati</h2>""" + tab([
 (o, "Spina dell'alimentatore", "Alimentatore nella presa, spina J1 <b>staccata dalla scheda</b>: rosso sul posto 1, nero sul posto 4", "+12 V (11,4-12,6)", "Segno meno: i fili sono scambiati. Non infilare J1"),
 (o, "Corto sui 12 V", "Alimentatore staccato, J4 staccato: ohm fra i due capi di J1", "Circuito aperto (OL)", "Saldature di J1 e J4"),
 (o, "Corto sui 9 V", "Ohm, rosso su B, nero su M. Aspetta che il numero si fermi", "Fra 1 e 20 kΩ (stima)", "Sotto 100 Ω c'è un corto: non accendere"),
 (o, "Corto sui 5 V", "Ohm, rosso su C, nero su M", "Fra 0,5 e 10 kΩ (stima)", "Sotto 100 Ω c'è un corto: non accendere"),
 (o, "Uscita", "Ohm fra i capi di J3, cavo del jack staccato", "100 kΩ", "Zero: corto in J3"),
 (o, "Levetta FIRE", "Ohm fra i due fili della spina di J2, staccata", "Su 0 Ω, centro aperto, giù 0 Ω", "Contatti da mettere in parallelo"),
]) + """<h2>2. Prima accensione, zoccoli ancora vuoti</h2>
<p>Stacca la spina J4. Metti il tester in <b>ampere, presa da 10 A</b>, e appoggia i puntali sui due piedini di J4: è il tester a chiudere il circuito e ad accendere la scheda.</p>""" + tab([
 (o, "Corrente", "Fra i due piedini di J4", "Fino a 33 mA: 0,03 sul display", "Oltre 0,10: stacca subito"),
 (o, "12 V dopo il diodo", "Ricollega J4 e la levetta di accensione. <b>Volt continui, filo rosso nella presa dei volt.</b> Nero su M, rosso su A", "11,65 V (11,0-12,3)", "Zero: levetta, J4 o verso di D1"),
 (o, "9 V", "Rosso su B", "9 V (8,6-9,4)", "Regolatore U10, o un corto dopo"),
 (o, "5 V", "Rosso su C", "5 V (4,75-5,25)", "Regolatore U11, o un corto dopo"),
 (o, "Metà alimentazione", "Rosso su D", "Metà del valore letto su B: 4,5 V", "Op-amp U3 o il suo partitore"),
 (o, "Punto di lavoro dell'eco", "Rosso su G, gira la vite RV1", "Va da 0 a 5 V: <b>lasciala a 2,5 V</b>", "RV1 saldato male"),
]) + """<div class="pg"></div><h2>3. Chip dell'eco</h2>
<p>Spegni e aspetta che A scenda sotto 0,5 V. Tocca un metallo a terra, poi infila U22 (il clock) e U20 (l'eco). La tacca, cioè il lato del piedino 1, va verso il retro della macchina. U20 ha solo 8 piedini: usa i fori 1, 2, 6, 7, 8, 9, 13 e 14 dello zoccolo.</p>""" + tab([
 (o, "Corrente", "Come al punto 2", "Fino a 60 mA in tutto", "Chip al contrario: stacca subito"),
 (o, "5 V", "Nero su M, rosso su C", "Ancora 4,75-5,25 V", "Chip al contrario o guasto"),
 (o, "VGG", "Rosso su H", "4,67 V", "Zero o 5 V: U22"),
 (o, "Clock", "Rosso su K, poi su L, volt continui", "Circa 2,5 V tutti e due (stima)", "0 o 5 V fissi: U22 non oscilla"),
]) + """<h2>4. Il colpo, senza eco</h2>
<p>Collega l'uscita a un canale col volume <b>basso</b>. Accendi la FLETCHER col canale chiuso: all'accensione fa un colpo sordo. Poi LIVELLO ECO e RIPETIZIONI a zero, VOLUME al massimo, FIRE in su.</p>""" + tab([
 (o, "Livello del colpo", "PROFONDITÀ a zero, ALTEZZA a un quarto. Volt <b>alternati</b>, nero su D, rosso su E", "0,78 V, oppure circa 0,87 V con un tester economico, che sbaglia sull'onda quadra", "Zero: FIRE, U4 o U2"),
 (o, "ALTEZZA", "PROFONDITÀ a zero, a orecchio o con un accordatore", "Da %.0f a %.0f Hz, ±30 %% da un chip all'altro" % (fmin, fmax), "Al contrario: pot scambiato"),
 (o, "VELOCITÀ", "PROFONDITÀ al massimo, conta i colpi", "Da %.0f a 28-%.0f colpi al secondo" % (lmin, lmax), "Fermo: U1 o C10"),
 (o, "PROFONDITÀ", "Dal minimo al massimo", "Da tono fermo a circa 4 ottave", "U3 o U4"),
 (o, "LED", "FIRE su, poi al centro", "Lampeggia solo con FIRE chiuso", "Sempre spento: verso del LED"),
 (o, "FIRE al centro", "Ascolta", "Silenzio", "Si sente ancora: levetta"),
]) + """<h2>5. Le quattro viti, in quest'ordine</h2><ol>
<li>""" + o + """ <b>RV2, fischio del clock.</b> FIRE al centro, RIPETIZIONI a zero, LIVELLO ECO e TEMPO al massimo. Si sente un fischio attorno a 5 kHz: gira RV2 fino al punto più basso. Un resto di fischio è previsto, il livello non lo sappiamo.</li>
<li>""" + o + """ <b>RV4, livello dell'eco.</b> FIRE in su, VOLUME al massimo, ALTEZZA a un quarto, PROFONDITÀ, TEMPO e RIPETIZIONI a zero. Volt alternati, nero su D. Leggi E, sposta il rosso su F e gira RV4 finché leggi <b>lo stesso numero</b>. La vite copre tutta la differenza prevista fra un chip e l'altro (±4 dB).</li>
<li>""" + o + """ <b>RV1, pulizia dell'eco.</b> Parti da 2,5 V. Stessi comandi, LIVELLO ECO al massimo: gira poco, di qua e di là, e resta dove l'eco è meno sporca. Poi ricontrolla RV4.</li>
<li>""" + o + """ <b>RV3, tempo massimo.</b> TEMPO al massimo, un colpo breve, registralo in Live e misura fra colpo ed eco: circa 405 ms. RV3 sposta solo 14 ms. Fra 330 e 480 ms (stima) è il pot, non un guasto.</li></ol>
<h2>6. Prova finale</h2>""" + tab([
 (o, "RIPETIZIONI a metà", "Un colpo breve", "L'eco si spegne in poco più di un secondo", "Non si spegne: RV4 troppo alto"),
 (o, "RIPETIZIONI al massimo", "Un colpo breve", "L'eco si tiene da sola senza crescere all'infinito", "Si spegne: RV4 troppo basso"),
 (o, "Tutto al massimo", "FIRE tenuto un secondo", "Forte e saturo, senza buchi. Margine simulato: 3,4 dB", "Segna quale manopola lo provoca"),
 (o, "Mezz'ora accesa", "Rimisura A, B e C. Sfiora U10 e U11", "Stessi numeri. U11 tiepido, circa 30 gradi sopra la stanza (stima)", "Scotta: spegni e rimisura la corrente"),
], ("", "Prova", "Come", "Cosa deve succedere", "Se non torna")) + """
<p style="margin-top:2.5mm"><b>Segna qui:</b> corrente senza chip ______ mA · coi chip ______ mA · A ______ B ______ C ______ D ______ · E ______ F ______ · eco massima ______ ms · data ____________</p>
<p><small>Fonti: correnti e 12 V, RISULTATI-lickshot-v02 §6. Colpo, taratura e margini, RISULTATI-scheda §2, §5 e §7. LED, §8. Altezza e velocità, lickshot.py; 28-30 colpi e i 14 ms di RV3, pcb/lickshot/NOTE.md. VGG = 14/15 di 5 V, datasheet del V3205D. Tolleranza dei regolatori (±5 %): da rileggere sul datasheet del pezzo montato.</small></p></html>"""
f = os.path.join(Q, "fletcher.html"); open(f, "w").write(H)
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--mute-audio", "--no-pdf-header-footer", "--user-data-dir=" + os.environ.get("TMPDIR", "/tmp") + "/chrome-collaudo", "--print-to-pdf=" + f[:-4] + "pdf", "file://" + os.path.abspath(f)], check=True, capture_output=True, timeout=90)
print(f[:-4] + "pdf", "%.0f-%.0f Hz, %.1f-%.1f colpi/s" % (fmin, fmax, lmin, lmax))
