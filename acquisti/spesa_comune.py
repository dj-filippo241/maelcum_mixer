"""Lista d'acquisto unica di FLETCHER, MOLLY MILLIONS e AEROL, una copia ciascuna, senza scorta.
Uso: python3 acquisti/spesa_comune.py   (prima si rigenerano i bom.csv e preamp/lista-spesa.csv)
Esce acquisti/spesa-comune.csv. Unisce i pezzi con stesso valore e stesso formato; l'1 % vale anche dove il valore e'
scritto senza tolleranza, lo 0,1 % resta a parte."""
import collections, csv, os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SIGLA = {"FLETCHER": "F", "MOLLY": "M", "AEROL": "A"}


def valore(v, f):
    v = v.strip()
    if f.startswith(("R_", "Potentiometer")):
        v = re.sub(r" 1%$", "", v)
        v = re.sub(r"^(\d+)([kM])(\d+)\b", r"\1.\3\2", v)
    if f.startswith("C_") and not re.search("film|C0G", v): v = re.sub(r"( \d+V)? X7R$", "", v) + " X7R"
    return v


def formato(f):
    if "JST_XH" in f: return "JST XH %d vie" % int(re.search(r"1x(\d+)", f)[1])
    return re.sub(r"(_3\.9x.*|_L?P[\d.]+mm.*|_\d{4}Metric|_L[\d.]+mm.*)", "", f)


t = collections.defaultdict(collections.Counter)
def metti(m, q, v, f):
    if f.startswith(("MountingHole", "PinHeader")): return
    g = formato(f); t[("connettore + spina" if g.startswith("JST") else valore(v, f), g)][m] += int(q)
for m, d in (("FLETCHER", "lickshot"), ("MOLLY", "molly")):
    for r in csv.DictReader(open(os.path.join(R, "pcb", d, "bom.csv")), delimiter=";"): metti(m, r["quantita"], r["valore"], r["impronta"])
for r in csv.DictReader(open(os.path.join(R, "preamp", "lista-spesa.csv")), delimiter=";"):
    if r["dove"] != "fuori dalle schede":
        f = r["formato"]; metti("AEROL", r["quantita"], r["valore"], f)
with open(os.path.join(R, "acquisti", "spesa-comune.csv"), "w", newline="") as h:
    w = csv.writer(h, delimiter=";"); w.writerow("totale valore formato FLETCHER MOLLY AEROL macchine".split())
    for (v, f), c in sorted(t.items(), key=lambda x: (-len(x[1]), x[0][1], x[0][0])):
        w.writerow([sum(c.values()), v, f] + [c[m] or "" for m in SIGLA] + ["".join(SIGLA[m] for m in SIGLA if c[m])])
for m in SIGLA:
    voci = [c for c in t.values() if c[m]]; com = [c for c in voci if len(c) > 1]
    print("%-9s %3d tipi, %3d in comune (%d %%)" % (m, len(voci), len(com), 100 * len(com) / len(voci)))
print("somma dei tipi %d, tipi da comprare %d" % (sum(len(c) for c in t.values()), len(t)))
print("solo MOLLY:", "; ".join("%s [%s]" % k for k, c in t.items() if set(c) == {"MOLLY"}))
print("solo FLETCHER:", "; ".join("%s [%s]" % k for k, c in t.items() if set(c) == {"FLETCHER"}))
print("F+M ma non A:", "; ".join("%s [%s]" % k for k, c in t.items() if set(c) == {"FLETCHER", "MOLLY"}))
