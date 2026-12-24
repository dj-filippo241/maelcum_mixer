# Preventivo: 1 FLETCHER + 1 MOLLY MILLIONS (2026-12-24, richiesta di Filippo)

Euro, IVA compresa. Calcolo: `python3 acquisti/preventivo.py`. Cambio BCE del 23/12: 1 € = 1,0678 $. Margine circa ±15 % (stima).
V = letto oggi, P = dal preventivo del 18/12, S = stima. Il lavoro di saldatura non è contato. Niente è ordinato.

| Voce | FLETCHER da sola | MOLLY da sola | Insieme | Fonte |
|---|---|---|---|---|
| Circuiti stampati JLCPCB, 5 per tipo (il minimo) | 47 | 53 | 100 | V, IVA S |
| Montaggio dei pezzi piccoli, 2 per tipo (il minimo) | 62 | 78 | 140 | listino V, tipi col sovrapprezzo da catalogo V |
| Spedizione JLCPCB | 35 | 35 | 43 | V, insieme S |
| Chip dell'eco e il suo clock | 17 | 17 | 34 | V, clock esaurito |
| Pot Alpha | 23 | 24 | 47 | V |
| Altri pezzi da saldare a mano, TME | 15 | 16 | 31 | P / S |
| Manopole, levette, jack, presa, alimentatore, fili | 30 | 43 | 72 | levette V, commutatore pulsanti fili S, resto P |
| Spedizioni dei negozi | 45 | 45 | 45 | S |
| Telaio 1U Modushop | 68 | 68 | 137 | P |
| Foratura del frontale (10 fori / 13 fori) | 30 | 43 | 73 | V |
| Stampa del frontale | 37 | 37 | 73 | V |
| Distanziali e viti | 4 | 5 | 9 | S |
| Spedizione Modushop | 15 | 15 | 20 | S |
| **Totale** | **429** | **478** | **826** | |

- Separate 907, insieme 826: **82 in meno**, tutti di spedizioni (stimate). Senza telai: 514.
- Avanzano 3 + 3 schede nude e 1 + 1 schede montate a metà: i minimi di JLCPCB sono 5 e 2.
- La FLETCHER sale da 383 (18/12) a 429: contati 11 tipi col sovrapprezzo invece di 5, IVA su JLCPCB, spedizione di Farnell.
- **Si può scendere:** 7 + 8 valori rari sostituiti con valori comuni, o saldati a mano: circa -53. Frontali forati e decorati
  in proprio: circa -146 (restano telai e materiali).

## Prima di pagare

1. Clock dell'eco (MN3102 / V3102D): esaurito da Musikding e da op-electronics.com. Aion FX (USA) lo dà disponibile, 4,50 $;
   spedizione e dogana non lette. V3205SD disponibile da Musikding, 12,50 €.
2. Lorlin CK1026: TME ne ha 0, minimo 50 pezzi; RS lo dà a 3,02 £ più IVA (risultato di ricerca, pagina non letta).
3. Retroamplis è chiuso dal 25/12 al 3/1.
4. Farnell scrive della partita IVA per gli ordini: controllare se vende a un privato.
5. Le prove al banco e le verifiche nelle NOTE delle due schede.

## Fonti lette oggi

- Schede e spedizione: https://cart.jlcpcb.com/quote (280 × 95 e 360 × 95, 4 strati, 5 pezzi: 41,50 e 46,10 $, UPS 30,60 $).
- Montaggio: https://jlcpcb.com/help/article/pcb-assembly-price. Pezzi e tipi «Basic»: catalogo JLCPCB via jlcsearch.tscircuit.com.
- Levette: https://it.farnell.com/multicomp-pro/1md5t1b1m1qe/interruttore-dpdt/dp/9473572 (2,79 € + IVA) e
  https://it.farnell.com/multicomp-pro/1ms5t1b1m1qe/interruttore-spdt/dp/9473475 (2,35 € + IVA). Tutte e due ON-OFF-(ON).
- Pot: retroamplis.com, articolo POT-A9F15P. Eco: https://www.musikding.de/V3205SD e https://www.musikding.de/MN3102-V3102D.
- Frontali: modushop.biz, foratura (product_id 490) e stampa. Prezzo del telaio: 18/12, non riletto.
