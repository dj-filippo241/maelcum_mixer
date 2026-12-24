# Preventivo: 1 FLETCHER + 1 MOLLY MILLIONS + 1 AEROL (2026-12-24, richiesta di Filippo)

Euro, IVA compresa. Calcolo: `python3 acquisti/preventivo.py`. Cambio BCE del 23/12: 1 € = 1,0678 $. Margine (stima): ±15 % per le
prime due, ±25 % per l'AEROL. V = letto oggi, P = dal preventivo del 18/12, S = stima. Il lavoro non è contato. Niente è ordinato.

| Voce | FLETCHER da sola | MOLLY da sola | AEROL da solo | Insieme | Fonte |
|---|---|---|---|---|---|
| Circuiti stampati JLCPCB, 5 per tipo (il minimo) | 47 | 53 | 73 | 173 | V, IVA S |
| Montaggio dei pezzi piccoli in fabbrica (AEROL: a mano) | 62 | 78 | 0 | 140 | listino V, tipi col sovrapprezzo da catalogo V |
| Spedizione JLCPCB | 35 | 35 | 46 | 69 | V le prime due, resto S |
| Chip dell'eco e il suo clock | 17 | 17 | 0 | 34 | V, clock esaurito |
| Pezzi piccoli e chip dell'AEROL | 0 | 0 | 304 | 304 | 2/3 catalogo V, 1/3 S |
| Pot | 23 | 24 | 70 | 117 | V; AEROL S (22, anche doppi e a scatto) |
| Altri pezzi da saldare a mano, TME | 15 | 16 | 0 | 31 | P / S |
| Manopole, levette, jack, prese, alimentatore, LED, fili | 30 | 43 | 120 | 192 | levette V, resto P / S |
| Spedizioni dei negozi | 45 | 45 | 70 | 75 | S |
| Telaio Modushop, 1U / 1U / 3U | 68 | 68 | 100 | 237 | P / P / V |
| Foratura del frontale (10 / 13 / 42 fori) | 30 | 43 | 73 | 146 | V |
| Stampa del frontale | 37 | 37 | 37 | 110 | V; per il 3U da confermare |
| Distanziali e viti | 4 | 5 | 15 | 24 | S |
| Spedizione Modushop | 15 | 15 | 18 | 30 | S |
| **Totale** | **429** | **478** | **926** | **1683** | |

- Separate 1833, insieme 1683: **150 in meno**, tutti di spedizioni (stimate). Senza telai: 1136.
- AEROL: 15 schede, circa 1.000 pezzi piccoli **da saldare a mano**. In fabbrica ognuna delle 15 varianti paga l'attivazione e i
  suoi tipi rari: conto non fatto. Il vecchio conto (`preamp/01-progetto.md`) diceva 765-1.393 con correzioni e ricambi, qui esclusi.
- Avanzano 3 + 3 schede nude di FLETCHER e MOLLY, 1 + 1 montate a metà e 25 dell'AEROL.

## Pezzi più comuni: cosa cambia (proposta, schede non toccate)

FLETCHER e MOLLY, valori rari che pagano 3,07 $ a tipo. Quasi tutti si rifanno con due valori comuni in fila.

| Oggi | Diventa | Differenza | A cosa serve |
|---|---|---|---|
| 110k | 100k + 10k | 0 | livello del suono, triangolo |
| 12,7k | 10k + 2,7k | 0 | saturazione dell'eco, seno, VELOCITÀ |
| 47 Ω grande (1206) | 47 Ω piccola (0805) | 0 (scalda ~0,03 W su 0,125) | alimentazione dell'eco |
| 10,7k | 10k + 680 | -0,2 % | taglio dei bassi nell'eco |
| 40,2k | 20k + 20k | -0,5 % | livello verso l'eco, triangolo, PITCH |
| 19,1k con 110k | 17,4k (15k + 2,4k) con 100k | +0,2 % di livello | volume del colpo |
| 3,3 µF | 2,2 µF + 1 µF in parallelo | -3 % | filtro di un piedino del chip dell'eco |
| 750k (solo MOLLY) | 470k + 220k | 0 dopo la taratura (trimmer a ~330k) | intonazione |

Se si usa la coppia 17,4k / 100k, il 110k resta solo nel triangolo di MOLLY. Risparmio: circa 53. Servono 5-10 resistenze in più per
scheda e le due schede vanno ridisegnate.

| Chip | Cambio | Risparmio | Giudizio |
|---|---|---|---|
| AEROL: 26 OPA1654 (2,64 $) | OPA1679 (0,77 $), stessi piedini | ~56 | **sì**: rumore uguale (4,5 nV/√Hz), banda 16 invece di 18 MHz, 9 invece di 10 V/µs |
| FLETCHER e MOLLY: 14 TLC2272 per coppia di macchine | TL072 | ~14 (28 pezzi: 2 schede per tipo) | no: a 9 V il TL072 non arriva vicino all'alimentazione (deduzione, non simulato) |
| TLC555, CD4013, CD4046, CD4069, BCM857BS | nessuno | - | costano già 0,17-0,69 $ |

Nell'AEROL cambiare le resistenze fa risparmiare poco: si saldano a mano, quindi niente sovrapprezzo di fabbrica.

## Prima di pagare

1. Clock dell'eco (MN3102 / V3102D): esaurito da Musikding e da op-electronics.com. Aion FX (USA) lo dà disponibile, 4,50 $;
   spedizione e dogana non lette. V3205SD disponibile da Musikding, 12,50 €.
2. Lorlin CK1026: TME ne ha 0, minimo 50 pezzi; RS lo dà a 3,02 £ più IVA (risultato di ricerca, pagina non letta).
3. Retroamplis è chiuso dal 25/12 al 3/1.
4. Farnell scrive della partita IVA per gli ordini: controllare se vende a un privato.
5. Le prove al banco e le verifiche nelle NOTE delle schede. AEROL: prima una scheda TAGLIO sola (`preamp/01-progetto.md`).

## Fonti lette oggi

- Schede e spedizione: https://cart.jlcpcb.com/quote (4 strati, 5 pezzi: 280 × 95 41,50 $, 360 × 95 46,10 $, 100 × 100 8 $; UPS da 25,68 $).
- Montaggio: https://jlcpcb.com/help/article/pcb-assembly-price. Pezzi e tipi «Basic»: catalogo JLCPCB via jlcsearch.tscircuit.com.
- OPA1679: https://www.ti.com/lit/ds/symlink/opa1679.pdf (SBOS855E); OPA1654: https://www.ti.com/lit/ds/symlink/opa1654.pdf (SBOS477B).
- Levette: https://it.farnell.com/multicomp-pro/1md5t1b1m1qe/interruttore-dpdt/dp/9473572 (2,79 € + IVA) e
  https://it.farnell.com/multicomp-pro/1ms5t1b1m1qe/interruttore-spdt/dp/9473475 (2,35 € + IVA). Tutte e due ON-OFF-(ON).
- Pot: retroamplis.com, articolo POT-A9F15P. Eco: https://www.musikding.de/V3205SD e https://www.musikding.de/MN3102-V3102D.
- Frontali: modushop.biz, foratura (product_id 490) e stampa. Telaio 3U: 100,04 €. Telaio 1U: 18/12, non riletto.
