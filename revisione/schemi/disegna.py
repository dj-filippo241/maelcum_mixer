"""Schemi disposti a mano per i lettori esterni: simboli e fili in coordinate, segnale da sinistra a destra.
verifica() ricava i collegamenti dal DISEGNO (pin che toccano fili, etichette uguali) e li confronta con le piazzole del .kicad_pcb: ogni piedino,
nessuno escluso. Convenzione di two(): R, C e ferriti senza verso; D: da anodo a catodo; condensatori polarizzati e C bipolari CP: da + a -."""
import html, math, os, subprocess, sys
Q = os.path.dirname(os.path.abspath(__file__)); R0 = os.path.join(Q, "..", ".."); sys.path.insert(0, os.path.join(R0, "pcb", "tools"))
from sexpr import parse
N = lambda n: n.replace("+18V", "+17V").replace("-18V", "-17V")
def leggi(pcb):
    o = {}
    for e in parse(open(os.path.join(R0, pcb)).read()):
        if not (isinstance(e, list) and e[0] == "footprint"): continue
        L = [x for x in e if isinstance(x, list)]; pr = {x[1]: x[2] for x in L if x[0] == "property"}; fp = e[1].split(":")[-1]
        if fp.startswith("MountingHole"): continue
        P = {}
        for p in L:
            if p[0] == "pad" and p[1]:
                n = next((z[-1] for z in p if isinstance(z, list) and z[0] == "net"), ""); P[p[1]] = "" if n.startswith("unconnected") else N(n)
        o[pr["Reference"]] = (pr["Value"], fp, P)
    return o
class Tavola:
    def __init__(s, titolo, nota=""): s.t, s.nota, s.g, s.w, s.term, s.lab = titolo, nota, [], [], [], []
class Schema:
    def __init__(s, nome, pcb, titolo, en=None):
        en = dict({"bipolare": ""}, **(en or {}))
        s.nome, s.titolo, s.P, s.pag, s.en = nome, titolo, leggi(pcb), [], en or {}
    def page(s, t, nota=""): s.p = Tavola(t, nota); s.pag.append(s.p)
    # --- segni
    def ln(s, *p, c="s"): s.p.g.append('<polyline class="%s" points="%s"/>' % (c, " ".join("%g,%g" % q for q in p)))
    def tx(s, x, y, t, a="middle", c="v"): s.p.g.append('<text class="%s" x="%g" y="%g" text-anchor="%s">%s</text>' % (c, x, y, a, html.escape(t)))
    def wire(s, *p):
        for a, b in zip(p, p[1:]):
            assert a[0] == b[0] or a[1] == b[1], ("filo storto", a, b)
            if a != b: s.p.w.append((a, b))
        s.ln(*p, c="w")
    def term(s, x, y, ref, pin): s.p.term.append((x, y, ref, pin))
    def val(s, ref): v = s.P[ref][0]; return s.en.get(ref, s.en.get(v, v)).replace("25V bipolare", "bipolar").replace("verde", "green")
    def label(s, n, x, y, d="l"):
        """d: verso cui guarda l'etichetta (l = testo a sinistra del punto)"""
        s.p.lab.append((x, y, n)); w = 7.2 * len(n) + 8
        if d in "lr":
            k = -1 if d == "l" else 1; s.p.g.append('<path class="e" d="M%g %gl%g -8h%gv16h%gz"/>' % (x, y, 6 * k, w * k, -w * k)); s.tx(x + k * (6 + w / 2), y + 4, n, c="n")
        else:
            k = -1 if d == "u" else 1; s.ln((x, y), (x, y + 6 * k)); s.tx(x, y + (k * 6 - 4 if k < 0 else 18), n, c="n")
    def gnd(s, x, y, n="AGND"):
        s.p.lab.append((x, y, n)); s.ln((x, y), (x, y + 6)); 
        for i, h in enumerate((9, 6, 3)): s.ln((x - h, y + 6 + 3.5 * i), (x + h, y + 6 + 3.5 * i))
        if n != "AGND": s.tx(x, y + 25, n, c="n")
    def pw(s, n, x, y):
        s.p.lab.append((x, y, n)); up = not n.startswith("-") ; k = -1 if up else 1
        s.ln((x, y), (x, y + 8 * k)); s.ln((x - 8, y + 8 * k), (x + 8, y + 8 * k)); s.tx(x, y + (-12 if up else 20), n, c="n")
    def two(s, ref, x1, y1, x2, y2, t=None):
        """componente a due piedini fra due punti; t: lato del testo in verticale ('r' o 'l')"""
        k = ref.rstrip("0123456789"); v = s.val(ref); cp = s.P[ref][1].startswith("CP_"); h = y1 == y2; L = abs(x2 - x1) + abs(y2 - y1); mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        assert h or x1 == x2, ref
        sg = 1 if (x2 > x1 or y2 > y1) else -1; T = (lambda a, b: (mx + a * sg, my + b)) if h else (lambda a, b: (mx + b, my + a * sg))
        b = {"R": 17, "FB": 17, "F": 17, "C": 3.5, "D": 8}[k]
        s.ln((x1, y1), T(-b, 0)); s.ln(T(b, 0), (x2, y2))
        if k in ("R", "FB", "F"):
            s.ln(T(-17, -6), T(17, -6), T(17, 6), T(-17, 6), T(-17, -6))
            if k == "F": s.ln(T(-17, 0), T(17, 0))
            if k == "FB": s.ln(T(-17, 6), T(17, -6))
        elif k == "C":
            s.ln(T(-3.5, -11), T(-3.5, 11)); s.ln(T(3.5, -11), T(3.5, 11))
            if cp and "bipol" not in s.P[ref][0]: s.tx(*(T(-12, -6 if h else 9)), "+", c="v")
        else:
            s.ln(T(-8, -8), T(8, 0), T(-8, 8), T(-8, -8)); s.ln(*((T(4, -12), T(8, -9), T(8, 9), T(12, 12)) if s.P[ref][0].startswith("BZT") else (T(8, -9), T(8, 9))))
            if "LED" in s.P[ref][1]: s.ln(T(2, -11), T(8, -18)); s.ln(T(8, -9), T(14, -16))
        if h: s.tx(mx, my - 11 - 3 * (k in "CD"), ref, c="r"); s.tx(mx, my + 19 + 5 * (k in "CD"), v)
        else:
            a = t or "r"; d = 15 if a == "r" else -15; an = "start" if a == "r" else "end"; s.tx(mx + d, my - 2, ref, an, "r"); s.tx(mx + d, my + 11, v, an)
        if k == "D": s.term(x1, y1, ref, "2"); s.term(x2, y2, ref, "1")
        elif cp: s.term(x1, y1, ref, "1"); s.term(x2, y2, ref, "2")
        else: s.term(x1, y1, ref, "?"); s.term(x2, y2, ref, "?")
    OPA = {"A": (1, 2, 3), "B": (7, 6, 5), "C": (8, 9, 10), "D": (14, 13, 12)}; CMP4 = {"A": (2, 4, 5), "B": (1, 6, 7), "C": (14, 8, 9), "D": (13, 10, 11)}
    def op(s, ref, u, x, y, su="-", pin=None):
        """triangolo centrato in (x, y): ingressi a x-30, y-10 (segno su) e y+10, uscita a x+30"""
        o, m, p = pin or s.OPA[u]; s.ln((x - 30, y - 24), (x + 30, y), (x - 30, y + 24), (x - 30, y - 24)); a, b = (m, p) if su == "-" else (p, m)
        s.tx(x - 23, y - 6, "−" if su == "-" else "+"); s.tx(x - 23, y + 14, "+" if su == "-" else "−")
        for X, Y, n, dx in ((x - 30, y - 10, a, -7), (x - 30, y + 10, b, -7), (x + 30, y, o, 8)): s.term(X, Y, ref, str(n)); s.tx(X + dx, Y - 3, str(n), c="p")
        s.tx(x - 4, y + 34, ref + (u or ""), "start", "r"); s.tx(x - 4, y + 46, s.val(ref), "start")
    SW = {"A": (14, 13, 12, 11), "B": (15, 1, 2, 10), "C": (4, 3, 5, 9)}
    def sw(s, ref, u, x, y, ctl):
        """interruttore del 4053: comune a x-25, contatto 1 a x+25 sulla stessa riga, contatto 0 a y+18, comando dal basso"""
        c, a, b, g = s.SW[u]; s.ln((x - 25, y), (x - 14, y)); s.ln((x - 14, y), (x + 13, y - 3)); s.ln((x + 14, y), (x + 25, y)); s.ln((x + 14, y + 18), (x + 25, y + 18))
        for X, Y in ((x - 14, y), (x + 14, y), (x + 14, y + 18)): s.p.g.append('<circle class="o" cx="%g" cy="%g" r="2.2"/>' % (X, Y))
        s.ln((x, y), (x, y + 34), c="d")
        for X, Y, n, dx, dy in ((x - 25, y, c, 3, -4), (x + 25, y, a, -2, -4), (x + 25, y + 18, b, -2, 11), (x, y + 34, g, -8, -2)): s.term(X, Y, ref, str(n)); s.tx(X + dx, Y + dy, str(n), c="p")
        s.tx(x, y - 12, ref + u, c="r"); s.label(ctl, x, y + 34, "d")
    def box(s, ref, x, y, sx, dx, w=90, nome=None, passo=20):
        """rettangolo: sx e dx = [(piedino, nome)], None = salto; piedini a x-w/2-15 e x+w/2+15, il primo a y"""
        h = passo * max(len(sx), len(dx)); s.ln((x - w / 2, y - 14), (x + w / 2, y - 14), (x + w / 2, y - 14 + h + 8), (x - w / 2, y - 14 + h + 8), (x - w / 2, y - 14)); pos = {}
        for l, k in ((sx, -1), (dx, 1)):
            for i, q in enumerate(l):
                if not q: continue
                X, Y = x + k * (w / 2 + 15), y + passo * i; s.ln((X, Y), (x + k * w / 2, Y)); s.term(X, Y, ref, str(q[0])); pos[str(q[0])] = (X, Y)
                s.tx(X - k * 7, Y - 3, str(q[0]), c="p"); s.tx(x + k * (w / 2 - 5), Y + 4, q[1], "start" if k < 0 else "end", "v")
        s.tx(x, y - 20, ref + "  " + (nome or s.val(ref)), c="r"); return pos
    # --- blocchi
    def inv(s, x, y, ref, u, ins, fb, out=None, plus="AGND", outl="r"):
        """stadio invertente o sommatore: ins = [(R, rete o None)], fb = [pezzi in reazione]; uscita a (x+45, y)"""
        s.op(ref, u, x, y); s.wire((x - 30, y - 10), (x - 60, y - 10))
        if plus == "AGND": s.wire((x - 30, y + 10), (x - 38, y + 10), (x - 38, y + 20)); s.gnd(x - 38, y + 20)
        for i, (r, n) in enumerate(ins):
            yy = y - 10 + 52 * i; s.two(r, x - 130, yy, x - 60, yy)
            if n: s.label(n, x - 130, yy)
        if len(ins) > 1: s.wire((x - 60, y - 10), (x - 60, y - 10 + 52 * (len(ins) - 1)))
        ys = [y - 58 - 52 * j for j in range(len(fb))]; s.wire((x - 50, y - 10), (x - 50, ys[-1])); s.wire((x + 45, y), (x + 45, ys[-1])); s.wire((x + 30, y), (x + 45, y))
        for c, yy in zip(fb, ys): s.two(c, x - 50, yy, x + 45, yy)
        if out: s.label(out, x + 45, y, outl)
    def integ(s, x, y, ref, u, r, src, swref, swu, ctl, c, out=None):
        """resistenza commutata + integratore: r da x-220, interruttore a x-125, uscita a (x+45, y)"""
        s.two(r, x - 220, y - 10, x - 150, y - 10); s.sw(swref, swu, x - 125, y - 10, ctl)
        if src: s.label(src, x - 220, y - 10)
        s.wire((x - 100, y + 8), (x - 92, y + 8), (x - 92, y + 20)); s.gnd(x - 92, y + 20)
        s.op(ref, u, x, y); s.wire((x - 100, y - 10), (x - 30, y - 10)); s.wire((x - 30, y + 10), (x - 38, y + 10), (x - 38, y + 20)); s.gnd(x - 38, y + 20)
        s.wire((x - 50, y - 10), (x - 50, y - 58)); s.two(c, x - 50, y - 58, x + 45, y - 58); s.wire((x + 45, y - 58), (x + 45, y), (x + 30, y))
        if out: s.label(out, x + 45, y, "r")
    def buf(s, x, y, ref, u, a=None, out=None, pin=None):
        """inseguitore: ingresso in (x-30, y+10), uscita in (x+45, y)"""
        s.op(ref, u, x, y, pin=pin); s.wire((x + 30, y), (x + 45, y), (x + 45, y - 36), (x - 42, y - 36), (x - 42, y - 10), (x - 30, y - 10))
        if a: s.wire((x - 50, y + 10), (x - 30, y + 10)); s.label(a, x - 50, y + 10)
        if out: s.label(out, x + 45, y, "r")
    def ni(s, x, y, ref, u, rg, fb, a=None, out=None):
        """non invertente: rg verso massa a sinistra, ingresso in (x-130, y+50), uscita in (x+45, y)"""
        s.op(ref, u, x, y); s.wire((x - 30, y - 10), (x - 60, y - 10))
        if rg: s.two(rg, x - 130, y - 10, x - 60, y - 10); s.gnd(x - 130, y - 10)
        s.wire((x - 30, y + 10), (x - 46, y + 10), (x - 46, y + 50), (x - 130, y + 50)); ys = [y - 58 - 52 * j for j in range(len(fb))]
        s.wire((x - 50, y - 10), (x - 50, ys[-1])); s.wire((x + 30, y), (x + 45, y), (x + 45, ys[-1]))
        for c, yy in zip(fb, ys): s.two(c, x - 50, yy, x + 45, yy)
        if a: s.label(a, x - 130, y + 50)
        if out: s.label(out, x + 45, y, "r")
    def par(s, x1, x2, y, refs):
        """pezzi in parallelo fra (x1, y) e (x2, y), dal basso verso l'alto"""
        for i, r in enumerate(refs): s.two(r, x1, y - 52 * i, x2, y - 52 * i)
        if len(refs) > 1: s.wire((x1, y), (x1, y - 52 * (len(refs) - 1))); s.wire((x2, y), (x2, y - 52 * (len(refs) - 1)))
    def terra(s, ref, x, y, nome=None):
        """pezzo da (x, y) a massa"""
        s.two(ref, x, y, x, y + 70); s.gnd(x, y + 70)
        if nome: s.label(nome, x, y, "u")
    def pot(s, ref, x, y, su, giu, lato=1):
        """trimmer: su e giu = numero del piedino in alto e in basso, cursore 2 di lato a 40"""
        s.ln((x, y - 35), (x, y - 17)); s.ln((x, y + 17), (x, y + 35)); s.ln((x - 6, y - 17), (x + 6, y - 17), (x + 6, y + 17), (x - 6, y + 17), (x - 6, y - 17)); s.ln((x + 40 * lato, y), (x + 8 * lato, y)); s.ln((x + 14 * lato, y - 4), (x + 7 * lato, y), (x + 14 * lato, y + 4))
        s.tx(x - 14 * lato, y - 2, ref, "end" if lato > 0 else "start", "r"); s.tx(x - 14 * lato, y + 11, s.val(ref), "end" if lato > 0 else "start")
        s.term(x, y - 35, ref, str(su)); s.term(x, y + 35, ref, str(giu)); s.term(x + 40 * lato, y, ref, "2")
    def fet(s, ref, x, y, pin=("1", "3", "2"), jf=False):
        """transistor a canale N: pin = (gate, drain, source); gate (x-30, y), drain (x+10, y-30), source (x+10, y+30)"""
        if jf: s.ln((x - 30, y), (x - 6, y)); s.ln((x - 6, y - 16), (x - 6, y + 16)); s.ln((x - 14, y - 4), (x - 7, y), (x - 14, y + 4))
        else: s.ln((x - 30, y), (x - 12, y)); s.ln((x - 12, y - 14), (x - 12, y + 14)); [s.ln((x - 6, y + k - 4), (x - 6, y + k + 4)) for k in (-12, 0, 12)]; s.ln((x - 6, y), (x + 10, y), (x + 10, y + 12)); s.ln((x + 2, y - 4), (x - 5, y), (x + 2, y + 4))
        s.ln((x - 6, y - 12), (x + 10, y - 12), (x + 10, y - 30)); s.ln((x - 6, y + 12), (x + 10, y + 12), (x + 10, y + 30)); s.tx(x + 18, y - 2, ref, "start", "r"); s.tx(x + 18, y + 11, s.val(ref), "start")
        for X, Y, k in ((x - 30, y, 0), (x + 10, y - 30, 1), (x + 10, y + 30, 2)): s.term(X, Y, ref, str(pin[k]))
    def npn(s, ref, x, y):
        """transistor NPN TO-92 (1 = E, 2 = B, 3 = C): base (x-30, y), collettore (x+10, y-30), emettitore (x+10, y+30)"""
        s.ln((x - 30, y), (x - 6, y)); s.ln((x - 6, y - 15), (x - 6, y + 15)); s.ln((x - 6, y - 7), (x + 10, y - 18), (x + 10, y - 30)); s.ln((x - 6, y + 7), (x + 10, y + 18), (x + 10, y + 30)); s.ln((x + 1, y + 17), (x + 9, y + 17), (x + 5, y + 10))
        s.tx(x + 20, y - 2, ref, "start", "r"); s.tx(x + 20, y + 11, s.val(ref), "start")
        for X, Y, k in ((x - 30, y, "2"), (x + 10, y - 30, "3"), (x + 10, y + 30, "1")): s.term(X, Y, ref, k)
    def pnp(s, ref, x, y, pin, lato=1):
        """meta' di un doppio PNP, pin = (base, collettore, emettitore): base (x-30, y), emettitore (x+10, y-30), collettore (x+10, y+30); lato -1 = specchiato"""
        L = lambda *q: s.ln(*[(x + a * lato, y + b) for a, b in q]); L((-30, 0), (-6, 0)); L((-6, -15), (-6, 15)); L((-6, -7), (10, -18), (10, -30)); L((-6, 7), (10, 18), (10, 30)); L((-3, -14), (-5, -8), (2, -8))
        a = "start" if lato > 0 else "end"; s.tx(x + 18 * lato, y + 4, ref, a, "r"); s.tx(x + 18, y + 17, s.val(ref), a) if lato > 0 else None
        for X, Y, k in ((-30, 0, 0), (10, 30, 1), (10, -30, 2)): s.term(x + X * lato, y + Y, ref, pin[k]); s.tx(x + (X + (6 if k == 0 else 6)) * lato, y + Y * .8 - (4 if k == 0 else 0), pin[k], c="p")
    def porta(s, ref, u, x, y, i, o):
        """invertitore CMOS: ingresso (x-30, y), uscita (x+30, y)"""
        s.ln((x - 30, y), (x - 18, y)); s.ln((x - 18, y - 16), (x + 12, y), (x - 18, y + 16), (x - 18, y - 16)); s.p.g.append('<circle class="o" cx="%g" cy="%g" r="4"/>' % (x + 16, y)); s.ln((x + 20, y), (x + 30, y))
        s.tx(x - 3, y - 20, ref + u, c="r"); s.term(x - 30, y, ref, str(i)); s.term(x + 30, y, ref, str(o)); s.tx(x - 24, y - 4, str(i), c="p"); s.tx(x + 27, y - 4, str(o), c="p")
    def comando(s, x, y, t): s.tx(x - 14, y + 26, t, "end", "S")
    def manopola(s, x, y, a, w, b, testo):
        """potenziometro sul pannello, collegato col connettore: solo etichette"""
        s.ln((x, y - 35), (x, y - 17)); s.ln((x, y + 17), (x, y + 35)); s.ln((x - 6, y - 17), (x + 6, y - 17), (x + 6, y + 17), (x - 6, y + 17), (x - 6, y - 17)); s.ln((x + 40, y), (x + 8, y)); s.ln((x + 14, y - 4), (x + 7, y), (x + 14, y + 4))
        (s.testa(a, x, y - 35), s.testa(b, x, y + 35, True)) if testo else (s.label(a, x, y - 35, "l"), s.label(b, x, y + 35, "l")); s.label(w, x + 40, y, "r")
        for i, t in enumerate(testo.split("\n")): s.tx(x - 14, y - 2 + 13 * i, t, "end")
    def pwm(s, x, y, comp, u, rtri, rp, rb, rw, rc, cc, rg):
        """manopola + comparatore a impulsi, uguale su TAGLIO e CELLA EQ"""
        s.two(rp, x, y - 105, x, y - 35); s.pw("+4V5", x, y - 105); s.manopola(x, y, "POT_A", "POT_W", "POT_B", ""); s.two(rb, x, y + 35, x, y + 105); s.gnd(x, y + 105)
        s.two(rw, x + 150, y + 90, x + 220, y + 90); s.label("POT_W", x + 150, y + 90); s.label("POT_B", x + 220, y + 90, "r")
        s.two(rc, x + 220, y, x + 290, y); s.label("POT_W", x + 220, y); s.wire((x + 290, y), (x + 450, y)); s.terra(cc, x + 350, y); s.label("CTL", x + 400, y, "d")
        s.op(comp, u, x + 480, y - 10); s.two(rtri, x + 300, y - 80, x + 370, y - 80); s.label("TRI", x + 300, y - 80); s.wire((x + 370, y - 80), (x + 430, y - 80), (x + 430, y - 20), (x + 450, y - 20)); s.label("TRIC", x + 400, y - 80, "u")
        s.wire((x + 510, y - 10), (x + 560, y - 10)); s.label("GATE", x + 535, y - 10, "u"); s.two(rg, x + 560, y - 10, x + 630, y - 10); s.label("GATES", x + 630, y - 10, "r")
    def reg45(s, x, y, a="U8", b="U9", r=("R1", "R2", "R3", "R4")):
        """regolatori locali +4,5 e -4,5 V"""
        p = s.box(a, x, y, [(1, "IN")], [(2, "OUT"), (3, "OUT"), (6, "OUT"), (7, "OUT"), (4, "ADJ")]); s.pw("+17V", *p["1"]); X = p["2"][0]; s.wire((X, y), (X, y + 60)); s.wire((X, y), (x + 210, y)); s.two(r[0], x + 140, y, x + 140, y + 80); s.wire((X, y + 80), (x + 140, y + 80)); s.terra(r[1], x + 140, y + 80); s.label("+4V5", x + 210, y, "r"); s.label("ADJP", x + 140, y + 80, "r")
        y += 250; p = s.box(b, x, y, [(2, "IN"), (3, "IN"), (6, "IN"), (7, "IN")], [(1, "OUT"), None, (4, "ADJ")]); X = p["2"][0]; s.wire((X, y), (X, y + 60)); s.pw("-17V", X, y + 60); X = p["1"][0]
        s.wire((X, y), (x + 210, y)); s.label("-4V5", x + 210, y, "r"); s.two(r[2], x + 140, y, x + 140, y + 70); s.wire((X, y + 40), (x + 90, y + 40), (x + 90, y + 70), (x + 140, y + 70)); s.terra(r[3], x + 140, y + 70); s.label("ADJN", x + 140, y + 70, "r")
    def resto(s, x, y, dx=60):
        """tutti i condensatori fra due alimentazioni non ancora disegnati, in gruppi"""
        fatti = {r for p in s.pag for _, _, r, _ in p.term}; G = {}; rail = lambda n: n[:1] in "+-" or n in ("AGND", "CHASSIS")
        for r, (v, fp, P) in s.P.items():
            if r[0] == "C" and r[1:].isdigit() and r not in fatti and all(rail(n) for n in P.values()): G.setdefault((P["1"], P["2"]), []).append(r)
        x0 = x
        for (a, b), l in G.items():
            l.sort(key=lambda r: int(r[1:])); L = 98 * len(l) + dx
            if x + L > 1580: x, y = x0, y + 130
            s.bank(x, y, a, b, l); x += L
    def bank(s, x, y, a, b, refs, passo=98):
        """condensatori (o altro) in parallelo fra due reti"""
        s.wire((x, y), (x + passo * (len(refs) - 1), y)) if len(refs) > 1 else None; s.wire((x, y + 60), (x + passo * (len(refs) - 1), y + 60)) if len(refs) > 1 else None
        for i, r in enumerate(refs): s.two(r, x + passo * i, y, x + passo * i, y + 60)
        s.testa(a, x, y); s.testa(b, x, y + 60, True)
    def testa(s, n, x, y, giu=False):
        if n in ("AGND", "PGND", "CHASSIS"):
            if giu: s.gnd(x, y, n)
            else: s.label(n, x, y, "u")
        elif n[0] in "+-" and (n[0] == "-") == giu: s.pw(n, x, y)
        else: s.label(n, x, y, "d" if giu else "u")
    def conn(s, ref, x, y, nome=None, lato="r"):
        """connettore con le etichette delle reti"""
        P = s.P[ref][2]; ks = sorted(P, key=int); n = nome or s.val(ref); s.tx(x, y - 22, ref, c="r"); s.tx(x, y - 34, n); h = 20 * len(ks)
        s.ln((x - 14, y - 12), (x + 14, y - 12), (x + 14, y + h - 8), (x - 14, y + h - 8), (x - 14, y - 12)); k = 1 if lato == "r" else -1
        for i, q in enumerate(ks):
            Y = y + 20 * i; X = x + 34 * k; s.tx(x, Y + 4, q, c="p"); s.ln((x + 14 * k, Y), (X, Y))
            if P[q]: s.term(X, Y, ref, q); s.label(P[q], X, Y, lato)
            else: s.tx(X + 14 * k, Y + 4, "n.c.")
    def alim(s, ref, x, y, pins):
        """piedini di alimentazione di un chip"""
        su = [p for p in pins if s.P[ref][2][str(p)][:1] == "+"]; giu = [p for p in pins if p not in su]; w = 26 * max(len(su), len(giu), 2) + 14
        s.ln((x, y), (x + w, y), (x + w, y + 34), (x, y + 34), (x, y)); s.tx(x + w / 2, y + 15, ref, c="r"); s.tx(x + w / 2, y + 28, s.val(ref)[:14], c="p")
        for l, Y, k in ((su, y, -1), (giu, y + 34, 1)):
            for i, p in enumerate(l):
                X = x + 20 + 26 * i; n = s.P[ref][2][str(p)]; s.ln((X, Y), (X, Y + 10 * k)); s.term(X, Y + 10 * k, ref, str(p)); s.tx(X + 7, Y + 9 * k + (0 if k < 0 else 3), str(p), c="p")
                (s.gnd if n == "AGND" else s.pw)(*((X, Y + 10 * k) if n == "AGND" else (n, X, Y + 10 * k)))
        return x + w
    def tp(s, ref, x, y, d="r"):
        n = s.P[ref][2]["1"]; s.p.g.append('<circle class="o" cx="%g" cy="%g" r="4"/>' % (x, y)); s.term(x, y, ref, "1"); s.tx(x, y - 9, ref, c="r"); s.label(n, x, y, d)
    # --- verifica
    def verifica(s):
        nodi = []                                  # [(pagina, insieme di punti/terminali)]
        for ip, p in enumerate(s.pag):
            pts = {(x, y) for x, y, *_ in p.term} | {(x, y) for x, y, _ in p.lab} | {q for w in p.w for q in w}; pa = {q: q for q in pts}
            def f(a):
                while pa[a] != a: a = pa[a]
                return a
            for (a, b) in p.w:
                for q in pts:
                    if min(a[0], b[0]) <= q[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= q[1] <= max(a[1], b[1]): pa[f(q)] = f(a)
            G = {}
            for x, y, r, k in p.term: G.setdefault(f((x, y)), [set(), []])[1].append((r, k))
            for x, y, n in p.lab: G.setdefault(f((x, y)), [set(), []])[0].add(n)
            for q, (l, t) in G.items():
                nodi.append([p.t, l, t, q])
            conta = {}
            for a, b in p.w:
                for q in (a, b): conta[q] = conta.get(q, 0) + 1
            for x, y, *_ in p.term: conta[(x, y)] = conta.get((x, y), 0) + 1
            for q in list(conta):
                n = conta[q] + sum(1 for a, b in p.w if q not in (a, b) and min(a[0], b[0]) <= q[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= q[1] <= max(a[1], b[1])) * 2
                if n >= 3: p.g.append('<circle class="j" cx="%g" cy="%g" r="3"/>' % q)
        err, rete = [], [None] * len(nodi)
        for i, (t, l, T, q) in enumerate(nodi):
            c = set(l) | {s.P[r][2].get(k, "PIEDINO?") for r, k in T if k != "?"}
            if len(c) > 1: err.append("corto o etichetta sbagliata in «%s» a %s: %s con %s" % (t, q, sorted(c), T))
            elif c: rete[i] = c.pop()
        dove = {}
        for i, (_, _, T, _) in enumerate(nodi):
            for r, k in T:
                if k == "?": dove.setdefault(r, []).append(i)
        for r, l in dove.items():
            if len(l) != 2: err.append("%s disegnato %d volte" % (r, len(l) / 2))
        cambia = True
        while cambia:
            cambia = False
            for r, l in dove.items():
                if len(l) != 2: continue
                v = list(s.P[r][2].values())
                for a, b in (l, l[::-1]):
                    if rete[a] is not None and rete[b] is None and rete[a] in v:
                        z = v[:]; z.remove(rete[a]); rete[b] = z[0]; cambia = True
        for r, l in dove.items():
            if len(l) == 2 and sorted(str(rete[i]) for i in l) != sorted(s.P[r][2].values()): err.append("%s: disegno %s, scheda %s" % (r, [rete[i] for i in l], list(s.P[r][2].values())))
        senza = {}
        for i, (t, l, T, q) in enumerate(nodi):
            if rete[i] is None: err.append("nodo senza nome in «%s»: %s" % (t, T))
            if not l: senza.setdefault(rete[i], []).append((t, q))
        for n, v in senza.items():
            tot = sum(1 for x in rete if x == n)
            if tot > 1: err.append("rete %s spezzata: %d parti, %s senza etichetta" % (n, tot, v))
        fatti = [(r, k) for _, _, T, _ in nodi for r, k in T if k != "?"]
        for k in set(fatti):
            if fatti.count(k) > 1: err.append("piedino disegnato due volte: %s.%s" % k)
        for r, (v, fp, P) in s.P.items():
            if r in dove: continue
            m = [k for k, n in P.items() if n and (r, k) not in fatti]
            if m: err.append("mancano %s (%s) piedini %s = %s" % (r, v, m, [P[k] for k in m]))
        return err, sum(len(T) for _, _, T, _ in nodi)
    def scrivi(s):
        err, n = s.verifica()
        if err: print(s.nome, "NON PASSA:", len(err)); print("\n".join(err[:40]))
        W, H = 1600, 1040; css = "@page{size:420mm 273mm;margin:0}body{margin:0}svg{display:block;width:420mm;height:273mm;break-after:page}.s,.w{fill:none;stroke:#111;stroke-width:1.5}.w{stroke-width:1.3}.d{fill:none;stroke:#111;stroke-width:1;stroke-dasharray:3 3}.e{fill:#fff;stroke:#111;stroke-width:1}.o{fill:#fff;stroke:#111;stroke-width:1.3}.j{fill:#111}text{font-family:Helvetica,Arial,sans-serif;fill:#111}.v{font-size:11.5px}.r{font-size:12px;font-weight:bold}.n{font-size:11.5px}.p{font-size:9px;fill:#444}.T{font-size:24px;font-weight:bold}.S{font-size:13.5px}"
        o = []
        for i, p in enumerate(s.pag):
            nota = "".join('<text class="S" x="40" y="%d">%s</text>' % (72 + 18 * j, html.escape(r)) for j, r in enumerate(p.nota.split("\n"))) if p.nota else ""
            o.append('<svg viewBox="0 0 %d %d"><rect x="14" y="14" width="%d" height="%d" class="s"/><text class="T" x="40" y="48">%s</text>%s%s<text class="S" x="%d" y="%d" text-anchor="end">%s · sheet %d of %d · checked pin by pin against the PCB netlist</text></svg>' % (W, H, W - 28, H - 28, html.escape(p.t), nota, "".join(p.g), W - 30, H - 26, html.escape(s.titolo), i + 1, len(s.pag)))
        f = os.path.join(Q, s.nome); open(f + ".html", "w").write("<!doctype html><meta charset=utf-8><title>%s</title><style>%s</style>%s" % (html.escape(s.titolo), css, "".join(o)))
        subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--mute-audio", "--no-pdf-header-footer", "--user-data-dir=" + os.environ.get("TMPDIR", "/tmp") + "/chrome-schemi", "--print-to-pdf=" + f + ".pdf", "file://" + os.path.abspath(f + ".html")], check=True, capture_output=True, timeout=90); os.remove(f + ".html")
        if not err: print(s.nome, "PASSA: %d piedini, %d pezzi, %d pagine" % (n, len(s.P), len(s.pag)))
        return not err
