"""Base del pannello di MOLLY MILLIONS, rack 1U: punto di partenza per Filippo, da spostare in Illustrator.

Uso:  python3 docs/pannelli/molly_1u.py
Scrive docs/pannelli/molly-1u.svg SOLO se non esiste: dopo la prima volta il file e' di Filippo.
Comandi: dec. 202 e 205. LED dell'LFO e accensione non sono decisi: stanno sotto il pannello, fuori.
Ogni comando e' un gruppo con un id (PITCH, ONDA...): da quelli si rileggono le posizioni. Unita': millimetri.
Misure e colori della FLETCHER (lickshot_1u.py). La disposizione e' provvisoria: la decide Filippo.
"""
import math, os, sys
QUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, QUI)
from genera_pannelli import C, FONT, R14

W, H, Y, ETI, M = 482.6, 44.45, 27.0, 13.4, 10.0
FONDO, SCURO, ECO, GIALLO, ROSSO = "#e9e4dc", "#2f2b27", "#272b2f", "#f0b429", "#e2492b"
INK, SOFT = C["t_comando"], C["t_piccolo"]
el = []


def testo(x, y, t, s=2.9, peso="normal", col=INK, anc="middle", sp=0):
    return (f"<text x='{x:.2f}' y='{y:.2f}' font-size='{s}' font-weight='{peso}' letter-spacing='{sp}' fill='{col}' "
            f"text-anchor='{anc}' {FONT}>{t}</text>")


def cerchio(x, r, fill, y=Y, altro=""):
    return f"<circle cx='{x:.2f}' cy='{y:.2f}' r='{r}' fill='{fill}' {altro}/>"


def gruppo(id_, *pezzi):
    el.append(f"<g id='{id_}'>\n" + "\n".join(pezzi) + "\n</g>")


def manopola(id_, nome, x, col, eti=ETI, extra=(), ang=0):
    a = math.radians(ang); r = R14 - 1
    gruppo(id_, cerchio(x, R14 + 1.6, "none", altro=f"stroke='{C['s_anello']}' stroke-width='0.25' stroke-dasharray='0.6 1.2'"),
           cerchio(x, R14, col),
           f"<line x1='{x}' y1='{Y}' x2='{x + r * math.sin(a):.2f}' y2='{Y - r * math.cos(a):.2f}' stroke='{C['k_indice']}' "
           "stroke-width='0.8' stroke-linecap='round'/>", testo(x, eti, nome), *extra)


def sezione(id_, x0, x1):
    xm, w = (x0 + x1) / 2, len(id_) * 1.9 + 4
    gruppo("SEZIONE_" + id_, f"<line x1='{x0}' y1='5.6' x2='{x1}' y2='5.6' stroke='#7a7a74' stroke-width='0.3'/>",
           f"<rect x='{xm - w / 2:.2f}' y='3.6' width='{w:.2f}' height='4' fill='{FONDO}'/>",
           testo(xm, 6.5, id_, 2.4, col=SOFT, sp=.4))


def onde(x):
    forme = [(-45, "M-2 1L0 -1.4L2 1"), (-15, "M-2 1L1.6 -1.4V1"), (15, "M-2 1V-1.4H0V1H2V-1.4"),
             (45, "M-2.2 0C-1.5 -2.2 -.7 -2.2 0 0S1.5 2.2 2.2 0")]
    for a, p in forme:
        r = math.radians(a)
        yield (f"<path transform='translate({x + 12.6 * math.sin(r):.2f},{Y - 12.6 * math.cos(r):.2f})' d='{p}' fill='none' "
               f"stroke='{INK}' stroke-width='0.35' stroke-linejoin='round'/>")


asole = [f"<rect x='{x - 3.25:.2f}' y='{y - 1.6:.2f}' width='6.5' height='3.2' rx='1.6' fill='{C['rack_foro']}' "
         f"stroke='{C['s_viti']}' stroke-width='0.3'/>" for x in (8.1, W - 8.1) for y in (6.35, H - 6.35)]
gruppo("PANNELLO", f"<rect width='{W}' height='{H}' rx='0.8' fill='{FONDO}' stroke='{C['s_pannello']}' stroke-width='0.4'/>", *asole,
       *[f"<line x1='{x}' y1='2' x2='{x}' y2='{H - 2}' stroke='{C['s_quote']}' stroke-width='0.2' stroke-dasharray='1 1'/>"
         for x in (16.3, W - 16.3)])
sezione("SIRENA", 32, 200); sezione("ECO", 300, 392)
manopola("PITCH", "PITCH", 44, SCURO)
manopola("VELOCITA", "VELOCITÀ", 78, SCURO)
manopola("PROFONDITA", "PROFONDITÀ", 112, SCURO)
manopola("ONDA", "ONDA", 150, SCURO, 11, list(onde(150)), -45)
manopola("VOLUME", "VOLUME", 188, SCURO)
for id_, x in (("RIPARTI", 222), ("INVERTI", 246)):
    gruppo(id_, cerchio(x, 6, C["s_bottone"]), cerchio(x, 5, FONDO), testo(x, ETI, id_))
gruppo("TRIGGER", cerchio(276, 6, C["s_bottone"]), cerchio(276, 3.4, GIALLO), testo(276, ETI, "TRIGGER", 3.2, "bold"),
       testo(284, 23.4, "fisso", 2.2, col=SOFT, anc="start"), testo(284, 27.8, "spento", 2.2, col=SOFT, anc="start"),
       testo(284, 32.2, "a molla", 2.2, col=SOFT, anc="start"))
manopola("VOLUME_ECO", "VOLUME ECO", 312, ECO)
manopola("FEEDBACK", "FEEDBACK", 346, ECO)
manopola("RIPETIZIONI", "RIPETIZIONI", 380, ECO)
gruppo("LOGO", testo(402, 25, "MOLLY", 7.5, "bold", C["t_modulo"], "start", .6),
       testo(402, 33.5, "MILLIONS", 7.5, "bold", C["t_modulo"], "start", .6))
y = H + 20      # fuori dal pannello
gruppo("LED_LFO", cerchio(6, 1.5, ROSSO, y, f"stroke='{C['s_bottone']}' stroke-width='0.3'"), testo(6, y - 5, "LFO", 2.4, col=SOFT))
gruppo("ACCENSIONE", cerchio(24, 3, C["s_bottone"], y), cerchio(24, 1.6, FONDO, y), testo(24, y - 5, "ON", 2.4, col=SOFT),
       testo(24, y + 6.6, "OFF", 2.4, col=SOFT))
q = lambda x, yy, t, p="normal": testo(x, yy, t, 3, p, C["t_quote"], "start")
gruppo("NOTE", q(0, -3.5, "MOLLY MILLIONS · base del pannello, 482,6 × 44,45 mm (1U) · tutto da spostare", "bold"),
       q(0, H + 8, "Non decisi: trascinali sul pannello se li vuoi, altrimenti cancellali."),
       q(110, H + 8, "Ogni comando è un gruppo col suo nome: spostalo intero e non cambiare il nome."),
       q(110, H + 13, "Linee tratteggiate ai lati: oltre c'è la staffa del rack, niente comandi."),
       q(110, H + 18, "Manopole da 15 mm: almeno 20 mm fra un centro e l'altro. ONDA: almeno 25 mm dai vicini, il commutatore è più largo."),
       q(110, H + 23, "Pulsanti e levetta da 12 mm: segnaposto, il pezzo non è scelto."))
FW, FH = W + 2 * M, H + 2 * M + 25
f = os.path.join(QUI, "molly-1u.svg")
if os.path.exists(f):
    sys.exit("molly-1u.svg esiste già: è di Filippo, non lo riscrivo")
open(f, "w").write(f"<svg xmlns='http://www.w3.org/2000/svg' width='{FW}mm' height='{FH}mm' viewBox='{-M} {-M} {FW} {FH}'>\n"
                   + "\n".join(el) + "\n</svg>\n")
print("scritto", f)
