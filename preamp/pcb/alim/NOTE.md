# ALIM (2026-12-20, todo 641)

100 x 100 mm, 4 strati, una sola. Da alimentatore a spina 18 V alternata 2 A a +-18 V regolati. PASSA al primo tentativo.
Separata dalla IO: i picchi di corrente dei raddrizzatori (3,5 A) restano lontani dall'ingresso audio.

Simulazione (`sim-alim.cir`), 0,45 A per ramo, spina da 18 V con 13 % di caduta [stima]:

| Rete | Minimo prima dei regolatori | Corrente dalla spina |
|---|---|---|
| 90 % | 20,5 V | 1,57 A efficaci |
| 100 % | 23,3 V | 1,59 A |
| 110 % | 26,0 V (31 V quasi a vuoto) | 1,62 A |

- I regolatori vogliono ~20 V (caduta ~2 V, a memoria: da leggere sul datasheet). A rete 90 % restano ~0,5 V: giusto, non abbondante.
- **Calore**: fino a 3,9 W per regolatore. Alette avvitate al telaio, con isolante: senza, si spengono.
- **Corrente da ricontare** al banco: 0,45 A per ramo è una stima. Sopra ~0,5 A servono condensatori più grandi.
- Sette uscite, due schede per uscita: 14 schede da alimentare.
- I 47 uF vicino ai regolatori sono aggiunti dopo il primo giro: LM337 col condensatore a 75 mm può oscillare.
- Parti sotto tensione di rete: nessuna. L'alimentatore a spina resta fuori.
