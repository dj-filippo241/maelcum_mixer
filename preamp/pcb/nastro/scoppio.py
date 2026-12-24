"""NASTRO: continua in uscita all'accensione e a ogni colpo, e tensione gate-drain di Q1.
Uso: <python di KiCad> preamp/pcb/nastro/scoppio.py, poi sim/run_ltspice.sh sui prova-*.cir. Parte dai collegamenti veri (simula.py).
vecchia = C11 da 10 uF e niente D101-D102 (scheda del 20/12); nuova = come disegnata coi ponti PT1 e PT2 chiusi; aperta = coi ponti aperti (rimedio al colpo, colpo.py).
accensione: tn 1, senza musica, JFET tipico e i due estremi del datasheet (Vto -2 / -6,5; Beta da IDSS 24 / 60 mA).
colpo: 200 Hz che parte a 8 s. drain: 1 kHz forte, musica di picco sull'ingresso della NASTRO."""
import os
import simula as s
H = os.path.dirname(os.path.abspath(__file__))
def scheda(vecchia, aperta=False):
    n = [x for x in s.BASE if not x.startswith("VP ")] + ["VP vp 0 PWL(0 0 60m 17)", ".param mf=1 tg=0"]
    if vecchia: n = [x for x in n if not x.startswith(("Dn_D101", "Dn_D102"))]; n = [x.replace(" 1u", " 10u") if x.startswith("Cn_") and "LDRAIN" in x and "LTAP" in x else x for x in n]
    if aperta: n = [x.replace("pt=1", "pt=0") for x in n]
    return n
def scrivi(f, n): open(os.path.join(H, f), "w").write("\n".join(["* GENERATO da scoppio.py: non toccare a mano"] + n + [".end", ""]))
JF = [".model NJ310 NJF(Beta=%s Vto=%s Lambda=6m Cgs=25p Cgd=4p Is=10f)" % x for x in (("5m", -3), ("6m", -2), ("1.42m", -6.5))]
for v, ap, nome in ((True, False, "vecchia"), (False, False, "nuova"), (False, True, "aperta")):
    B = scheda(v, ap)
    for k, m in enumerate(JF):
        J = ["\n".join(m if y.startswith(".model NJ310") else y for y in x.split("\n")) for x in B]
        scrivi("prova-accensione-%s-%d.cir" % (nome, k), J + [".param tn=1", "Vi IN 0 0", ".tran 0 4 0 1m uic"] + [".meas tran a%d FIND V(OUT) AT %g" % (t, t / 100) for t in (155, 200, 300)])
        scrivi("prova-drain-%s-%d.cir" % (nome, k), [x for x in J if not (x.startswith("R") and " LINK " in x and "DY1" in x)] + ["Vi IN 0 0",".param tn=1", "Bi LINK 0 V=8*sin(6283.2*time)", ".tran 0 .3 0 5u", ".meas tran vdg MAX V(LDRAIN)-V(LGATE)", ".meas tran gmin MIN V(LGATE)"])
    for q in (.5, 1):
        for amp in (1.0954, 3.88): scrivi("prova-colpo-%s-%g-%g.cir" % (nome, q, amp), B + [".param tn=%g" % q, "Bi IN 0 V=if(time>8,%g*sin(1256.637*time),0)" % amp, ".tran 0 8.3 7.9 50u", ".meas tran m1 AVG V(OUT) FROM .1 TO .2", ".meas tran m2 AVG V(OUT) FROM .2 TO .3"])
