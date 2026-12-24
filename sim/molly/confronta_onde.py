"""Confronta le quattro onde dei raw di lfo-*.cir col motore della pagina (web/sirena): errore massimo sul corpo
dell'onda, in ottave a PROFONDITA' tutta (1,5 V = 2 ottave). Uso: python3 sim/molly/confronta_onde.py <raw> ..."""
import math, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from raw_finestre import leggi
ONDE = {"V(tri)": lambda f: 4*f-1 if f < .5 else 3-4*f, "V(saw)": lambda f: 2*f-1,
        "V(sqr)": lambda f: -1 if f < .5 else 1, "V(sin)": lambda f: -math.cos(2*math.pi*f)}
for path in sys.argv[1:]:
    names, n, body, rec, fmt = leggi(path)
    r = [struct.unpack_from(fmt, body, k*rec) for k in range(n)]
    ir = names.index("V(ramp)"); vm = names.index("V(vmid)")
    giu = [k for k in range(1, n) if r[k-1][ir] > 3.3 >= r[k][ir]]
    a, b = giu[-2], giu[-1]; t0, T = abs(r[a][0]), abs(r[b][0])-abs(r[a][0])
    print("%s: %.3f Hz" % (os.path.basename(path), 1/T))
    for nome, g in ONDE.items():
        i = names.index(nome); err = 0; mn, mx = 9, -9
        for k in range(a, b):
            f = (abs(r[k][0])-t0)/T; y = (r[k][i]-r[k][vm])/1.5
            if .005 < f < .995 and not (nome == "V(sqr)" and abs(f-.5) < .02):
                err = max(err, abs(y-g(f))); mn = min(mn, y); mx = max(mx, y)
        print("   %-7s da %+.2f a %+.2f ottave, errore massimo %.2f ottave" % (nome[2:-1], 2*mn, 2*mx, 2*err))
