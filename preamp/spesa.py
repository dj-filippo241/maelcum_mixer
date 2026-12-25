#!/usr/bin/env python3
"""Lista della spesa unica del PREAMP e valori di montaggio per copia.   Uso (Python di KiCad): .../python3 preamp/spesa.py
Legge i pezzi dalle schede vere, con le varianti dei quattro TAGLI e delle cinque CELLE EQ. Esce: lista-spesa.csv, montaggio.csv.
Quantita' senza scorta: la scorta si decide all'ordine."""
import collections, csv, os, re, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(Q, "..", "pcb", "tools"), os.path.join(Q, "pcb")]
NO1 = set("U3 R21 R22 R23 R28 R29 R32 R33 C17 C18 R34 R35".split())   # taglio 1: niente terza compensazione (pcb/taglio/NOTE.md)
def pezzi(n, cambia=None):
    h = os.path.join(Q, "pcb", n); f = os.path.join(h, n + ".py"); s = open(f).read()
    if cambia: assert s.count(cambia[0]) == 1, cambia; s = s.replace(*cambia)
    sys.modules.pop("valori", None); sys.path.insert(0, h); g = {"__name__": "spesa", "__file__": f}
    exec(compile(s, f, "exec"), g); sys.path.pop(0); return [p for p in g["d"].parts if p.fp]
def norma(v):
    m = re.match(r"^(\d+)k(\d+)\b", v); v = f"{m[1]}.{m[2]}k" + v[m.end():] if m else v
    return re.sub(r"^(\d+\.\d*?)0+k", lambda m: m[1].rstrip(".") + "k", v) if "." in v else v
copie = []
for t in (1, 2, 3, 4):
    P = [(p.ref, p.value, p.fp) for p in pezzi("taglio", ("T = 4\n", "T = %d\n" % t))]
    if t != 4: P = [(r, "0 ohm" if r == "C21" else v, f) for r, v, f in P if r not in ({"R34", "R35"} | (NO1 if t == 1 else set()))]
    copie.append(("TAGLIO %d%s" % (t, " (MASTER)" if t == 4 else ""), P))
for b, nome in enumerate("SUB KICK MID HIGH SUPER".split(), 1):
    copie.append(("EQ " + nome, [(p.ref, p.value, p.fp) for p in pezzi("cella-eq", ("valori.righe()[3]", "valori.righe()[%d]" % b))]))
for n in "kill growl nastro io led alim".split(): copie.append((n.upper(), [(p.ref, p.value, p.fp) for p in pezzi(n)]))
tot = collections.defaultdict(collections.Counter)
for c, P in copie:
    for r, v, f in P:
        f = f.split(":")[-1]
        if f.startswith("MountingHole"): continue
        if f.startswith("JST_XH"): v = "JST XH %s vie, dritto + spina e contatti" % re.search(r"1x(\d+)", f)[1].lstrip("0")
        elif f.startswith("PinHeader"): v = "punto di misura, pin 2,54"
        if v in ("100n 1% C0G", "47n 1% C0G"): v = v.replace("1% C0G", "C0G 5%, uguali fra loro dentro ogni scheda: comprarne 25, gruppi col capacimetro")   # all'1 % non si trovano (datasheet.md)
        if f.startswith("Fuseholder_Clip"): v = "clip Littelfuse 111 per fusibile 5x20, 2 per portafusibile"
        tot[(re.sub(r"(_3\.9x.*|_L?P[\d.]+mm.*|_\d{4}Metric)", "", f), norma(v))][c] += 2 if f.startswith("Fuseholder_Clip") else 1
F = [("Pannello", "pot lineare 10k singolo, GAIN con scatto al centro", 5), ("Pannello", "pot lineare 10k singolo (4 TAGLI, 5 POSITION, INGRESSO)", 10), ("Pannello", "pot log 1k singolo, WIDTH", 5),
     ("Pannello", "pot lineare 10k+10k doppio, GROWL e NASTRO", 2), ("Pannello", "levetta ON-OFF-(ON)", 5), ("Pannello", "LED bicolore rosso/verde 3 mm, anodo comune", 5),
     ("Pannello", "LED 3 mm, meter: 1 blu 4 verdi 2 gialli 1 ambra 1 rosso 1 viola", 10), ("Pannello", "manopola 24 mm", 12), ("Pannello", "manopola 15 mm", 10),
     ("Retro", "XLR femmina da pannello", 1), ("Retro", "XLR maschio da pannello", 1), ("Retro", "presa maschio da pannello a 3 poli con ghiera, tipo GX12-3 o GX16-3: misurare la spina del PA-30", 1), ("Retro", "alimentatore Yamaha PA-30, versione EU: 35 V~ con presa centrale, 1,4 A", 1), ("Retro", "interruttore di accensione a DUE poli, uno per ogni 17,5 V~", 1),
     ("Interno", "fusibile T2A 5x20", 2), ("Interno", "kit isolante TO-220: foglio e boccola per vite M3", 2), ("Interno", "barra di alluminio 25 x 8 mm lunga 60, disegno pcb/alim/staffa.svg", 1), ("Interno", "vite M3 x 10 a brugola con rondella, regolatori", 2), ("Interno", "vite M4 x 16 con rondella, barra al fianco", 2), ("Interno", "pasta termica, fra barra e fianco", 1)]
with open(os.path.join(Q, "lista-spesa.csv"), "w", newline="") as h:
    w = csv.writer(h, delimiter=";"); w.writerow(["quantita", "valore", "formato", "dove"])
    for (f, v), c in sorted(tot.items()): w.writerow([sum(c.values()), v, f, ", ".join("%s x%d" % x if x[1] > 1 else x[0] for x in c.items())])
    for a, v, q in F: w.writerow([q, v, a, "fuori dalle schede"])
with open(os.path.join(Q, "montaggio.csv"), "w", newline="") as h:
    w = csv.writer(h, delimiter=";")
    for pre in ("TAGLIO", "EQ"):
        G = [(c, {r: v for r, v, _ in P}) for c, P in copie if c.startswith(pre)]; refs = list(dict.fromkeys(r for _, m in reversed(G) for r in m)); w.writerow(["pezzo"] + [c for c, _ in G])
        for r in refs:
            v = [m.get(r, "NON MONTARE") for _, m in G]
            if len(set(v)) > 1: w.writerow([r] + v)
        w.writerow([])
print("%d righe, %d pezzi sulle schede" % (len(tot) + len(F), sum(sum(c.values()) for c in tot.values())))
