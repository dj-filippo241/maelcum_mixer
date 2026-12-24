* MOLLY MILLIONS - parte davanti: LFO a rampa, quattro onde, INVERTI, voce. Stessi nodi e valori di pcb/molly/molly.py.
* 9 V singoli, VMID 4,5 V. Dal trigger in poi vale la scheda FLETCHER (sim/lickshot/scheda.inc).
* TLC555: macro comportamentale (soglie da CONT, TRIG vince su THRES, ritardo ~0,2 us, scarica 25 ohm);
* partitore interno di CONT 100k x3: deduzione, il datasheet SLFS043K non lo da'.
.include ../lib/tlc2272s.inc
* BCM857BS (coppia uguale, Diodes DS37299): modello tipico di un BC857B scritto a memoria, non del costruttore
.model QT PNP(Is=2.014e-14 Nf=0.9974 Ise=6.578e-15 Ne=1.541 Bf=315 Ikf=0.079 Vaf=39.15 Rb=10 Re=0.663 Rc=0.718 Cje=11.35p Vje=0.707 Mje=0.381 Tf=0.655n Cjc=6.4p Vjc=0.495 Mjc=0.44)
.model D1N4148 D(Is=2.52n Rs=0.568 N=1.752 Cjo=4p M=0.4 tt=20n)
.model SDIS SW(Ron=25 Roff=1e12 Vt=-0.5 Vh=-0.2)
.model SGEN SW(Ron=0.1 Roff=1e9 Vt=0.5 Vh=0.2)
.subckt T555 trig thr cont dis out vdd
Ra vdd cont 100k
Rb cont 0 200k
Bs q0 0 V=if(V(trig)<V(cont)/2,1,if(V(thr)>V(cont),0,if(V(q)>0.5,1,0)))
Rq q0 q 1k
Cq q 0 300p
Eo o1 0 value={V(vdd)*limit((V(q)-0.4)*5,0,1)}
Ro o1 out 100
En nq 0 value={-V(q)}
S1 dis 0 nq 0 SDIS
.ends
* accensione da zero in 20 us: il .op e' banale. Cm1 vale 10 uF sulla scheda, qui 100 nF per non aspettare l'avvio
Vdd vdd 0 PWL(0 0 20u 9)
Rm1 vdd vmidr 10k
Rm2 vmidr 0 10k
Cm1 vmidr 0 100n
Xu3a vmidr vmid vdd 0 vmid TLC2272S
.options cshunt=1e-15
