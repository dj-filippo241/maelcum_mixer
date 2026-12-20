# PREAMP mono: blocchi, pezzi, costo (2026-12-20, todo 640)

![Schema a blocchi](blocchi.svg)

## Cosa si riusa e cosa è nuovo

| Blocco | Da dove viene | Stato |
|---|---|---|
| Ingresso bilanciato, filtro anti-radio, volume | nuovo, stadi di tipo master | da progettare |
| Tagli continui, orologio, filtro a 60 kHz | nuovo, `sim/RISULTATI-tagli-continui.md` | simulato |
| Kill col taglio sullo zero | scheda LA del 5-way (dec. 164) | scheda a PASSA, mai costruita |
| EQ, GROWL, NASTRO | scheda LB del 5-way | scheda a PASSA, mai costruita |
| LED delle vie e meter | scheda comandi del 5-way | scheda a PASSA, mai costruita |
| Uscita bilanciata | master out, un canale | simulato |
| Alimentatore ±18 V | nuovo, piccolo e interno | da progettare |

Le schede si rifanno: senza il connettore del mixer (C96), in mono e coi tagli nuovi.

In mono i potenziometri difficili spariscono: GROWL passa da 4 sezioni a 2 e NASTRO da 4 a 2. Sono doppi normali.

**Pannello**: 22 manopole e 5 levette. Il 5-way ne ha 17 e 5 su 448 x 98 mm: 3U (132 mm di altezza) dà una riga in più
per i tagli. Disposizione, nomi e se serve un volume d'uscita: decide Filippo.

**Corrente** [stima]: ~0,4 A su ±18 V, cioè ~20 W. Il toroidale sta in un angolo, lontano da ingresso ed EQ.
Se al banco ronza, l'alimentatore esce in una scatola a parte.

## Costo

<!-- COSTO -->
| Voce | Qtà | Totale, IVA esclusa | Fonte | Note |
|---|---|---|---|---|
| **Elettronica** | | **283 € – 514 €** | | |
| OPA1654, 4 amplificatori per chip | 36 | 58 € – 101 € | B | tagli 10, kill e somma 2, EQ e colore 18, LED e meter 6 |
| OPA1612 e OPA1642, doppi | 12 | 66 € – 90 € | B | scheda LB 8, ricevitore 1, ingresso e uscita bilanciati 3 |
| JFET doppio abbinato LSK389 | 10 | 40 € – 80 € | B | celle dell'EQ |
| CD74HC4053, interruttori dei tagli | 8 | 2 € – 5 € | V | Mouser da 0,35 a 0,63 $ |
| orologio a 250 kHz, triangolo, 4 comparatori veloci | 1 | 5 € – 12 € | S |  |
| condensatori 1 % dei tagli | 22 | 13 € – 44 € | S | C0G o film |
| ADG1434, interruttori dei kill | 2 | 12 € – 20 € | B | come la scheda LA |
| comparatori e logica dei kill, LED, LM3915 | 1 | 8 € – 18 € | S |  |
| regolatori locali, LT3045 / LT3094 | 1 | 14 € – 22 € | B | piu' 78L/79L, LM317/337, BD139/140 |
| trimmer multigiro | 12 | 10 € – 24 € | S |  |
| altri passivi, diodi, ferriti (~520 pezzi) | 1 | 50 € – 85 € | S |  |
| XLR Neutrik | 2 | 4 € – 9 € | B | ingresso, uscita |
| rele' di silenzio all'accensione | 1 | 2 € – 4 € | B |  |
| **Comandi** | | **74 € – 171 €** | | |
| potenziometri singoli | 20 | 18 € – 40 € | B | 4 tagli, 5 GAIN, 5 POSITION, 5 WIDTH, ingresso |
| potenziometri doppi, GROWL e NASTRO | 2 | 2 € – 5 € | B |  |
| levette dei kill ON-OFF-(ON) | 5 | 30 € – 60 € | B |  |
| manopole | 22 | 24 € – 66 € | S |  |
| **Alimentatore interno** | | **70 € – 130 €** | | |
| toroidale ~80 VA con schermo | 1 | 30 € – 55 € | S |  |
| ponte, condensatori, pre-regolatori, aletta | 1 | 25 € – 45 € | S |  |
| presa IEC con filtro, interruttore, fusibile | 1 | 15 € – 30 € | B |  |
| **Circuiti stampati** | | **165 € – 330 €** | | |
| quattro schede nuove, 5 copie l'una (minimo) | 1 | 165 € – 330 € | S | tagli+kill, EQ+colore, comandi, ingresso+uscita+alimentatore |
| **Telaio** | | **207 € – 372 €** | | |
| Modushop Slim Line 03/350, 3U, frontale 4 mm | 1 | 82 € – 82 € | V |  |
| forature e stampa del frontale | 1 | 90 € – 220 € | S | ~40 fori |
| cablaggio, distanziali, viti | 1 | 35 € – 70 € | S |  |
| **Spedizioni** | | **60 € – 110 €** | | |
| 5-6 ordini | 1 | 60 € – 110 € | S |  |
| **Prova e correzioni** | | **179 € – 358 €** | | |
| schedina di prova di un taglio | 1 | 40 € – 80 € | S | chiarisce disturbo a 250 kHz e colpo della manopola |
| secondo giro di schede, 60 % | 1 | 99 € – 198 € | S | come nel budget del mixer |
| pezzi di ricambio | 1 | 40 € – 80 € | S |  |

| Totale per un esemplare | IVA esclusa | IVA inclusa |
|---|---|---|
| se funziona al primo giro | 860 € – 1.627 € | **1.049 € – 1.984 €** |
| con prova, correzioni e ricambi | 1.039 € – 1.985 € | **1.267 € – 2.421 €** |
<!-- /COSTO -->

Esclusi: lavoro, strumenti di misura, flight case. Più di metà della cifra è stima senza preventivo (fonte S).

## Confronto con Sage e S&P

Prezzi da `dubthumb/ricette/sostituto-ligwa.md` (20/12/2026), IVA inclusa, spedizione esclusa.

| | Preamp maelcum | Music Channel | Parametric | SubSonic |
|---|---|---|---|---|
| Rack | 3U | 1U | 2U | 1U |
| Prezzo | vedi sopra | ~766 € | ~1.021 € | ~824 € |
| Kill | 5 | 4 | no | no |
| Tagli regolabili | 4, continui | sì, nel software | no | no |
| EQ creativo | 5 bande | 3 sweep | 8 bande | 6 bande sul sub + 2 parametrici |
| Saturazione | GROWL e NASTRO | no | no | Growl |
| Percorso | analogico | digitale | analogico [da verificare] | analogico [da verificare] |
| Garanzia e ricambi | no | sì [da verificare] | sì [da verificare] | sì [da verificare] |

I tre insieme: ~2.611 €, 4U.

## Ordine dei lavori

1. Schedina di prova di un taglio solo (40-80 €): disturbo a 250 kHz, colpo della manopola, rumore vero.
2. Pannello deciso da Filippo.
3. Schede, ordine, montaggio, taratura.

Generati da: `python3 preamp/costo.py`, `python3 preamp/blocchi.py`.
Verificato in: conti sì / preventivi solo telaio e CD74HC4053 / banco no.
