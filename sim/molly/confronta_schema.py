"""Ogni R e C della parte davanti simulata (*.inc) deve stare nello schema di molly.py fra gli stessi nodi, e viceversa.
Uso: Python di KiCad, sim/molly/confronta_schema.py"""
import os, re, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, "..", "..", "pcb", "molly"))
from molly import d
NODI = {"vdd": "+9V", "0": "AGND", "le": "LEM", "ve": "VEM", "rn": "RECN", "ro": "RECO", "hw": "HALF", "tn": "TRN", "sin": "SINE",
        "sumn": "SUMC", "vref1": "VREF1"}
def val(s):
    s = s.split()[0].lower().replace("meg", "M").replace("1m", "1M") if not s.startswith("{") else s
    m = re.fullmatch(r"([\d.]+)([knupM]?)([\d]*)", s)
    if not m: return s
    return round(float(m[1] + ("." + m[3] if m[3] else "")) * {"": 1, "k": 1e3, "M": 1e6, "n": 1e-9, "u": 1e-6, "p": 1e-12}[m[2]], 15)
sim = set(); BLOCCHI = ("VELOCITA:", "RAMPA", "ONDE:", "ONDA,", "VOCE:")
for f in ("lfo.inc", "voce.inc"):
    for l in open(os.path.join(Q, f)):
        t = l.split()
        if t and t[0][0] in "RC" and not t[3].startswith("{"):
            a, b = (NODI.get(x, x.upper()) for x in t[1:3]); sim.add((t[0][0], frozenset((a, b)), val(t[3])))
sch = set()
for p in d.parts:
    if p.ref[0] in "RC" and p.ref[1].isdigit() and p.block.startswith(BLOCCHI):
        n = frozenset(p.nets.values())
        if n != {"+9V", "AGND"} and "VMIDA" not in n: sch.add((p.ref[0], n, val(p.value)))
fuori = [x for x in sim ^ sch]
for x in sorted(fuori, key=str): print("solo", "simulazione" if x in sim else "schema", x[0], sorted(x[1]), x[2])
print("%d pezzi uguali, %d diversi" % (len(sim & sch), len(fuori)))
