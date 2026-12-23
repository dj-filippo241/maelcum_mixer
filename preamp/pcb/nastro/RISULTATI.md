# GROWL + NASTRO: scheda contro circuito approvato (2026-12-20, todo 641)

sim = schede in fila, rif = growl-bande.cir / nastro-b9.cir. Nome: frequenza, corsa, ponte J5.
Medi del GROWL fissi a +3 dB nella scheda e nel rif (scelta di Filippo del 18/12/2026). Schede alimentate a ±17 V.
Due livelli: 0 e +10 dBu fuori. Da simula.py e tabella.py. Curva della miscela nel rif: t^1,74 (dec. 175).

```
sim-growl-1000-0.5-1      -0.0 dB THD   0.0% H2   0.0 H3   0.0  |   -0.5 dB THD   2.0% H2   0.0 H3   2.0
rif-growl-1000-0.5        +0.1 dB THD   0.1% H2   0.0 H3   0.1  |   -0.4 dB THD   2.0% H2   0.0 H3   2.0
sim-growl-1000-1-1        +0.9 dB THD   0.1% H2   0.0 H3   0.1  |   -0.5 dB THD   6.5% H2   0.6 H3   6.4
rif-growl-1000-1          +1.0 dB THD   0.1% H2   0.0 H3   0.1  |   -0.4 dB THD   6.5% H2   0.6 H3   6.4
sim-growl-3000-0.5-1      -0.1 dB THD   0.0% H2   0.0 H3   0.0  |   -0.2 dB THD   0.9% H2   0.0 H3   0.9
rif-growl-3000-0.5        -0.0 dB THD   0.0% H2   0.0 H3   0.0  |   -0.1 dB THD   0.9% H2   0.0 H3   0.9
sim-growl-3000-1-1        -0.1 dB THD   0.0% H2   0.0 H3   0.0  |   -0.5 dB THD   3.0% H2   0.0 H3   2.9
rif-growl-3000-1          +0.0 dB THD   0.0% H2   0.0 H3   0.0  |   -0.3 dB THD   3.0% H2   0.0 H3   3.0
sim-growl-60-0.5-1        +2.1 dB THD  15.6% H2   3.9 H3  12.6  |   -0.5 dB THD   8.5% H2   1.1 H3   7.2
rif-growl-60-0.5          +2.2 dB THD  15.7% H2   3.9 H3  12.6  |   -0.4 dB THD   8.6% H2   1.1 H3   7.3
sim-growl-60-1-1          +8.3 dB THD  31.8% H2   4.5 H3  25.9  |   +1.4 dB THD  26.8% H2   2.5 H3  22.6
rif-growl-60-1            +8.4 dB THD  31.8% H2   4.5 H3  25.9  |   +1.5 dB THD  26.9% H2   2.5 H3  22.7
rif-nastro-120-0.5        +3.5 dB THD   2.1% H2   2.1 H3   0.2  |   +1.3 dB THD  12.3% H2  12.2 H3   1.3
sim-nastro-120-0.5        +3.3 dB THD   2.3% H2   2.3 H3   0.3  |   +0.9 dB THD  12.7% H2  12.6 H3   0.8
rif-nastro-120-1          +6.0 dB THD   3.3% H2   3.3 H3   0.4  |   +2.8 dB THD  17.8% H2  17.7 H3   0.4
sim-nastro-120-1          +5.7 dB THD   3.7% H2   3.7 H3   0.5  |   +2.2 dB THD  18.3% H2  18.1 H3   0.8
rif-nastro-3000-0.5       +3.8 dB THD   7.4% H2   7.3 H3   1.3  |   +2.6 dB THD  28.6% H2  27.2 H3   5.3
sim-nastro-3000-0.5       +3.6 dB THD   7.9% H2   7.8 H3   1.5  |   +0.9 dB THD  25.1% H2  22.3 H3   8.1
rif-nastro-3000-1         +6.1 dB THD  13.5% H2  13.1 H3   3.2  |   +4.6 dB THD  34.6% H2  29.3 H3  12.6
sim-nastro-3000-1         +5.8 dB THD  14.2% H2  13.7 H3   3.4  |   +1.7 dB THD  33.7% H2  26.5 H3  15.3
```

- GROWL: entro 0,1 dB, distorsione uguale.
- NASTRO: entro 0,3 dB a 0 dBu. A +10 dBu e 3 kHz la scheda esce fino a 1,2 dB più bassa (a ±18 V erano 0,8): è la punta che si piega prima.
- Rifatta il 2026-12-23 coi 10 pF, C11 da 1 uF e i diodi di Q1: distorsione e fondamentale uguali a prima. Il livello a +10 dBu e 3 kHz scende
  (tutto a destra da +3,4 a +1,7 dB) solo perché il livello qui contiene la continua, che prima era 1 V e ora 0,18 V.
