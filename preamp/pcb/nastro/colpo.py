"""NASTRO: rimedi contro il residuo di colpo, dai collegamenti veri della scheda (simula.py). Todo 641.
Uso: <python di KiCad> colpo.py <cartella di lavoro> : scrive i netlist colpo-<rimedio>-<prova>.cir. Poi LTspice e colpo_tab.py.
Il colpo si misura col passa-basso a 30 Hz (Butterworth a 4 poli) su OUT: quello che muove i coni senza essere musica.
OUT vale il doppio del segnale nominale solo dentro la GROWL: a 0 dBu fuori, 1,0954 V di picco."""
import os, re, sys
import simula as s
DOVE = sys.argv[1] if len(sys.argv) > 1 else "."
def cambia(n, a, b, v):     # valore nuovo al pezzo fra a e b
    q = 0; r = []
    for x in n:
        w = x.split()
        if len(w) == 4 and x[0] in "RC" and {w[1], w[2]} == {a, b}: x = " ".join(w[:3] + [v]); q += 1
        r.append(x)
    assert q == 1, (a, b, q); return r
def serie(n, a, b, v):      # condensatore in serie alla resistenza fra a e b, dal lato a
    q = 0; r = []
    for x in n:
        w = x.split()
        if len(w) == 4 and x[0] == "R" and w[1] == a and w[2] == b: r += ["Cser%s %s %sX %s" % (a, a, a, v), " ".join([w[0], a + "X", b, w[3]])]; q += 1
        else: r.append(x)
    assert q == 1, (a, b, q); return r
B = [x for x in s.BASE if not x.startswith("VP ")] + ["VP vp 0 17", ".param mf=1 tg=0"]
SCHEDA = B
B = [x.replace("LTAP", "LTAC").replace(" LTP ", " 0 ") for x in B if not x.startswith(("RnPT", "Cn_C24", "Cn_C25", "Rn_R46"))]   # la scheda prima dei ponti
def piedi(n, v):            # condensatore sotto le tre resistenze di massa della de-enfasi: in continua guadagno 1
    r = []
    for x in n:
        w = x.split()
        if len(w) == 4 and re.match(r"ND[345]N$", w[1]) and w[2] == "0": r += ["%s %s %sX %s" % (w[0], w[1], w[1], w[3]), "Cp%s %sX 0 %s" % (w[1], w[1], v)]
        else: r.append(x)
    return r
RIM = {"oggi": B, "c11-10u": cambia(B, "LDRAIN", "LTAC", "10u"), "c11-470n": cambia(B, "LDRAIN", "LTAC", "470n"), "c11-220n": cambia(B, "LDRAIN", "LTAC", "220n"),
  "diff-1u": serie(B, "DSEL", "DTP", "1u"), "diff-470n": serie(B, "DSEL", "DTP", "470n"), "piedi-1u": piedi(B, "1u"),
  "diff-c11-470n": serie(cambia(B, "LDRAIN", "LTAC", "470n"), "DSEL", "DTP", "470n")}
def incrocio(n, c, r, c2=None):   # C11 = c e, per i bassi che C11 toglie, LSP (prima del transistor) nel + di U5B con r e c2: i due filtri si completano
    m = [x.replace(" 0 LTN NWN ", " LTP LTN NWN ") for x in cambia(n, "LDRAIN", "LTAC", c)]
    return m + ["Rinc LSP LTP " + r, "Cinc LTP 0 " + (c2 or c)]
RIM.update({"inc-220n": incrocio(B, "220n", "60.4k"), "inc-100n": incrocio(B, "100n", "60.4k"), "inc-47n": incrocio(B, "47n", "60.4k")})
RIM.update({"ponti-chiusi": SCHEDA, "ponti-aperti": [x.replace("pt=1", "pt=0") for x in SCHEDA]})
def jf(n, beta, vto): return ["\n".join(".model NJ310 NJF(Beta=%s Vto=%s Lambda=6m Cgs=25p Cgd=4p Is=10f)" % (beta, vto) if y.startswith(".model NJ310") else y for y in x.split("\n")) for x in n]
AP = RIM["ponti-aperti"]
RIM.update({"toll-c24su": [x.replace("Cn_C24 LDRAIN LTAC 100n", "Cn_C24 LDRAIN LTAC 105n").replace("Cn_C25 LTP 0 100n", "Cn_C25 LTP 0 95n").replace("LTP 62k", "LTP 61.4k") for x in AP],
  "toll-c24giu": [x.replace("Cn_C24 LDRAIN LTAC 100n", "Cn_C24 LDRAIN LTAC 95n").replace("Cn_C25 LTP 0 100n", "Cn_C25 LTP 0 105n").replace("LTP 62k", "LTP 62.6k") for x in AP],
  "jfet1-chiusi": jf(SCHEDA, "6m", -2), "jfet1-aperti": jf(AP, "6m", -2), "jfet2-chiusi": jf(SCHEDA, "1.42m", -6.5), "jfet2-aperti": jf(AP, "1.42m", -6.5)})
F30 = ["Ef1 q0 0 OUT 0 1", "Rf1 q0 q1 5305", "Rf2 q1 q2 5305", "Cf1 q1 Q3 1.0824u", "Cf2 q2 0 0.9239u", "Ef2 Q3 0 q2 0 1",
       "Rf3 Q3 q4 5305", "Rf4 q4 q5 5305", "Cf3 q4 LENTO 2.6131u", "Cf4 q5 0 0.3827u", "Ef3 LENTO 0 q5 0 1"]
def scrivi(f, n): open(os.path.join(DOVE, f + ".cir"), "w").write("\n".join(["* GENERATO da colpo.py"] + n + [".end", ""]))
if __name__ == "__main__":
    for k, n in RIM.items():
        n = n + F30
        for f in (200, 1000):
            for a in (1.0954, 3.88):
                scrivi("colpo-%s-t%d-%g" % (k, f, a), n + [".param tn=1", ".step param tn LIST 0 0.5 1", "Bi IN 0 V=if(time>.1,%g*sin(%g*(time-.1)),0)" % (a, 6.283185 * f), ".tran 0 .8 0 %g" % (1 / f / 100)] +
                  [".meas tran m1 AVG V(OUT) FROM .1 TO .2", ".meas tran m2 AVG V(OUT) FROM .2 TO .3", ".meas tran su MAX V(LENTO)", ".meas tran giu MIN V(LENTO)", ".meas tran coda AVG V(OUT) FROM .5 TO .7"])
        a = n + [".param tn=1", ".step param tn LIST 0 0.5 1", "Vi IN 0 AC 1", ".ac dec 60 5 40k"]
        scrivi("colpo-%s-ac" % k, a + [".meas ac g%d FIND mag(V(OUT)) AT %d" % (x, x) for x in (20, 30, 40, 50, 60, 80, 120, 200, 1000, 5000, 10000, 20000)] + [".meas ac p%d FIND ph(V(OUT)) AT %d" % (x, x) for x in (40, 60)])
    # musica (src.wav da colpo_audio.py) e rumore
    for k in ("oggi", "inc-100n", "inc-47n"):
        n = [x for x in RIM[k]]
        for t in (.5, 1): scrivi("aud-%s-%g" % (k, t), n + [".param tn=%g" % t, 'Vw W 0 wavefile="src.wav" chan=0', "Ew IN 0 W 0 4.5", "Eo OW 0 OUT 0 .05", ".tran 0 7 0 8u", ".options plotwinsize=0", ".save V(OW) V(OUT)", '.wave "aud-%s-%g-out.wav" 24 48000 V(OW)' % (k, t)])
        P = (20, 31.5, 50, 80, 125, 200, 315, 500, 800, 1250, 2000, 3150, 5000, 8000, 12500, 20000)
        scrivi("rum-" + k, n + [".param tn=1", ".step param tn LIST 0 0.5 1", "Vi IN 0 AC 1", ".noise V(OUT) Vi dec 40 10 30k", ".meas noise g1k FIND V(onoise)/V(inoise) AT 1000"] + [".meas noise on%d FIND V(onoise) AT %g" % (i + 1, f) for i, f in enumerate(P)])
