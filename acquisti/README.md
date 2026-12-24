# Acquisti comuni: FLETCHER, MOLLY MILLIONS, AEROL (richiesta di Filippo, 2026-12-24)

`python3 acquisti/spesa_comune.py` legge le distinte e scrive `spesa-comune.csv`: un pezzo per riga, quanti per macchina.
Una copia di ogni macchina, senza scorta. Non è un ordine: niente acquisti senza un sì di Filippo.

| Macchina | Tipi di pezzo | In comune con le altre |
|---|---|---|
| FLETCHER | 49 | 41 |
| MOLLY MILLIONS | 53 | 50 (prima 47 su 66) |
| AEROL | 182 | 26 |

Tipi da comprare in tutto: 217, invece dei 284 di tre liste separate. Solo di MOLLY restano BCM857BS, TLC555 e CD4013: insieme circa 1 $.

Dove una riga unisce condensatori con tensioni diverse, si compra la tensione più alta.

## Fuori dalle schede: stesso pezzo dove si può

| Pezzo | FLETCHER | MOLLY | AEROL |
|---|---|---|---|
| Telaio 1U Modushop 01/170 | 1 | 1 | no, 3U |
| Manopola 15 mm, albero 6,35 | 7 | 8 | 10, se gli alberi sono uguali: da verificare |
| Levetta ON-OFF-(ON) | 1 | 1 a due vie | 5 |
| Levetta di accensione | 1 | 1 | 1, da verificare sulla corrente |
| Jack, presa DC, alimentatore 12 V, zoccoli DIP | 1 | 1 | no |

Levette: quella a due vie fa anche il lavoro di quella a una via. Comprarne 7 uguali conviene solo se costa quasi lo stesso:
prezzo da leggere.

## Regola per le macchine nuove

Prima di scegliere un valore, guardare `spesa-comune.csv`. JLCPCB fa pagare 3,07 $ solo per i tipi «Extended», e per ogni scheda
diversa: chip, trimmer e i valori rari (10k7, 110k, 12k7, 19k1, 40k2, 750k, 3u3, 47 ohm 1206). Un valore «Basic» non paga.
