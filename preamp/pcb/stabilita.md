# Stabilità degli op-amp e correzioni del 2026-12-23

Un op-amp si corregge riportando l'uscita all'ingresso. Se la correzione arriva in ritardo, l'uscita rimbalza o oscilla.
Il margine di fase misura quanto manca: 60 gradi è comodo, sotto 30 è scarso. Con resistenze da 10k, gli 8-12 pF d'ingresso bastano a toglierlo.

- `stabilita.py`: margine di ogni op-amp delle sei schede audio, dai collegamenti veri, senza e coi 10 pF.
- `stabilita-passo.cir`: controllo in LTspice su tre stadi isolati. Rimbalzo senza condensatore 51, 45 e 71 %; coi 10 pF zero.

| Scheda | Peggiore senza | Peggiore coi 10 pF |
|---|---|---|
| IO | 9 | 66 |
| TAGLIO | 21 | 68 |
| KILL | 5 | 67 |
| CELLA EQ | 26 | 65 |
| GROWL | 9 | 65 |
| NASTRO | 12 | 65 |

Prova di robustezza: secondo polo dell'op-amp a 25 o 80 MHz (assunto 40) e piste da 2 a 15 pF. Il peggiore resta sopra 53 gradi.
Limite: modello lineare, senza diodi, JFET, impedenza d'uscita dell'op-amp e capacità dei cavi. La prova vera è l'oscilloscopio.

## Filtro d'ingresso della IO

| INGRESSO a 3/4, LTspice | Prima | Ora |
|---|---|---|
| 20 kHz | -0,15 dB | -0,25 dB |
| 200 kHz | -2,8 dB | -8,4 dB |
| 250 kHz | circa -4 dB [revisione] | -11,0 dB |

## Effetti sulle altre schede (LTspice, prima e dopo)

- TAGLIO: al massimo 0,07 dB di differenza a 20 kHz. KILL: uguale fino a 60 kHz.
- CELLA EQ: SUB uguale; MID entro 0,06 dB. SUPER: frequenze più alte del 2 %, buco con GAIN a sinistra da -76 a -47 dB.

Dal 2026-12-24 i quad sono OPA1679 (16 MHz invece di 18): rifatto `stabilita.py`, il peggiore resta 65 gradi.
