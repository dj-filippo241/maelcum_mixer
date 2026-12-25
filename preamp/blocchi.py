#!/usr/bin/env python3
"""Disegna preamp/blocchi.svg, lo schema a blocchi.   Uso: python3 preamp/blocchi.py"""
import os
o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 600" font-family="Helvetica,Arial,sans-serif">',
 '<defs><marker id="f" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#222"/></marker></defs><rect width="1200" height="610" fill="#fff"/>']
def box(x, y, w, h, t, righe, c="#eef1ec"):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{c}" stroke="#222" stroke-width="1.5"/><text x="{x+w/2}" y="{y+26}" text-anchor="middle" font-size="18" font-weight="700">{t}</text>')
    for i, r in enumerate(righe): o.append(f'<text x="{x+w/2}" y="{y+50+20*i}" text-anchor="middle" font-size="15" fill="#333">{r}</text>')
def fr(d, tr=""): o.append(f'<path d="{d}" fill="none" stroke="#222" stroke-width="2" {tr} marker-end="url(#f)"/>')
T = 'stroke-dasharray="6 5"'
o.append('<text x="30" y="38" font-size="22" font-weight="700">Preamp mono: il percorso del suono</text>')
G, A, B = "#f6dfa4", "#eef1ec", "#dde7f3"
box(30, 80, 200, 130, "Ingresso", ["XLR bilanciato", "filtro anti-radio", "INGRESSO (volume)"])
box(290, 80, 250, 130, "Tagli", ["5 bande, 24 dB/ottava", "4 manopole continue", "22 interruttori a 250 kHz"], G)
box(600, 80, 250, 130, "Kill e somma", ["5 levette ON-OFF-(ON)", "taglio sullo zero", "la somma torna piatta"])
box(910, 80, 250, 130, "Filtro a 60 kHz", ["toglie i residui", "della commutazione"], G)
box(910, 290, 250, 130, "EQ creativo", ["5 celle: GAIN, POSITION, WIDTH", "stessi interruttori dei tagli"], G)
box(600, 290, 250, 130, "GROWL e NASTRO", ["prima: secondo filtro a 60 kHz", "colore e saturazione", "medi del GROWL fissi +3"])
box(290, 290, 250, 130, "Livello e LED", ["LED: bande, prima dei kill", "meter: uscita"])
box(30, 290, 200, 130, "Uscita", ["XLR bilanciato", "silenzio all'avvio", "verso il VENU360"])
fr("M230 145H288"); fr("M540 145H598"); fr("M850 145H908"); fr("M1035 210V288"); fr("M910 355H852"); fr("M600 355H542"); fr("M290 355H232")
box(290, 490, 250, 90, "Orologio", ["un triangolo, 9 comparatori:", "4 per i tagli, 5 per l'EQ"], G); box(600, 490, 560, 90, "Alimentazione", ["alimentatore a spina 2 x 17,5 V alternata, poi ±17 V; sulle schede ±4,5 V e +5 V"], B)
fr("M290 535H260V230H330V212", T); fr("M540 535H570V455H1035V422", T)
o.append('<text x="30" y="540" font-size="13" fill="#333">In giallo: circuiti nuovi a interruttori.</text><text x="30" y="562" font-size="13" fill="#333">Tutto disegnato e simulato, niente provato.</text></svg>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "blocchi.svg"), "w").write("\n".join(o)); print("blocchi.svg")
