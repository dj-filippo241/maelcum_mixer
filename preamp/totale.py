#!/usr/bin/env python3
"""Disegna preamp/totale.svg: tutte le schede del PREAMP coi cavi, viste dall'alto. Non in scala.   Uso: python3 preamp/totale.py"""
import os
G, V, D, N, A, O, P = "#f6dfa4", "#cfe3c4", "#eef1ec", "#222", "#2f7d4f", "#d0701a", "#7a4fa3"
o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1370" font-family="Helvetica,Arial,sans-serif"><defs>']
for k, c in (("n", N), ("a", A), ("o", O), ("p", P)): o.append(f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>')
o.append('</defs><rect width="1200" height="1370" fill="#fff"/>')
def t(x, y, s, sz=15, w=400, c="#222", a="start"): o.append(f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{w}" fill="{c}" text-anchor="{a}">{s}</text>')
def ln(d, k="n", dash="", m=True, w=2.2): o.append(f'<path d="{d}" fill="none" stroke="{dict(n=N,a=A,o=O,p=P)[k]}" stroke-width="{w}" {"stroke-dasharray=%s" % chr(34)+dash+chr(34) if dash else ""} {"marker-end=%surl(#%s)%s" % (chr(34),k,chr(34)) if m else ""}/>')
X, Y, W, H = [55, 340, 625, 910], [170, 420, 670, 920], 225, 170
def sch(c, r, nome, righe, col):
    x, y = X[c], Y[r]
    o.append(f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="6" fill="{col}" stroke="{N}" stroke-width="1.6"/>'); t(x + W/2, y + 30, nome, 19, 700, a="middle")
    for i, s in enumerate(righe): t(x + W/2, y + 58 + 22*i, s, 15, c="#333", a="middle")
t(40, 36, "Preamp mono: tutte le schede e i cavi", 24, 700); t(40, 60, "Vista dall'alto, non in scala. Ogni scheda è al massimo 100 x 100 mm.", 15, c="#444")
o.append('<rect x="28" y="112" width="1144" height="1020" rx="8" fill="none" stroke="#222" stroke-width="3"/>')
t(1160, 100, "RETRO", 15, 700, a="end")
sch(0, 0, "IO", ["ingresso e uscita XLR", "volume INGRESSO", "silenzio all'accensione"], V)
for i, (c, r, f, n) in enumerate(((1, 0, "40 - 120 Hz", "SUB"), (2, 0, "120 - 500 Hz", "KICK"), (3, 0, "500 - 2.700 Hz", "MID"), (3, 1, "2,7 - 10 kHz", "HIGH"))):
    sch(c, r, f"TAGLIO {i+1}", [f, f"kill {n}"] + (["porta l'orologio"] if i == 3 else []), V)
sch(2, 1, "KILL", ["comanda i 5 kill", "kill SUPER e somma finale", "filtro a 60 kHz"], V)
for i, (c, r) in enumerate(((1, 1), (0, 1), (0, 2), (1, 2), (2, 2))): sch(c, r, f"CELLA EQ {i+1}", [("SUB", "KICK", "MID", "HIGH", "SUPER")[i], "GAIN, POSITION, WIDTH"] , V)
sch(3, 2, "GROWL", ["filtro a 60 kHz", "saturazione bassi e medi"], V); sch(3, 3, "NASTRO", ["saturazione a nastro", "guadagno finale"], V)
sch(0, 3, "ALIM", ["da 2 x 17,5 V~ a ±17 V", "per tutte le schede"], V); sch(1, 3, "LED", ["LED delle 5 bande", "meter d'uscita"], V)
# retro
for x, s in ((95, "IN"), (155, "OUT"), (215, "2 x 17,5 V~")): t(x, 88, s, 15, 700, a="middle")
ln("M95 94V168"); ln("M155 168V96"); ln("M215 94V150H44V1005H53")
# catena audio
ln(f"M{X[0]+W} 250H{X[1]-2}")
for c in (1, 2): ln(f"M{X[c]+W} 225H{X[c+1]-2}"); ln(f"M{X[c]+W} 275H{X[c+1]-2}", "a")
ln("M985 340V418"); ln("M1060 340V418", "a")
ln("M910 475H852"); ln("M910 525H852", "a")
ln("M625 505H567"); ln("M340 505H282"); ln("M167 590V668"); ln("M280 755H338"); ln("M565 755H623"); ln("M850 755H908")
ln("M1022 840V918"); ln("M1135 1005H1156V140H262V168"); ln("M910 1020H567", "p", "2 4"); ln("M610 590V980H567", "p", "2 4")
# orologio: dorsale fra le file, dal TAGLIO 4
ln("M930 420V368H317V632H710", "o", "7 5", False)
for x in (400, 685, 930): ln(f"M{x} 368V342", "o", "7 5")
for x in (400, 200): ln(f"M317 {400 if x==200 else 368}H{x}V418" if x == 200 else "M400 368V418", "o", "7 5")
ln("M317 632H230V668", "o", "7 5"); ln("M420 632V668", "o", "7 5"); ln("M710 632V668", "o", "7 5")
# kill e prelievi per i LED
ln("M760 420V392H1110", "p", "2 4", False); ln("M480 392H760", "p", "2 4", False)
for x in (480, 800, 1110): ln(f"M{x} 392V342", "p", "2 4")
ln("M1110 392V418", "p", "2 4")
# comandi
o.append('<rect x="28" y="1155" width="1144" height="88" rx="6" fill="#f4f4f4" stroke="#222" stroke-width="2"/>')
t(45, 1180, "FRONTALE: 22 manopole e 5 levette. La disposizione la decide Filippo.", 16, 700)
t(45, 1204, "INGRESSO (1) · TAGLI (4) · GAIN (5) · POSITION (5) · WIDTH (5) · GROWL (1) · NASTRO (1) · KILL (5 levette) · LED delle vie e meter", 15)
t(45, 1228, "Ogni comando arriva con un cavetto alla sua scheda. LED e meter stanno sul frontale, coi fili fino alla scheda LED.", 15, c="#444")
# legenda
for x, k, d, s in ((45, "n", "", "audio"), (185, "a", "", "somma delle bande già passate"), (490, "o", "7 5", "orologio a 250 kHz"), (720, "p", "2 4", "comando dei kill e livelli per i LED")): ln(f"M{x} 1273H{x+38}", k, d); t(x + 48, 1278, s)
for x, c, s in ((45, V, "disegnata, passa i controlli"), (330, G, "circuito pronto, scheda da fare"), (800, D, "da progettare")): o.append(f'<rect x="{x}" y="1300" width="26" height="18" fill="{c}" stroke="#222"/>'); t(x + 36, 1315, s)
t(45, 1348, "ALIM dà ±17 V e massa a tutte le schede: questi cavi non sono disegnati.", 15, c="#444")
o.append("</svg>"); open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "totale.svg"), "w").write("\n".join(o)); print("totale.svg")
