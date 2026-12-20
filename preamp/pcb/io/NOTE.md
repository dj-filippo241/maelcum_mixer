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

## Correzione del 2026-12-20: CHASSIS

- Area larga a CHASSIS sotto i due connettori XLR e i filtri anti-radio, sui due strati esterni. Prima era una pista da 0,25 mm.
- I fori H1 e H3 (lato XLR) hanno la corona a CHASSIS: distanziale **di metallo** sul fondo del telaio, senza vernice sotto. H2 e H4 liberi.
- Cablaggio: dal piedino 1 di ogni XLR un filo corto al metallo del telaio, accanto al connettore, oltre al filo verso J2 e J3.
- Rifatta: PASSA. Guadagni di INGRESSO uguali a prima.

## Protezione dell'uscita (sì di Filippo, 2026-12-20)

D90-D93, quattro S1M dai due fili d'uscita alle alimentazioni, come nella fig. 8 del THAT 1606/1646: se l'uscita finisce in un ingresso
microfonico coi 48 V, la scarica va ai condensatori di alimentazione e non all'op-amp. Simulata in uso normale: guadagni uguali e nessuna
distorsione aggiunta a +20 dBu. La scarica dei 48 V non è simulata. Rifatta: PASSA.
