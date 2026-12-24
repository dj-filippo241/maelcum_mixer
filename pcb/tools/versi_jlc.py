"""Verso e piedinatura dei pezzi polarizzati: impronta KiCad contro catalogo pubblico JLCPCB/EasyEDA.
Uso: python3 pcb/tools/versi_jlc.py <cartella cache> <bom-jlc.csv>=<scheda.kicad_pcb>[,<scheda>...] ...
Per ogni codice stampa i gradi da aggiungere alla rotazione KiCad (JLC numerato come KiCad) e i nomi dei piedini delle due parti."""
import csv, json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexpr import parse
def catalogo(c, cache):
    p = os.path.join(cache, c + ".json")
    if not os.path.exists(p) or os.path.getsize(p) < 500: subprocess.run(["curl", "-s", "--max-time", "25", "-o", p, "https://easyeda.com/api/products/%s/components?version=6.5.42" % c])
    r = json.load(open(p))["result"]; nomi = {}
    for s in r["dataStr"]["shape"]:
        if s.startswith("P~"):
            seg = s.split("^^"); nomi[seg[4].split("~")[4]] = seg[3].split("~")[4]
    P = []
    for s in r["packageDetail"]["dataStr"]["shape"]:
        if s.startswith("PAD~"): f = s.split("~"); P.append((f[8], float(f[2]) * .254, float(f[3]) * .254))
    return P, nomi, r["title"]
def centra(P):
    x = [p[1] for p in P]; y = [p[2] for p in P]; cx, cy = (min(x) + max(x)) / 2, (min(y) + max(y)) / 2
    return [(n, a - cx, b - cy) for n, a, b in P]
def gira(P, g):
    r = math.radians(g); return [(n, x * math.cos(r) + y * math.sin(r), -x * math.sin(r) + y * math.cos(r)) for n, x, y in P]
def errore(A, B):  # A, B: [(numero, x, y)]
    e = 0
    for n, x, y in A:
        d = [math.hypot(x - a, y - b) for m, a, b in B if m == n]
        if not d: return None
        e = max(e, min(d))
    return e
def impronte(pcb):
    o = {}
    for e in parse(open(pcb).read()):
        if isinstance(e, list) and e[0] == "footprint":
            L = [x for x in e if isinstance(x, list)]; ref = next(x[2] for x in L if x[0] == "property" and x[1] == "Reference"); at = [float(z) for z in next(x for x in L if x[0] == "at")[1:]] + [0.]
            P, N = [], {}
            for p in L:
                if p[0] != "pad" or p[1] == "": continue
                q = {z[0]: z[1:] for z in p if isinstance(z, list)}; P.append((str(p[1]), float(q["at"][0]), float(q["at"][1])))
                N[str(p[1])] = (q.get("pinfunction") or [""])[0]
            o[ref] = (e[1].split(":")[-1], P, N)
    return o
if __name__ == "__main__":
    visti = set()
    for a in sys.argv[2:]:
        bom, schede = a.split("="); I = {}
        for s in schede.split(","): I.update(impronte(s))
        for r in csv.DictReader(open(bom)):
            fp, c = r["Footprint"], r["LCSC Part #"]
            if fp.startswith(("R_0", "R_1", "C_0", "C_1", "C_Rect")) or (fp, c) in visti: continue
            visti.add((fp, c)); refs = r["Designator"].split(","); k = next((I[x] for x in refs if x in I), None) or next((v for v in I.values() if v[0] == fp or v[0].startswith((fp + "_", fp + "-"))), None)
            if not k: print("?", c, fp, "impronta non trovata"); continue
            try: P, nomi, tit = catalogo(c, sys.argv[1])
            except Exception as e: print("?", c, fp, r["Comment"], "catalogo:", type(e).__name__); continue
            A = centra(k[1]); E = [(errore(A, gira(centra(P), -g)), g) for g in (0, 90, 180, 270)]; E = [x for x in E if x[0] is not None]
            m = min(E) if E else (None, None)
            print("%-9s %-22s %-34s gira %s (scarto %s) | KiCad %s | JLC %s" % (c, r["Comment"][:22], fp[:34], m[1], m[0] and round(m[0], 2), dict(sorted(k[2].items())) if len(k[2]) < 9 else "%d pin" % len(k[2]), nomi if len(nomi) < 9 else "%d pin" % len(nomi)))
