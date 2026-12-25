"""Piano dei cavetti di AEROL: scheda, connettore, fili, lunghezza ricavata dalle posizioni.   Uso (Python di KiCad): .../python3 preamp/frontale/cavetti.py
Posizioni dei comandi da pannello.svg, connettori e nomi dei fili dai .kicad_pcb, posto delle schede da telaio.py. Esce: cavetti.csv, cavetti.md.
Assi: X da sinistra visto da davanti (dentro il telaio), Y = profondita' dal frontale, Z = altezza dal fondo."""
import csv, glob, math, os, sys
import pcbnew
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, Q); import fori as F
W, H, com, FORI, _ = F.leggi(); X0 = (W - F.L_INT) / 2; ZT = (H + F.H_INT) / 2
CODA, SCORTA, PASSO = 80, 1.10, 10      # taglio = percorso ad angolo retto x 1,10 + 80 mm (per ribaltare il frontale e crimpare), in su ai 10 mm
con = {}
for f in glob.glob(os.path.join(Q, "..", "pcb", "*", "*.kicad_pcb")):
    b = pcbnew.LoadBoard(f); n = os.path.basename(f)[:-10]
    for p in b.GetFootprints():
        r = p.GetReference()
        if r.startswith("J"):
            q = sorted((a for a in p.Pads() if a.GetNumber()), key=lambda a: int(a.GetNumber()))
            con[n, r] = (sum(a.GetPosition().x for a in q) / len(q) / 1e6 - 50, sum(a.GetPosition().y for a in q) / len(q) / 1e6 - 50, [a.GetNetname().split("/")[-1] for a in q])
_scr = open(os.path.join(Q, "..", "telaio.py")).read().split("open(os.path.join")[0]     # senza riscrivere telaio.svg
g = {"__file__": "telaio"}; exec(_scr, g); PIANI, ALTO = g["PIANI"], g["ALTO"]; posto = {}
for k, sch in enumerate(PIANI.values()):
    for n, x, y, a, p in sch: posto[n] = (x, y, a, k)
FILE = lambda n: "taglio" if n.startswith("TAGLIO") else "cella-eq" if n.startswith("EQ") else n.lower()
def punto(n, j, specchio=False):
    """scheda girata col lato destro (x = 100) verso il frontale: X = x0 + larghezza - y, Y = y0 + 100 - x; Z in cima alla spina"""
    x, y, a, k = posto[n]; cx, cy, _ = con[FILE(n), j]; X = x + a - cy
    return ((F.L_INT - X if specchio else X), y + 100 - cx, (ALTO + 2 if k else 0) + 8 + 1.6 + 10, k)
DIETRO = {"pot": 10, "pot doppio": 15, "levetta": 13, "LED banda": 8, "LED meter": 8}
PF = {f["nome"]: (f["x"] - X0, DIETRO[f["tipo"]], ZT - f["y"]) for f in FORI}
def via(a, b, z=None):
    """ad angolo retto; z = quota a cui il cavetto passa sopra altre schede"""
    v = abs(a[2] - b[2]) if z is None else abs(a[2] - z) + abs(b[2] - z)
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) + v
tg = lambda p: int(math.ceil((p * SCORTA + CODA) / PASSO - 1e-9) * PASSO)
def quota(n):                           # la fila dietro passa sopra quella davanti
    x, y, a, k = posto[n]; return None if y < 100 else (ALTO + 2 + 8 + 1.6 + 15 + 6 if k else 45)
righe, spec = [], []
def riga(n, j, comando, piedini, fili, percorso, nota=""):
    righe.append([n, j, len(con[FILE(n), j][2]), comando, piedini, fili, round(percorso), tg(percorso), nota])
def comando(n, j, c, mappa, nota=""):
    reti = con[FILE(n), j][2]
    for r in mappa.values(): assert r in reti, (n, j, r, reti)
    p = PF[c]; riga(n, j, c, " · ".join("%s=%s" % i for i in mappa.items()), len(mappa), via(punto(n, j), p, quota(n)), nota)
    spec.append((via(punto(n, j, True), p, quota(n)) - via(punto(n, j), p, quota(n)), n, c))
B = "SUB KICK MID HIGH SUPER".split()
comando("IO", "J4", "INGRESSO", {1: "VB", 2: "VW", 3: "VD"})
for i, t in enumerate(("SUB_KICK", "KICK_MID", "MID_HIGH", "HIGH_SUPER"), 1): comando("TAGLIO %d" % i, "J4", "TAGLIO_" + t, {1: "POT_B", 2: "POT_W", 3: "POT_A"})
for b in B:
    comando("EQ " + b, "J3", "GAIN_" + b, {1: "AGND", 2: "GW", 3: "DQ"}, "J3 poli 1 e 4 = massa: il 4 resta libero o fa da schermo")
    comando("EQ " + b, "J5", "POSITION_" + b, {1: "POT_B", 2: "POT_W", 3: "POT_A"}); comando("EQ " + b, "J4", "WIDTH_" + b, {1: "WB", 2: "WW", 3: "BP"})
comando("GROWL", "J3", "GROWL", {"A1": "AGND", "A2": "DWG", "A3": "DDG", "B1": "GLB", "B2": "GLW", "B3": "GLOW"})
comando("NASTRO", "J4", "NASTRO", {"A1": "AGND", "A2": "DWT", "A3": "DTP", "B1": "LSN", "B2": "LSP"}, "B3 e polo 6 liberi")
def fascio(n, j, nomi, reti, nota=""):  # un connettore, piu' comandi in fila
    a = punto(n, j); z = quota(n)
    for c, r in zip(nomi, reti):
        assert all(x in con[FILE(n), j][2] for x in r); riga(n, j, c, " · ".join(r), len(r), via(a, PF[c], z), nota)
        spec.append((via(punto(n, j, True), PF[c], z) - via(a, PF[c], z), n, c))
    p = min(nomi, key=lambda c: via(a, PF[c], z)); return p, via(a, PF[p], z), math.dist(PF[nomi[0]], PF[nomi[1]])
ponte = lambda s: int(math.ceil((s * 1.1 + 20) / 10) * 10)
p, l, s = fascio("KILL", "J6", ["KILL_" + b for b in B], [["KSW%d" % i] for i in range(1, 6)], "piedini 1 e 3 della levetta uniti")
riga("KILL", "J6", "massa comune delle levette", "AGND", 1, l, "piedino 2: arriva a %s, poi 4 ponti da %d mm fra le levette; il secondo AGND resta libero" % (p, ponte(s)))
p, l, s = fascio("LED", "J4", ["LED_" + b for b in B], [["G%d" % i, "R%d" % i] for i in range(1, 6)], "verde e rosso")
riga("LED", "J4", "comune dei LED di banda", "+5V", 1, l, "anodo comune: arriva a %s, poi 4 ponti da %d mm" % (p, ponte(s)))
p, l, s = fascio("LED", "J5", ["METER_%d" % i for i in range(1, 11)], [["M%d" % i] for i in range(1, 11)])
riga("LED", "J5", "comune del meter", "+5V", 1, l, "anodi: arriva a %s, poi 9 ponti corti (LED ogni %d mm)" % (p, s))
altre = []
def tra(a, ja, b, jb, fili, cosa, nota=""):
    p, q = punto(a, ja), punto(b, jb); d = 0 if p[3] != q[3] else 30       # stesso piano: 15 mm su e 15 giu'
    v = abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2]) + d; altre.append([a, ja, b, jb, fili, cosa, round(v), tg(v), nota])
YR = 350 - 25
def retro(n, j, x, c, fili, cosa, nota): p = punto(n, j); v = abs(p[0] - x) + abs(YR - p[1]) + abs(p[2] - 60); altre.append([n, j, c, "", fili, cosa, round(v), tg(v), nota])
retro("IO", "J2", 30, "XLR IN", 3, "piedini 2 / 3 / 1", "posto sul retro IPOTIZZATO, x 30"); retro("IO", "J3", 80, "XLR OUT", 3, "piedini 2 / 3 / 1", "posto sul retro IPOTIZZATO, x 80")
retro("ALIM", "J1", 385, "presa PA-30", 4, "AC1, 2 PGND, AC2", "posto sul retro IPOTIZZATO, x 385; AC1 e AC2 passano per l'interruttore a due poli")
tra("IO", "J5", "TAGLIO 1", "J2", 2, "SEND + massa -> IN")
for i in (1, 2, 3): tra("TAGLIO %d" % i, "J3", "TAGLIO %d" % (i + 1), "J2", 4, "HP_OUT -> IN, SUM_OUT -> SUM_IN, 2 masse")
tra("TAGLIO 4", "J3", "KILL", "J2", 4, "HP_OUT -> HP_IN, SUM_OUT -> SUM_IN, 2 masse")
for i in range(1, 5): tra("TAGLIO %d" % i, "J3", "KILL", "J3", 1 + (i < 3), "BAND -> BAND%d%s" % (i, " + massa" if i < 3 else ""), "KILL J3: 2 masse per 4 bande")
for i in range(1, 5): tra("KILL", "J5", "TAGLIO %d" % i, "J6", 1 + (i < 3), "KILL%d -> KILL_N%s" % (i, " + massa" if i < 3 else ""), "KILL J5: 2 masse per 4 kill")
tra("KILL", "J4", "EQ SUB", "J2", 2, "OUT + massa -> IN")
for a, b in zip(B, B[1:]): tra("EQ " + a, "J2", "EQ " + b, "J2", 2, "OUT + massa -> IN")
tra("EQ SUPER", "J2", "GROWL", "J2", 2, "OUT + massa -> IN"); tra("GROWL", "J6", "NASTRO", "J2", 3, "OUT + 2 masse -> DY1"); tra("NASTRO", "J6", "IO", "J6", 2, "OUT + massa -> RET"); tra("NASTRO", "J6", "LED", "J3", 2, "MET + massa")
tra("KILL", "J7", "LED", "J2", 7, "L1-L5 + 2 masse", "il polo 6 della KILL (LOUT) non va da nessuna parte"); tra("ALIM", "J9", "IO", "J7", 2, "ACS + massa")
OR = ["TAGLIO 4", "TAGLIO 3", "TAGLIO 2", "TAGLIO 1"]
for a, b in zip(OR, OR[1:]): tra(a, "J5", b, "J5", 2, "orologio 250 kHz + massa", "dorsale: un solo J5 per scheda, giunta saldata")
tra("TAGLIO 4", "J5", "EQ SUPER", "J6", 2, "orologio 250 kHz + massa", "salita al piano alto")
for a, b in zip(B[::-1], B[::-1][1:]): tra("EQ " + a, "J6", "EQ " + b, "J6", 2, "orologio 250 kHz + massa", "dorsale: un solo J6 per scheda, giunta saldata")
AL = [("J2", "TAGLIO 1", "TAGLIO 2"), ("J3", "TAGLIO 3", "TAGLIO 4"), ("J4", "EQ SUB", "EQ KICK"), ("J5", "EQ MID", "EQ HIGH"), ("J6", "EQ SUPER", "KILL"), ("J7", "GROWL", "NASTRO"), ("J8", "IO", "LED")]
assert len({x for r in AL for x in r[1:]}) == 14
for j, a, b in AL:
    for s in (a, b): tra("ALIM", j, s, "J1", 5, "+17, 3 masse, -17", "abbinamento PROPOSTO: due schede per uscita")
TIT = ["scheda", "conn.", "poli", "comando", "fili sui piedini", "n. fili", "percorso mm", "taglio mm", "nota"]; TI2 = ["da", "conn.", "a", "conn.", "n. fili", "cosa porta", "percorso mm", "taglio mm", "nota"]
with open(os.path.join(Q, "cavetti.csv"), "w", newline="") as h:
    w = csv.writer(h, delimiter=";"); w.writerow(TIT); w.writerows(righe); w.writerow([]); w.writerow(TI2); w.writerows(altre)
md = lambda t, r: "| " + " | ".join(t) + " |\n|" + "---|" * len(t) + "\n" + "\n".join("| " + " | ".join(map(str, x)) + " |" for x in r)
fc, fa = sum(r[5] * r[7] for r in righe) / 1000, sum(r[4] * r[7] for r in altre) / 1000
open(os.path.join(Q, "cavetti.md"), "w").write(f"""# AEROL: piano dei cavetti (todo 643)

GENERATO da `cavetti.py`: non toccare a mano. Posizioni da `pannello.svg`, dai `.kicad_pcb` e da `telaio.py`.

- **Taglio** = percorso ad angolo retto x 1,10 + {CODA} mm, in su ai {PASSO} mm. Il margine serve a ribaltare il frontale e a crimpare [scelta di Claude].
- Sulle schede: connettori JST XH, passo 2,5 mm. Dal lato del comando si salda.
- **Piedini dei pot**: 1 = estremo a sinistra, 2 = cursore, 3 = estremo a destra. Verso ricavato dalle simulazioni delle schede: si prova col tester.
- Pot doppi: A e B sono le due sezioni, uguali fra loro.
- Levetta C&K 7107: 2 = comune, a massa; 1 e 3 uniti, verso KSW. La posizione fissa va in alto (FISSO), quella a molla in basso (MOLLA).

## Dai comandi alle schede

{md(TIT, righe)}

Filo in tutto: circa {fc:.0f} m, senza i ponti.

## Fra le schede e verso il retro

Lunghezze indicative: contano il posto delle schede in `telaio.py`, ancora provvisorio.

{md(TI2, altre)}

Filo in tutto: circa {fa:.0f} m.
""")
print("%d righe di comandi, %d fili, %.1f m; %d tratti fra schede, %.1f m" % (len(righe), sum(r[5] for r in righe), fc, len(altre), fa))
print("se il telaio fosse specchiato: fino a %+.0f mm (%s, %s)" % max(spec))
manca = {f["nome"] for f in FORI} - {r[3] for r in righe}; print("comandi senza cavetto:", manca or "nessuno")
us = {}
for r in righe: us.setdefault((r[0], r[1]), []).extend(x.split("=")[-1] for x in r[4].split(" · "))
for k, v in us.items():                 # ogni polo e' usato o detto libero
    reti = con[FILE(k[0]), k[1]][2][:]
    for x in v: reti.remove(x)
    if reti: print("poli liberi", *k, reti)
