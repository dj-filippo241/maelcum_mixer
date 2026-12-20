# GROWL + NASTRO: scheda contro circuito approvato (2026-12-20, todo 641)

sim = schede in fila, rif = growl-bande.cir / nastro-b9.cir. Nome: frequenza, corsa, spinta medi (0 = terza sezione, 1 = fissa).
Due livelli: 0 e +10 dBu fuori. Da simula.py e tabella.py. Curva della miscela nel rif: t^1,74 (dec. 175).

```
sim-growl-1000-0.5-0      -0.8 dB THD   0.0% H2   0.0 H3   0.0  |   -1.1 dB THD   1.4% H2   0.0 H3   1.4
sim-growl-1000-0.5-1      -0.1 dB THD   0.3% H2   0.0 H3   0.3  |   -0.7 dB THD   2.3% H2   0.0 H3   2.2
rif-growl-1000-0.5        -0.6 dB THD   0.0% H2   0.0 H3   0.0  |   -0.9 dB THD   1.5% H2   0.0 H3   1.5
sim-growl-1000-1-1        +0.8 dB THD   0.8% H2   0.0 H3   0.8  |   -1.3 dB THD   7.8% H2   0.6 H3   7.4
rif-growl-1000-1          +0.9 dB THD   0.8% H2   0.0 H3   0.8  |   -1.2 dB THD   7.8% H2   0.7 H3   7.4
sim-growl-3000-0.5-0      -0.5 dB THD   0.0% H2   0.0 H3   0.0  |   -0.5 dB THD   0.5% H2   0.0 H3   0.5
sim-growl-3000-0.5-1      -0.1 dB THD   0.0% H2   0.0 H3   0.0  |   -0.3 dB THD   1.4% H2   0.0 H3   1.3
rif-growl-3000-0.5        -0.3 dB THD   0.0% H2   0.0 H3   0.0  |   -0.4 dB THD   0.6% H2   0.0 H3   0.6
sim-growl-3000-1-1        -0.1 dB THD   0.1% H2   0.0 H3   0.1  |   -0.8 dB THD   4.8% H2   0.0 H3   4.8
rif-growl-3000-1          -0.0 dB THD   0.1% H2   0.0 H3   0.1  |   -0.7 dB THD   4.8% H2   0.0 H3   4.8
sim-growl-60-0.5-0        +2.0 dB THD  15.7% H2   3.9 H3  12.6  |   -0.7 dB THD   8.4% H2   1.1 H3   7.0
sim-growl-60-0.5-1        +2.1 dB THD  15.6% H2   3.9 H3  12.6  |   -0.5 dB THD   8.8% H2   1.1 H3   7.7
rif-growl-60-0.5          +2.2 dB THD  15.9% H2   3.9 H3  12.7  |   -0.5 dB THD   8.6% H2   1.1 H3   7.2
sim-growl-60-1-1          +8.4 dB THD  31.8% H2   4.5 H3  25.9  |   +1.3 dB THD  27.7% H2   2.5 H3  23.9
rif-growl-60-1            +8.5 dB THD  31.9% H2   4.5 H3  26.0  |   +1.4 dB THD  27.8% H2   2.5 H3  24.1
rif-nastro-120-0.5        +3.5 dB THD   2.1% H2   2.1 H3   0.2  |   +1.3 dB THD  12.3% H2  12.2 H3   1.3
sim-nastro-120-0.5        +3.3 dB THD   2.3% H2   2.3 H3   0.2  |   +1.1 dB THD  12.7% H2  12.6 H3   0.8
rif-nastro-120-1          +6.0 dB THD   3.3% H2   3.3 H3   0.4  |   +2.8 dB THD  17.8% H2  17.7 H3   0.4
sim-nastro-120-1          +5.7 dB THD   3.7% H2   3.7 H3   0.5  |   +2.5 dB THD  18.9% H2  18.7 H3   0.0
rif-nastro-3000-0.5       +3.8 dB THD   7.4% H2   7.3 H3   1.3  |   +2.6 dB THD  28.6% H2  27.2 H3   5.3
sim-nastro-3000-0.5       +3.6 dB THD   7.9% H2   7.8 H3   1.5  |   +1.8 dB THD  26.4% H2  24.6 H3   5.9
rif-nastro-3000-1         +6.1 dB THD  13.5% H2  13.1 H3   3.2  |   +4.6 dB THD  34.6% H2  29.3 H3  12.6
sim-nastro-3000-1         +5.8 dB THD  14.2% H2  13.8 H3   3.4  |   +3.9 dB THD  34.9% H2  29.4 H3  12.8
```
