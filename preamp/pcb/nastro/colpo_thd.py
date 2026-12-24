"""Distorsione e bassi sotto i medi, scheda di oggi contro i rimedi: <python di KiCad> colpo_thd.py <cartella> scrive thd-*.cir e duo-*.cir;
python3 colpo_thd.py <cartella> tabella legge i log. Ordine dei casi: 0 dBu meta' e massimo, +10 dBu meta' e massimo.
duo: 50 Hz a 0 dBu da soli e sotto 1 kHz a +10 dBu; si legge quanto scendono i 50 Hz."""
import glob, os, re, sys
D = sys.argv[1]
PASSI = [".param amp=1 tn=1 k=1", ".step param k 1 4 1", ".param amp=table(k,1,1.0954,2,1.0954,3,3.464,4,3.464) tn=table(k,1,.5,2,1,3,.5,4,1)"]
if sys.argv[-1] != "tabella":
    import colpo as c
    for nome in ("oggi", "c11-10u", "inc-220n", "inc-100n", "inc-47n"):
        n = c.RIM[nome] + PASSI[1:]
        for f in (50, 120, 500, 3000, 12000):
            T = 1.6 if f < 200 else .6
            c.scrivi("thd-%s-%d" % (nome, f), n + ["Vi IN 0 SINE(0 {amp} %d)" % f, ".tran 0 %g %g %g" % (T, T - max(2 / f, .02) * 1.01, 1 / (f * 200)), ".four %d 8 V(OUT)" % f])
        for q in (0, 1.0954, 3.464):
            m = c.RIM[nome] + [".param tn=1", ".step param tn LIST .5 1"]
            c.scrivi("duo-%s-%g" % (nome, q), m + ["Bi IN 0 V=1.0954*sin(314.1593*time)+%g*sin(6283.185*time)" % q, ".tran 0 1.6 1.4 5u", ".four 50 5 V(OUT)"])
else:
    for f in sorted(glob.glob(D + "/thd-*.log") + glob.glob(D + "/duo-*.log"), key=lambda x: (x.split("-")[-1], x)):
        t = open(f, "rb").read().replace(b"\0", b"").decode("latin1")
        r = []
        for b in t.split("N-Period")[1:]:
            a1 = float(re.search(r"^\s+1\s+\S+\s+(\S+)", b, re.M)[1]); h = [100 * float(re.search(r"^\s+%d\s+\S+\s+\S+\s+(\S+)" % k, b, re.M)[1]) for k in (2, 3)]
            p = float(re.search(r"Partial Harmonic Distortion:\s*([\d.e+-]+)%", b)[1]); r.append("%6.3f V %5.2f%% H2 %5.2f H3 %5.2f" % (a1, p, *h))
        print("%-20s" % os.path.basename(f)[:-4], " | ".join(r))
