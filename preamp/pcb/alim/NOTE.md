# ALIM (rifatta il 2026-12-25 per lo Yamaha PA-30, dec. 216)

100 x 100 mm, 4 strati, una sola. Dal **Yamaha PA-30** (35 V alternata con presa centrale = 17,5-0-17,5 V, 1,4 A; manuale MG206C) a **±17 V**
regolati. PASSA al primo tentativo, 0 errori e 0 aperti. Non provata al banco.

- **Onda intera**: quattro SS310, un fusibile T2A per avvolgimento (F1, F2), 2 x 3300 uF per ramo.
- **R92 e R93, 1,5 ohm 1 W** fra condensatori e regolatori: tolgono circa mezzo watt a U1, e il calore torna quello di prima.
- **J1**: AC1, 0, 0, AC2. Girata al contrario funziona lo stesso. L'interruttore vuole **due poli**: con uno solo mezza alimentazione resta viva.
- Il silenzio (J9) guarda solo AC1. Se salta F1 l'uscita tace; se salta F2 suona, e un avvolgimento lavora da solo (~1,9 A, troppi).

| Conto (`conti.py`), carico massimo | Prima, 18 V~ singolo | Ora |
|---|---|---|
| Scarto sui 17 V a rete 90 % | 2,2 V | 2,5 V (LTspice 2,6) |
| Corrente dell'alimentatore | 1,9 A su 2 | 0,97 A per avvolgimento su 1,4 |
| Calore di U1 a rete 110 % | 5,4 W | 5,4 W |
| Silicio a 40 gradi, rack chiuso | 123 su 125 | 123 su 125 |

- **La tensione a vuoto del PA-30 non è pubblicata.** I conti usano +20 % [stima]; provati da +10 a +25 %: corrente 0,94-1,07 A, silicio 119-125 gradi.
  Appena arriva si misura col tester, e se serve si cambiano R92 e R93.
- Spegnimento a rete 90 % e carico massimo (`sim-spegni.cir`): il silenzio scatta dopo 22 ms. Il +17 comincia a scendere dopo 13 ms
  e nel frattempo perde circa 0,8 V (dedotto da V(rin): da 18,7 a 17,9). Soglia del silenzio: 2,83 V (partitore 30k / 20k / 10k della IO);
  a regime il rivelatore sta sopra 4,4 V, quindi non tace da solo. Al banco: ascoltare se si sente un colpo.
- **Presa a 3 poli**: la spina è tonda, a tre fori con ghiera a vite, tipo GX. Visto nella foto di un compatibile (Retroamplis ACA-TW38A, 2 x 18 V
  1,6 A, 39,90 €, uno disponibile il 25/12), non sul PA-30 originale. Misura probabile 12 mm (un'inserzione lo chiama «FX12-3»), **non confermata**:
  può essere 16. Serve la presa maschio da pannello, 2-3 €. Piedini, da un'inserzione: 1 e 3 alternata, 2 centro.
  Prima di forare il retro si misura la ghiera, e prima di collegare si controllano i piedini col tester.
- Prima dell'ordine: PA-30 in mano, tensione a vuoto, prova al banco.

## Versione del 2026-12-20, SUPERATA: 18 V alternata a uscita singola

Una semionda per ramo. Valgono ancora: i 17 V, la massa separata, la barra. Non valgono più: tabella, corrente della spina, J1, F1 da 2,5 A.
Separata dalla IO: i picchi di corrente dei raddrizzatori (4 A) restano lontani dall'ingresso audio.

**Perché 17 e non 18.** Sulle schede le reti si chiamano ancora `+18V` e `-18V`, ma portano 17 V.
- Il LM317 vuole 3 V di scarto (datasheet TI, §7). A 18 V e rete bassa ne restavano meno di 2.
- L'OPA1654 ha 36 V raccomandati. Un regolatore da 18 V con la sua tolleranza del 4 % arriva a 37.
- Costo: 0,5 dB di margine in meno sul livello massimo.

Corrente, dai datasheet: 26 OPA1679 al posto degli OPA1654 dal 24/12 (208 mA tipici, 291 massimi su tutta la temperatura), 5 OPA1612 (36 / 45), partitori dei 20 regolatori locali (52),
TL072H e comparatori (~20 / 30), LED (~35), relè (9), JFET (~9). Ramo positivo ~0,38 A tipici e ~0,45 A massimi, più il segnale.
Simulazione (`sim-alim.cir`) con 0,55 A per ramo, spina da 18 V con 13 % di caduta [stima]:

| Rete | Minimo prima dei regolatori | Scarto sui 17 V | Corrente dalla spina |
|---|---|---|---|
| 90 % | 19,7 V | 2,7 V | 1,85 A efficaci |
| 100 % | 22,4 V | 5,4 V | 1,88 A |
| 110 % | 25,2 V (31 V quasi a vuoto) | 8,2 V | 1,91 A |

- A rete 90 % e consumo massimo mancano 0,3 V ai 3 V consigliati: il valore vale per la corrente massima del chip (1,5 A).
- **Calore**: fino a ~5 W per regolatore a rete alta. Alette avvitate al telaio, con isolante: senza, si spengono.
- La spina lavora vicino ai suoi 2 A nel caso peggiore. Una da 2,5-3 A resta più fresca.
- Sette uscite, due schede per uscita: 14 schede da alimentare.
- I 47 uF vicino ai regolatori sono aggiunti dopo il primo giro: LM337 col condensatore a 75 mm può oscillare.
- Parti sotto tensione di rete: nessuna. L'alimentatore a spina resta fuori.

## Correzione del 2026-12-20: massa dei picchi separata

- `PGND` = ritorno dell'alternata (J1) e dei quattro 3300 uF: piste da 2 mm e colata propria sui due strati esterni.
- Si unisce ad AGND in un punto solo, dopo i condensatori: R90 e R91, 0 ohm in parallelo. **Vanno montati tutti e due**: senza, le schede
  restano senza massa di riferimento. Prima i picchi passavano nello stesso piano che va alle sette uscite.
- Nessuno dei due poli della presa 18 V~ tocca il telaio. Rifatta: PASSA. Il ronzio si misura solo al banco.

## 2026-12-23

Serigrafia: nome della scheda e nome di ogni filo, aggiunti con `../solo_scritte.py`. Pezzi e piste non cambiano. DRC rifatto: 0 errori.

**Regolatori**: la staffa è disegnata, vedi 2026-12-24 qui sotto.
Portafusibile: servono **due** clip Littelfuse 111.

## 2026-12-24: consumi, calore, barra dei regolatori

Scheda, schema e piste non cambiano. DRC, ERC e confronto con lo schema rifatti: 0 errori. Conti: `conti.py`. Disegno: `staffa.py` → `staffa.svg`.

- Consumi contati scheda per scheda: ramo positivo 0,42 A tipici e 0,60 massimi, negativo 0,35 e 0,48. Il massimo positivo supera gli 0,55 A di prima.
- Calore massimo: 5,4 W su U1 (rete +10 %, tutto acceso, musica forte). In stanza a 25 gradi il silicio arriva a 108 gradi nel rack chiuso, a 40 gradi a 123 su 125.
  Conto prudente, coefficienti d'aria dedotti. Da misurare: fianco oltre 70 gradi vuol dire dare aria al rack.
- **Barra** di alluminio 25 x 8 x 60 fra i regolatori e il fianco del telaio (alluminio, 10 mm: pagina Audiophonics). La scheda sta a 4,9 mm dal fianco.
- **Isolamento**: l'aletta di U1 è l'uscita, +17 V (TI SLVS044Z, fig. 5-2). Quella di U2 è l'ingresso, da -20 a -35 V (onsemi LM337, p. 1).
  Foglio e boccola su tutti e due. Un isolante rotto manda la corrente nella resistenza da 10 ohm fra telaio e massa della IO: brucia lei, e il fusibile
  può non saltare. Il tester fra alette e telaio, a cavi staccati, si usa prima di ogni prima accensione.
- **U1 e U2 non li salda la fabbrica**: si avvitano alla barra e poi si saldano, altrimenti la meccanica tira sui piedini.
- Il filo dalla presa a J1 passa lontano dalla IO, coi due conduttori attorcigliati, da 0,75 mm² almeno. Fino a F1 non ha fusibile: guaina isolante.
