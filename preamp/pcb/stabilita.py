"""Margine di fase di ogni op-amp delle schede del PREAMP, con la capacita' d'ingresso che sim/lib/opamp-audio.inc non ha.
Uso: <python di KiCad> preamp/pcb/stabilita.py [schede]
Legge i collegamenti dagli script delle schede. Apre un anello alla volta, gli altri restano chiusi. Colonne: senza e coi 10 pF.
Modello lineare: guadagno-banda 16 MHz (OPA1679; OPA1612 40), secondo polo a 40 MHz [assunto], 8 pF fra i due ingressi e verso massa
(6 comuni, 2 differenziali), 4 pF di pista su ogni ingresso, interruttori chiusi 70 ohm con 15 pF per lato, pot a meta' o a fondo corsa.
Diodi, JFET e capacita' dei cavi esclusi: non sostituisce l'oscilloscopio."""
import cmath, importlib.util, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
CP = float(os.environ.get("PISTA", "4")) * 1e-12; F2 = float(os.environ.get("F2", "40")) * 1e6
POT = {"io": [("VD", "VW", "VB")], "growl": [("DDG", "DWG", "AGND"), ("GLOW", "GLW", "GLB")], "nastro": [("DTP", "DWT", "AGND"), ("LSP", "LSN", "LSN")],
       "cella-eq": [("AGND", "GW", "DQ")], "kill": [], "taglio": []}
def num(v):
    v = v.split()[0]; q = re.match(r"^(\d+)([kRMnup])(\d+)$", v); v = q[1] + "." + q[3] + q[2] if q else v
    m = re.match(r"^([\d.]+)([kRMnup]?)", v); return float(m[1]) * {"k": 1e3, "M": 1e6, "n": 1e-9, "u": 1e-6, "p": 1e-12}.get(m[2], 1)
def risolvi(M, b, vuole):      # eliminazione sparsa con pivot di Markowitz sulla diagonale non serve: pivot massimo di colonna
    n = len(M); M = [dict(r) for r in M]; ordine = []
    usate = set()
    for c in sorted(range(n), key=lambda c: sum(c in r for r in M)):
        cand = [i for i in range(n) if i not in usate and abs(M[i].get(c, 0)) > 0]; mx = max(abs(M[i][c]) for i in cand)
        p = min((i for i in cand if abs(M[i][c]) >= 1e-3 * mx), key=lambda i: len(M[i])); usate.add(p); ordine.append((c, p)); P = M[p]
        for i in cand:
            if i == p: continue
            k = M[i].pop(c) / P[c]
            for j, x in P.items():
                if j != c: M[i][j] = M[i].get(j, 0) - k * x
            b[i] -= k * b[p]
    x = [0] * n
    for c, p in reversed(ordine): x[c] = (b[p] - sum(v * x[j] for j, v in M[p].items() if j != c)) / M[p][c]
    return x
def analizza(nome, m, pos, con):
    MASSA = {"AGND", "+18V", "-18V", "+4V5", "-4V5", "CHASSIS"}; Y = []; OA = []
    for p in m.d.parts:
        N = {str(k): v for k, v in p.nets.items()}; a = list(N.values())
        if p.ref[0] in "RC" and p.ref[:2] != "RV" and p.ref[0] != "K" and len(a) == 2:
            if (p.note or "").startswith("stabilita'") and not con: continue
            Y.append((p.ref[0], a[0], a[1], num(p.value)))
        elif p.ref[:2] == "RV": Y.append(("R", N["1"], N["2"], num(p.value) / 2)); Y.append(("R", N["2"], N["3"], num(p.value) / 2))
        elif p.ref[:2] == "FB": Y.append(("R", a[0], a[1], 10))
        elif p.value.startswith("CD74HC4053"):
            for c, k in (("14", "13"), ("15", "1"), ("4", "3")):
                if N[c] != "AGND": Y += [("R", N[c], N[k], 70.0), ("C", N[c], "AGND", 15e-12), ("C", N[k], "AGND", 15e-12)]
        elif p.value.startswith(("OPA165", "OPA167")): OA += [(p.ref + s, *(N[i] for i in k), 16e6 if "167" in p.value else 18e6) for s, k in zip("ABCD", (("3", "2", "1"), ("5", "6", "7"), ("10", "9", "8"), ("12", "13", "14")))]
        elif p.value.startswith("OPA161"): OA += [(p.ref + s, *(N[i] for i in k), 40e6) for s, k in zip("AB", (("3", "2", "1"), ("5", "6", "7")))]
    for a, w, b in POT[nome]: Y += [("R", a, w, 1e4 * (1 - pos) + 1), ("R", w, b, 1e4 * pos + 1)]
    for _, p, q, o, _ in OA: Y += [("C", p, "AGND", 6e-12 + CP), ("C", q, "AGND", 6e-12 + CP), ("C", p, q, 2e-12)]
    nodi = sorted({x for y in Y for x in y[1:3]} - MASSA); ix = {n: i for i, n in enumerate(nodi)}; ris = {}
    def anello(k, f):
        s = 2j * math.pi * f; M = [{i: 1e-12 + 0j} for i in range(len(nodi))]; b = [0j] * len(nodi)
        for t, a, c, v in Y:
            y = 1 / v if t == "R" else s * v
            for u, w in ((a, c), (c, a)):
                if u in ix:
                    M[ix[u]][ix[u]] += y
                    if w in ix: M[ix[u]][ix[w]] = M[ix[u]].get(ix[w], 0) - y
        A = lambda g: 1 / ((1e-6 + s / (2 * math.pi * g)) * (1 + s / (2 * math.pi * F2)))
        for j, (_, p, q, o, g) in enumerate(OA):
            if o not in ix: continue
            r = {ix[o]: 1 + 0j}
            if j == k: b[ix[o]] = 1
            else:
                if p in ix: r[ix[p]] = r.get(ix[p], 0) - A(g)
                if q in ix: r[ix[q]] = r.get(ix[q], 0) + A(g)
                b[ix[o]] = 0
            M[ix[o]] = r
        x = risolvi(M, b, None); _, p, q, o, g = OA[k]
        return A(g) * ((x[ix[q]] if q in ix else 0) - (x[ix[p]] if p in ix else 0))
    for k, (r, p, q, o, g) in enumerate(OA):
        if p == "AGND" and q == o: continue        # riserva
        lo, hi = 1e5, 8e7                          # ultimo incrocio a guadagno 1
        fs = [lo * (hi / lo) ** (i / 24) for i in range(25)]; T = [abs(anello(k, f)) for f in fs]
        inc = [i for i in range(24) if T[i] > 1 >= T[i + 1]]
        if not inc: ris[r + " " + q] = None; continue
        pm = []
        for i in inc:
            a, b = fs[i], fs[i + 1]
            for _ in range(9):
                c = math.sqrt(a * b); a, b = (c, b) if abs(anello(k, c)) > 1 else (a, c)
            pm.append(180 + math.degrees(cmath.phase(anello(k, a))))
        ris[r + " " + q] = min(x - 360 if x > 180 else x for x in pm)
    return ris
if __name__ == "__main__":
    peggio = 999
    for nome in sys.argv[1:] or POT:
        sys.path.insert(0, os.path.join(H, nome)); sys.modules.pop("valori", None)
        sp = importlib.util.spec_from_file_location("s", os.path.join(H, nome, nome + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        for pos in ((.5, 1.0) if POT[nome] else (.5,)):
            a, b = (analizza(nome, m, pos, c) for c in (False, True))
            for k in a:
                f = lambda x: "  --" if x is None else "%4.0f" % x
                print("%-9s pot %.1f  %-11s senza %s  con %s gradi" % (nome, pos, k, f(a[k]), f(b[k])))
                if b[k] is not None: peggio = min(peggio, b[k])
    print("margine peggiore coi 10 pF: %.0f gradi" % peggio); sys.exit(peggio < 45)
