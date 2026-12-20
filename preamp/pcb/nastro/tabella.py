"""Scheda contro riferimento: livello (dB), THD e armoniche 2-3 dai log di simula.py."""
import glob, os, re, math
H = os.path.dirname(os.path.abspath(__file__))
def leggi(f):
    t = open(f, "rb").read().replace(b"\0", b"").decode("latin1"); rm = {}
    b = t[t.index("Measurement: rm"):] if "Measurement: rm" in t else ""
    rms = [float(x) for x in re.findall(r"^\s+\d+\s+([-\d.e+]+)\s", b, re.M)][:2]
    thd = [float(x) for x in re.findall(r"Partial Harmonic Distortion:\s*([\d.e+-]+)%", t)]
    arm = re.findall(r"^\s+([23])\s+\S+\s+\S+\s+([\d.e+-]+)", t, re.M)
    return [(20 * math.log10(r * math.sqrt(2) / a), h, *(100 * float(x[1]) for x in arm[2 * i:2 * i + 2])) for i, (r, a, h) in enumerate(zip(rms, (.549, 1.735), thd))]
for f in sorted(glob.glob(H + "/*-growl-*.log") + glob.glob(H + "/*-nastro-*.log"), key=lambda x: (os.path.basename(x)[4:], x)):
    print("%-24s" % os.path.basename(f)[:-4], "  |  ".join("%+5.1f dB THD %5.1f%% H2 %5.1f H3 %5.1f" % x for x in leggi(f)) or "NIENTE")
