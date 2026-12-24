"""Barra di alluminio fra i regolatori dell'ALIM e il fianco del telaio: disegno quotato e controllo degli ingombri.
Uso: <python di KiCad> preamp/pcb/alim/staffa.py     Esce: staffa.svg (tre viste, misure in mm). PASSA o NON PASSA.
Fonti: TO-220 TI KCS0003B (dorso-piedini 2,59-2,79; foro 3,84; testa-foro 2,6-2,9), onsemi 98AON23085D (foro 3,61-3,73; testa-foro 2,54-3,04),
fianco del telaio 10 mm (pagina Audiophonics 7867, 24/12/2026). Il resto e' scelta di progetto. Quote dal bordo della scheda, lato regolatori."""
import os, sys, pcbnew
H = os.path.dirname(os.path.abspath(__file__))
LB, HB, SB = 60, 25, 8                 # barra: lunga, alta, spessa
X0, Z0 = 20, 4                         # primo capo della barra sulla x della scheda; luce fra scheda e barra
XM3, XM4, ZF = (10, 50), (22, 38), 13  # fori dalla barra: M3 dei regolatori, M4 verso il fianco, altezza comune
FOGLIO, DORSO, YP = .2, 2.69, 6.0      # foglio isolante; dorso-centro piedini; y dei piedini
FIANCO, PIEDE, PCB = 10, 8, 1.6
yt = YP - DORSO; yb1 = yt - FOGLIO; yb0 = yb1 - SB; LUCE = -yb0      # dorso, faccia interna, faccia verso il fianco
b = pcbnew.LoadBoard(os.path.join(H, "alim.kicad_pcb")); mm = lambda v: v / 1e6 - 50; err = []; box = {}
for f in b.GetFootprints():
    q = f.GetCourtyard(pcbnew.F_CrtYd).BBox(); box[f.GetReference()] = [mm(v) for v in (q.GetLeft(), q.GetTop(), q.GetRight(), q.GetBottom())]
for u, x in zip(("U1", "U2"), XM3):
    p = [q for q in b.FindFootprintByReference(u).Pads() if q.GetNumber() == "2"][0].GetPosition()
    if abs(mm(p.x) - X0 - x) > .01 or abs(mm(p.y) - YP) > .01: err.append("%s non e' davanti al suo foro" % u)
vic = []
for r, (x0, y0, x1, y1) in box.items():
    if r in ("U1", "U2"): continue
    dx = max(X0 - x1, x0 - X0 - LB, 0); dy = max(y0 - yb1, 0); vic.append(((dx * dx + dy * dy) ** .5, r))
vic.sort(); print("piu' vicini alla barra:", ", ".join("%s %.1f mm" % (r, d) for d, r in vic[:4]))
if vic[0][0] < 1: err.append("pezzo a meno di 1 mm dalla barra: " + vic[0][1])
aria = YP - .45 - yb1; print("piedini-barra in aria %.1f mm (bastano 0,6 a 50 V, IPC-2221 B4 [a memoria])" % aria)
if aria < 1.5: err.append("piedini troppo vicini alla barra")
testa = yt + 1.3 + 1 + .5 + 3; att = [r for r, q in box.items() if q[1] < testa and q[3] > yt and any(q[0] < X0 + x + 4 and q[2] > X0 + x - 4 for x in XM3) and r not in ("U1", "U2")]
print("sotto le teste delle viti (17 mm sopra la scheda):", att or "niente")
cima = PIEDE + PCB + Z0 + HB; print("cima della barra a %.1f mm dal fondo, piano alto a 62" % cima)
if cima > 57: err.append("tocca il piano alto")
vite = 10 - 1.3 - 1 - .5 - FOGLIO; print("vite M3 x 10: entra %.1f mm nella barra da %d" % (vite, SB)); m4 = 16 - FIANCO; print("vite M4 x 16: entra %.1f mm" % m4)
if not 4 <= vite < SB or not 4 <= m4 < SB: err.append("viti di lunghezza sbagliata")
print("luce fra bordo della scheda e fianco: %.1f mm" % LUCE)
# --- disegno
o = []; T = lambda x, y, s, z=9, a="middle", k="": o.append('<text x="%.1f" y="%.1f" font-size="%g" text-anchor="%s" %s>%s</text>' % (x, y, z, a, k, s))
R = lambda x, y, w, h, c="#fff", s="#222": o.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s" stroke="%s" stroke-width="1"/>' % (x, y, w, h, c, s))
L = lambda x, y, u, v, k='stroke="#555" stroke-width=".7"': o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" %s/>' % (x, y, u, v, k))
def qo(x0, x1, y, t, su=0):          # quota orizzontale
    L(x0, y, x1, y); [L(x, y - 4, x, y + 4) for x in (x0, x1)]; T((x0 + x1) / 2, y - 4, t)
def qv(y0, y1, x, t): L(x, y0, x, y1); [L(x - 4, y, x + 4, y) for y in (y0, y1)]; T(x + 7, (y0 + y1) / 2 + 3, t, a="start")
S = 6; ox, oy = 60, 95
T(20, 26, "AEROL ALIM: barra dei regolatori", 15, "start", 'font-weight="700"'); T(20, 42, "Misure in mm. Alluminio piatto 25 x 8, tagliato a 60. Quattro fori filettati passanti. Bordi dei fori senza bava.", 9.5, "start")
T(ox, oy - 34, "1. La barra vista dai regolatori", 11, "start", 'font-weight="700"'); R(ox, oy, LB * S, HB * S, "#dfe3e6")
for x, d, n in [(x, 3, "M3") for x in XM3] + [(x, 4, "M4") for x in XM4]:
    cx, cy = ox + x * S, oy + (HB - ZF) * S; o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" stroke="#222"/>' % (cx, cy, d * S / 2)); L(cx, cy - 18, cx, cy + 18); L(cx - 18, cy, cx + 18, cy); T(cx, cy - 22, n)
y = oy + HB * S + 20; t = [0, *sorted(XM3 + XM4), LB]
for a, c in zip(t, t[1:]): qo(ox + a * S, ox + c * S, y, str(c - a))
qo(ox, ox + LB * S, y + 22, str(LB)); qv(oy, oy + HB * S, ox + LB * S + 14, str(HB)); qv(oy + (HB - ZF) * S, oy + HB * S, ox + LB * S + 44, str(ZF))
T(ox + LB * S + 75, oy + 30, "Punta 2,5 per M3, 3,3 per M4.", 9.5, "start"); T(ox + LB * S + 75, oy + 44, "Sul fianco: due fori passanti da 5,", 9.5, "start"); T(ox + LB * S + 75, oy + 58, "distanti %d, segnati con la barra." % (XM4[1] - XM4[0]), 9.5, "start")
# sezione: x del disegno = y della scheda, dal fianco verso l'interno
S = 7; ox, base = 150, 640; X = lambda y: ox + y * S; Z = lambda z: base - z * S
T(60, 312, "2. Montata, di lato (sezione sul regolatore)", 11, "start", 'font-weight="700"')
R(X(yb0 - FIANCO), Z(41), FIANCO * S, 41 * S, "#c9ced2"); R(X(yb0), Z(0), 30 * S, 1 * S, "#aab"); T(X(24.5), Z(0) + 20, "fondo", 9)
R(X(0), Z(PIEDE + PCB), (30 + yb0) * S, PCB * S, "#5b8f5b"); T(X(17), Z(PIEDE + PCB) + 9, "scheda", 8, k='fill="#fff"')
zb = PIEDE + PCB + Z0; R(X(yb0), Z(zb + HB), SB * S, HB * S, "#dfe3e6"); R(X(yb1), Z(zb + HB - 2), FOGLIO * S + 1, 19 * S, "#e07b39", "#e07b39")
zf = zb + ZF; R(X(yt), Z(zf + 2.8), 1.3 * S, 15.1 * S, "#999"); R(X(yt), Z(zf - 3.3), 4.5 * S, 9 * S, "#333"); L(X(YP), Z(zf - 12.3), X(YP), Z(PIEDE - 2), 'stroke="#999" stroke-width="4"')
R(X(yb1 - vite), Z(zf + 1.5), 10 * S, 3 * S, "#f2d98c"); R(X(yt + 1.3), Z(zf + 3), 1 * S, 6 * S, "#e07b39"); R(X(yt + 2.8), Z(zf + 2.75), 3 * S, 5.5 * S, "#f2d98c"); R(X(yb0 - FIANCO), Z(zf + 2), 16 * S, 4 * S, "none", "#888"); R(X(yb0 - FIANCO - 4), Z(zf + 3.5), 4 * S, 7 * S, "#f2d98c")
qo(X(yb0 - FIANCO), X(yb0), Z(43), "fianco 10"); qo(X(yb0), X(yb1), Z(43), "barra 8"); qo(X(yb0), X(0), Z(-6), "%.1f" % LUCE); qv(Z(zf), Z(PIEDE + PCB), X(27), "%d" % (Z0 + ZF)); qv(Z(zb), Z(PIEDE + PCB), X(21), "%d" % Z0); qv(Z(PIEDE), Z(0), X(27), "8")
leg = ["Arancione: foglio isolante e boccola.", "Le due alette NON sono allo stesso potenziale:", "U1 +17 V, U2 da -20 a -35 V. Barra e viti sono telaio.", "Vite M3 x 10 a brugola, rondella, boccola isolante.", "Dal fianco: M4 x 16, rondella. Fori del fianco da 5.",
       "", "Ordine di montaggio, da soli:", "1. Avvitare U1 e U2 alla barra, sul tavolo, coi fogli.", "2. Tester fra ogni aletta e la barra: aperto.", "3. Due punte da 4 mm fra barra e scheda; barra sporgente", "    di %.1f mm dal bordo. Infilare i piedini, poi saldare." % LUCE, "4. Scheda e barra sono un pezzo solo. Appoggiarle nel", "    telaio e segnare i fori di fondo e fianco dalla scheda.", "5. Due M4 da fuori, poi i quattro distanziali.", "6. Coi cavi ancora staccati, tester fra alette e telaio: aperto."]
for i, s in enumerate(leg): T(400, 345 + 17 * i, s, 10.5, "start", 'font-weight="700"' if "potenziale" in s or "Ordine" in s else "")
# pianta
S = 3; ox, oy = 100, 730; T(60, 702, "3. Dall'alto: la barra al bordo della scheda", 11, "start", 'font-weight="700"')
R(ox - 15, oy + (yb0 - FIANCO) * S + 45, 330, FIANCO * S, "#c9ced2"); q = oy + 45; R(ox, q, 300, 70 * S / 2, "#eaf3ea"); R(ox + X0 * S, q + yb0 * S, LB * S, SB * S, "#dfe3e6")
for r, (x0, y0, x1, y1) in box.items():
    if y0 < 20 and y1 < 24: R(ox + x0 * S, q + y0 * S, (x1 - x0) * S, (y1 - y0) * S, "#fff", "#777"); T(ox + (x0 + x1) / 2 * S, q + (y0 + y1) / 2 * S + 3, r, 7)
T(ox + 150, q + (yb0 - 4) * S, "fianco del telaio", 9); T(ox + 340, q + 30, "capo della barra a %d mm dallo spigolo della scheda" % X0, 9.5, "start"); T(ox + 340, q + 45, "bordo della scheda a %.1f mm dal fianco" % LUCE, 9.5, "start"); T(ox + 340, q + 60, "tutto da provare sul telaio vero", 9.5, "start")
open(os.path.join(H, "staffa.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 740 900" font-family="Helvetica,Arial,sans-serif"><rect width="740" height="900" fill="#fff"/>' + "\n".join(o) + "</svg>")
print("PASSA" if not err else "NON PASSA %s" % err); sys.exit(bool(err))
