# EQ a interruttori e kill con CD74HC4053 (2026-12-20, todo 641)

Esito: **passano in simulazione tutti e due**, con le condizioni in fondo. Nessuna prova al banco.

## 1. EQ: POSITION a resistenze commutate, 250 kHz

Cella a variabili di stato con due resistenze commutate al posto dei due JFET. D massimo 95 %.

| Prova | Risultato | File |
|---|---|---|
| Curva di una cella contro l'ideale | scarto fino a 0,23 dB (SUPER a metà corsa); ≤ 0,016 dB da SUB a HIGH | `eq_pwm.mjs` |
| Cinque celle in fila, GAIN tutti al massimo | 0,009 dB | `eq_cascata.mjs` |
| Cinque celle in fila, GAIN tutti a -20 dB | 0,55 dB nel punto peggiore | idem |
| Cinque celle in fila, GAIN a zero | 0,000 dB | idem |
| Distorsione, cella SUPER a +9 dB, ingresso 0 dBu, 1 e 5 kHz | Partial ≤ 0,0022 %, Total ≤ 0,019 % | `eq-cella.cir` |
| Rumore di una cella al massimo boost | -97,2…-103,7 dBu A | `eq-rumore.cir` step 1-15 |
| La stessa cella con resistenze ideali | -97,9…-103,8 dBu A | idem, step 16-30 |
| Cinque celle, posizioni peggiori (somma in potenza) | -92,1 contro -93,0 dBu A | conto |
| Residuo a 250 kHz all'uscita della cella | 0,26 Vpp con 5 kHz a 0 dBu | `eq-cella.cir` |
| Offset della cella | 27 mV, con 5 pC ipotizzati | idem |

Il confronto del rumore è con una resistenza ideale, non col JFET vero. Sul modulo a -82 dBu l'aumento vale ~0,1 dB [deduzione].
Passando a 500 kHz lo scarto della cella SUPER scende a 0,06 dB: è una riserva, non serve.

## 2. Kill: CD74HC4053 sul nodo di somma a massa virtuale

Il comune va alla resistenza da 10k della banda, un contatto al nodo di somma, l'altro a massa.

| Prova | CD74HC4053 | ADG1434 di oggi |
|---|---|---|
| Banda chiusa, 1 kHz | -128 dB (peggiore -109) | -121 dB (peggiore -115) |
| Banda chiusa, 20 kHz | -102 dB (peggiore -83) | -95 dB (peggiore -89) |
| Distorsione a 1 kHz, +10 dBu / +18 dBu | 0,0007 % / 0,0017 % | non riletta |

File: `kill-ac.cir` (tipico 40 ohm e 1,6 pF; peggiore 120 ohm e 5 pF), `kill-thd.cir` (Ron che varia dell'11 % per volt,
ipotesi); ADG1434 da `sim/five-way/RISULTATI-gate-switch.md` (30 e 60 pF).
La capacità di 1,6 pF è dedotta dal grafico TI del feedthrough; 5 pF è un margine scelto.

## 3. Condizioni

1. Un secondo filtro a 60 kHz dopo l'EQ, prima di GROWL e NASTRO. Quello fra i tagli e l'EQ resta.
2. Lo stesso orologio a 250 kHz per tagli ed EQ. I battimenti fra banca ed EQ insieme non sono simulati.
3. Accoppiamento in alternata o servo dopo l'EQ: gli offset delle celle si sommano e si muovono con POSITION.
4. La compensazione di fase somma le bande in catena: ogni punto di somma con un kill va fatto a massa virtuale, e le
   polarità si ricontano.
5. Resta il taglio allo zero della dec. 164, con la logica adattata al 4053. Il colpo del kill col 4053 non è simulato.

La prima scheda TAGLIO al banco decide anche per l'EQ. La riserva resta la cella a JFET del 5-way.

Verificato in: calcolo esatto sì / LTspice sì / banco no.
