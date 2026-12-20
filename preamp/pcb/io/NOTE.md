# IO (2026-12-20, todo 641)

100 x 100 mm, 4 strati, una sola. Ingresso e uscita bilanciati, volume INGRESSO, silenzio all'accensione. PASSA al primo tentativo.

| Manopola INGRESSO (pot lineare 10k) | Guadagno dell'intero preamp |
|---|---|
| tutto a destra | +5,9 dB |
| 3/4 | -0,1 dB |
| metà | -6,1 dB |
| tutto a sinistra | muto |

La corsa è una proposta: si cambia con due resistenze (R10, R11).

- Banda: piatta a 20 kHz, -2,8 dB a 200 kHz con INGRESSO a 3/4. Pulita in simulazione a +20 dBu (modello senza distorsione propria).
- **Silenzio**: suona 1,55 s dopo l'accensione; si chiude 24 ms dopo che manca la spina, coi ±17 V ancora pieni. A riposo l'uscita è a massa.
- Reiezione dei disturbi sui due fili: dipende dalle resistenze da 0,1 % (~60 dB, calcolo). La simulazione ha resistenze ideali e non la dice.
- **Polarità dell'intero preamp**: diritta. Invertono KILL, cinque EQ, GROWL + NASTRO, volume della IO: otto volte. La TAGLIO non inverte.
- Bobina del G6K-2F da 12 V: 1.315 ohm, 9,1 mA (datasheet Omron). Riceve 11,9 V.
- VW (cursore del volume) 102 mm: pista lunga, pilotata da al massimo 2,5k.

Prove: `../simula_io_led.py`.
