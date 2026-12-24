"""Legge i log di colpo.py: python3 colpo_tab.py <cartella> [parola]"""
import glob, os, re, sys
def mis(f):
    t = open(f, "rb").read().replace(b"\0", b"").decode("latin1"); d = {}
    for m in re.finditer(r"Measurement: (\w+)\r?\n.*\n((?:\s+\d+\t.*\n?)+)", t):
        d[m[1]] = [x.split("\t")[1] for x in m[2].strip().split("\n")]
    return d
def dec(x):
    m = re.match(r"\(?([-\d.e+]+)", x); return float(m[1])
if __name__ == "__main__":
    for f in sorted(glob.glob(sys.argv[1] + "/colpo-*.log")):
        if len(sys.argv) > 2 and not re.search(sys.argv[2], f): continue
        d = mis(f); print(os.path.basename(f)[6:-4])
        for k, v in d.items(): print("   %-7s" % k, "  ".join("%9.3f" % dec(x) for x in v))
