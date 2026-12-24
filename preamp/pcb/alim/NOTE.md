# ALIM (2026-12-20, todo 641)

100 x 100 mm, 4 strati, una sola. Da alimentatore a spina 18 V alternata 2 A a **±17 V** regolati. PASSA.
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

**Regolatori**: il dorso di U1 e U2 sta circa 7 mm dal fianco del telaio. Serve una staffa di alluminio, da disegnare col telaio in mano; isolante anche sulla vite.
Portafusibile: servono **due** clip Littelfuse 111.
