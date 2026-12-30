"""Pezzi in comune dei fogli di collaudo di MOLLY e AEROL: piedini letti dalla scheda, mappa, tabelle, stampa in PDF."""
import math, os, re, subprocess, sys
Q = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(Q, "..", "..")
sys.path[:0] = [os.path.join(R, "pcb", "tools")]
from sexpr import parse
def piedini(f):
    """{sigla.piedino: (x, y, rete, tipo)} in mm dal bordo della scheda"""
    P = {}
    for e in parse(open(os.path.join(R, f)).read()):
        if not (isinstance(e, list) and e[0] == "footprint"): continue
        L = [x for x in e if isinstance(x, list)]; ref = next(x[2] for x in L if x[0] == "property" and x[1] == "Reference")
        at = [float(z) for z in next(x for x in L if x[0] == "at")[1:]] + [0.]; r = math.radians(at[2])
        for p in L:
            if p[0] != "pad" or p[1] == "": continue
            q = {z[0]: z[1:] for z in p if isinstance(z, list)}
            if "net" in q:
                x, y = float(q["at"][0]), float(q["at"][1])
                P[ref + "." + p[1]] = (at[0] + x * math.cos(r) + y * math.sin(r) - 50, at[1] - x * math.sin(r) + y * math.cos(r) - 50, q["net"][-1], p[2])
    return P
def controlla(PAD, punti):
    """i punti da toccare devono avere la rete attesa ed essere fori, non piazzole"""
    for p, n in punti: assert PAD[p][2] == n and PAD[p][3] == "thru_hole", (p, n, PAD[p])
def mappa(PAD, bordo, vista, punti, conn, viti=(), sotto=(), k=1):
    """punti: {lettera: (piedino, dx, dy)}; conn: [(primo, ultimo, scritta, dx, dy)]; k ingrandisce le scritte"""
    s = ['<svg viewBox="%s"><path class="b" d="%s"/>' % (vista, bordo)]; f = lambda m: ' style="font-size:%.1fpx"' % (m * k)
    for a, b, t, dx, dy in conn:
        x = sorted((PAD[a][0], PAD[b][0])); y = sorted((PAD[a][1], PAD[b][1])); m = 3
        s.append('<rect class="c" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/><text class="n"%s x="%.1f" y="%.1f">%s</text>' % (x[0] - m, y[0] - m, x[1] - x[0] + 2 * m, y[1] - y[0] + 2 * m, f(3.3), sum(x) / 2 + dx, sum(y) / 2 + dy, t))
    for p, t, dx, dy in viti:
        x, y = PAD[p][:2]; s.append('<rect class="t" x="%.1f" y="%.1f" width="9" height="5"/><text class="n"%s x="%.1f" y="%.1f">%s</text>' % (x - 4.5, y - 2.5, f(3.3), x + dx, y + dy, t))
    for p, t, y in sotto: s.append('<text class="n"%s x="%.1f" y="%.1f">%s</text>' % (f(3.3), PAD[p][0], y, t))
    for l, (p, dx, dy) in punti.items():
        x, y = PAD[p][:2]; s.append('<line class="l" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/><circle class="p" cx="%.1f" cy="%.1f" r="%.1f"/><circle class="k" cx="%.1f" cy="%.1f" r="%.1f"/><text class="s"%s x="%.1f" y="%.1f">%s</text>' % (x, y, x + dx, y + dy, x, y, 1.1 * k, x + dx, y + dy, 3 * k, f(4), x + dx, y + dy + 1.4 * k, l))
    return "".join(s) + "</svg>"
def tab(righe, testa=("", "Che cosa misuri", "Dove metti i puntali", "Numero giusto", "Se non torna")):
    return "<table><tr>" + "".join("<th>%s</th>" % x for x in testa) + "</tr>" + "".join("<tr>" + "".join("<td>%s</td>" % x for x in ("<i class=q></i>",) + r) + "</tr>" for r in righe) + "</table>"
o = "<i class=q></i>"
CSS = """@page{size:A4;margin:10mm 11mm}*{box-sizing:border-box}body{font:9pt/1.3 Helvetica,Arial,sans-serif;color:#111;margin:0 auto;max-width:188mm}
h1{font-size:16pt;margin:0 0 1mm}h2{font-size:10.5pt;margin:3mm 0 1mm;border-top:1.2pt solid #111;padding-top:1.2mm;break-after:avoid}p{margin:0 0 1.2mm}
table{width:100%;border-collapse:collapse;font-size:8.4pt}td,th{border-bottom:.5pt solid #999;padding:.9mm 1.2mm;text-align:left;vertical-align:top}th{font-size:7.6pt}tr{break-inside:avoid}
td:first-child{width:6mm}.q{display:inline-block;width:3.4mm;height:3.4mm;border:.8pt solid #111}.stop{border:1.4pt solid #111;padding:1.6mm 2mm;margin:1.5mm 0}
svg{width:100%;display:block}.b{fill:#f4f4f4;stroke:#111;stroke-width:.6}.c,.t{fill:#fff;stroke:#555;stroke-width:.4}.t{fill:#ddd}.n{text-anchor:middle}
.p,.k{fill:#111}.s{font-weight:bold;fill:#fff;text-anchor:middle}.l{stroke:#111;stroke-width:.4}.pg{break-before:page}ol{margin:0;padding-left:5mm}li{margin-bottom:.8mm}small{font-size:7.6pt}.due{display:grid;grid-template-columns:78mm 1fr;gap:4mm;align-items:start}"""
def stampa(nome, titolo, corpo):
    f = os.path.join(Q, nome + ".html"); open(f, "w").write('<!doctype html><html lang="it"><meta charset="utf-8"><title>%s</title><style>%s</style><h1>%s</h1>%s</html>' % (titolo, CSS, titolo, corpo))
    pdf = f[:-4] + "pdf"; subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--mute-audio", "--no-pdf-header-footer", "--user-data-dir=" + os.environ.get("TMPDIR", "/tmp") + "/chrome-collaudo-" + nome, "--print-to-pdf=" + pdf, "file://" + f], check=True, capture_output=True, timeout=90)
    print(pdf, len(re.findall(rb"/Type\s*/Page\b", open(pdf, "rb").read())), "pagine")
