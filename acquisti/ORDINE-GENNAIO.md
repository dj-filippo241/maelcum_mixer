# Ordine di gennaio: cosa comprare, dove e in che ordine (2026-12-27, todo 699)

Una FLETCHER, una MOLLY MILLIONS, un AEROL. Niente è ordinato: ogni pagamento lo fa Filippo. Prezzi e pezzi completi: `PREVENTIVO.md`.

## Giro 1: i pezzi da avere in mano (dal 4 gennaio)

Vanno misurati **prima** di ordinare le schede: se una misura non torna, cambia lo stampato.

| Negozio | Pezzi | Prezzo | Stato |
|---|---|---|---|
| Musikding (Germania) | 3 V3205SD: uno per macchina, uno di scorta | 37,50 € | disponibile, pagina letta il 27/12 |
| OP Electronics (La Spezia) | 3 MN3102: uno per macchina, uno di scorta | 13,50 € | prezzo letto il 27/12; 15 pezzi il 24/12, oggi il numero non si legge |
| Retroamplis (Spagna) | 14 pot Alpha `POT-A9F15P`: 1 da 100k C, 1 da 500k B, 2 da 250k B, 6 da 10k B, 4 da 10k A | 46,80 € | chiuso fino al 3/1. Mai `POT-A9F159`: ha l'albero verticale |
| Thomann | 1 Yamaha PA-30, versione europea, art. 119282 | 53 € | disponibile il 24/12; il 27/12 pagina non letta |
| Pollin (Germania) | 1 PBS-11A, pulsante INVERTI di MOLLY | 0,70 € | disponibile il 24/12, spedizione 9,99 € |
| SOS Electronic | PBS-11B, pulsante RIPARTI di MOLLY, codice 44560 | 0,81 € + IVA, minimo 3 pezzi | pagina letta il 30/12: 31 pezzi, a molla, nero e rosso, 1 A 250 V. La scheda dice foro 15 mm, la descrizione 12 mm: vale la misura 3. Spedizione non letta |

Spedizioni escluse. La scorta unica dei chip per le due macchine è una proposta: Filippo aveva deciso una scorta per la FLETCHER sola.

## Misure quando arrivano

1. Pot Alpha: passo 2,5 mm, albero a 6,5 mm dal piano, piedino 1 a sinistra, linguetta. `pcb/lickshot/NOTE.md`, «Prima dell'ordine».
2. V3205SD: 15,24 mm fra i piedini 1 e 4.
3. PBS-11A e PBS-11B: foro da 12 mm e corpo, contro `docs/pannelli/molly_fori.py`.
4. PA-30: diametro della ghiera, piedini, tensione a vuoto. `preamp/pcb/alim/NOTE.md`.

## Giro 2: le schede saldate (JLCPCB), dopo le misure

| Macchina | File | Anteprima | Cosa manca |
|---|---|---|---|
| FLETCHER | `pcb/lickshot/fabbrica/` | vista il 24/12 | misure 1 e 2 |
| MOLLY MILLIONS | `pcb/molly/fabbrica/` | vista il 24/12 | misure 1, 2 e 3 |
| AEROL, TAGLIO | `preamp/fabbrica/taglio/` | vista il 27/12: versi giusti, tranne OPA1679 che il sito non disegna | niente: R7 (2,49k 0,1 %) cambiata da C880390, quasi esaurita, a C515727 ARG05BTC2491, 9.085 pezzi il 27/12 |
| AEROL, EQ | `preamp/fabbrica/eq/` | vista il 27/12: versi giusti | stampato 54,60 $ (200 × 240), non 49,70 |
| AEROL, misto | `preamp/fabbrica/misto/` | vista il 27/12: versi giusti dopo la correzione dei connettori a 8 e 11 vie | - |
| AEROL, NASTRO e ALIM | `preamp/fabbrica/nastro-alim/` | vista il 27/12: versi giusti | misura 4 e prova al banco |

Per l'AEROL le note chiedono di provare prima una scheda TAGLIO sola (`PREVENTIVO.md`, «Prima di pagare», punto 7).

Sigle nei file dell'AEROL (dal 27/12): T1-T4 TAGLIO, E1-E5 EQ SUB, KICK, MID, HIGH, SUPER, M1-M4 KILL, GROWL, IO, LED, N1 NASTRO, N2 ALIM. Coi nomi per
esteso JLCPCB toglieva quasi tutti i pezzi dal montaggio dell'EQ. OPA1679 e TL072HIDR non hanno disegno nell'anteprima: all'ordine accendere «Confirm Parts Placement», così il verso si conferma prima della produzione.

## Giro 3: il resto da pannello

Manopole, levette, jack, prese, commutatore ONDA di MOLLY (Lorlin CK1026: RS Italia, codice 320-203, 4,02 € + IVA, 2 pezzi pronti da un'altra sede, spedizione gratis da 60 €; pagina letta il 30/12), pot dell'AEROL.
Elenchi: `pcb/lickshot/bom-fuori-scheda.csv`, `pcb/molly/bom-fuori-scheda.csv`, `preamp/lista-spesa.csv`.
