# AEROL (nome provvisorio, dec. 203), il preamp mono: blocchi, pezzi, costo (2026-12-20, todo 640)

![Schema a blocchi](blocchi.svg)

![Tutte le schede e i cavi](totale.svg)

## Cosa si riusa e cosa è nuovo

| Blocco | Da dove viene | Stato |
|---|---|---|
| Ingresso bilanciato, filtro anti-radio, volume | nuovo, scheda IO | simulato |
| Tagli continui, orologio, filtro a 60 kHz | nuovo, `sim/RISULTATI-tagli-continui.md` | simulato |
| Kill con CD74HC4053, taglio sullo zero | logica della scheda LA (dec. 164), interruttore nuovo | simulati |
| EQ a interruttori, secondo filtro a 60 kHz | nuovo, `sim/RISULTATI-eq-kill.md` | simulato |
| GROWL, NASTRO | circuiti della scheda LB, schede nuove | simulati |
| LED delle vie e meter | circuiti del 5-way, scheda LED nuova | simulati |
| Uscita bilanciata | nuova, più semplice del master: ±17 V bastano | simulata |
| Alimentazione ±17 V | nuova, dallo Yamaha PA-30, 17,5-0-17,5 V alternata (dec. 216) | simulata |

Le schede si rifanno: senza il connettore del mixer (C96), in mono e coi tagli nuovi.

## Comandi confermati da Filippo (2026-12-20)

- INGRESSO: muto a sinistra, volume invariato (0 dB) a tre quarti di corsa, +6 dB a destra.
- LED delle bande: leggono prima del kill, quindi restano accesi anche a banda spenta. Nel mixer leggono dopo.

## Schede: tante piccole e uguali

Il produttore fa almeno 5 copie di ogni disegno, e sotto 100 x 100 mm il prezzo crolla. Quindi:

| Scheda | Copie montate | Contenuto |
|---|---|---|
| TAGLIO | 4 | un taglio: filtro, compensazione, interruttori, comparatore, kill della banda. Cambiano solo R e C. Disegnata, PASSA (`pcb/taglio/`) |
| CELLA EQ | 5 | una banda: GAIN, POSITION, WIDTH. 100 x 80 mm. Disegnata, PASSA (`pcb/cella-eq/`) |
| IO | 1 | ingresso e uscita bilanciati, volume, silenzio all'accensione. Disegnata, PASSA (`pcb/io/`) |
| ALIM | 1 | da 17,5-0-17,5 V alternata a ±17 V. Ridisegnata il 25/12, PASSA (`pcb/alim/`) |
| KILL | 1 | logica dei 5 kill, kill della SUPER, somma finale, filtro a 60 kHz. 100 x 100 mm. Disegnata, PASSA (`pcb/kill/`) |
| LED | 1 | LED delle bande e meter, coi fili al frontale. Disegnata, PASSA (`pcb/led/`) |
| GROWL | 1 | alternata, secondo filtro a 60 kHz, GROWL. Disegnata, PASSA (`pcb/growl/`) |
| NASTRO | 1 | NASTRO, +6 dB, servo. Disegnata, PASSA (`pcb/nastro/`) |

La prima TAGLIO montata fa da schedina di prova. La TAGLIO sta in 100 x 100 mm; ci stanno tutte. In tutto 8 disegni e
15 schede montate. Entrano nel 3U da 350 mm su due piani (`telaio.py`):

![Schede nel telaio](telaio.svg)

Fra le schede viaggia il triangolo a 250 kHz, non gli impulsi: il comparatore sta su ogni TAGLIO.

## Scelte di Filippo (2026-12-20)

- Schede da rivedere, numero di unità rack libero: lo spazio non è un limite.
- Il frontale lo fora e lo stampa Filippo.
- Alimentatore esterno a spina.
- Restano le levette buone dei kill, i LED delle bande e il meter.
- EQ con gli interruttori dei tagli e kill con chip comuni: passano in simulazione (`sim/RISULTATI-eq-kill.md`).
  Se la scheda TAGLIO delude al banco, l'EQ torna ai JFET.

In mono i potenziometri difficili spariscono: bastano due doppi lineari 10k normali, uno per GROWL e uno per NASTRO.
I medi del GROWL sono fissi a +3 dB (scelta del 18/12/2026).

**Pannello**: 22 manopole e 5 levette. Proposta da modificare in `pannello/` (parte dal 5-way ridisegnato da Filippo). Decide Filippo.

**Alimentazione**: ±17 V (`pcb/alim/NOTE.md`). ~0,42 A tipici sul ramo positivo, 0,60 A nel conto peggiore (`pcb/alim/conti.py`).

## Documenti per costruirlo

| File | Contenuto |
|---|---|
| `schemi-preamp.pdf` | schemi leggibili di tutte le schede, una pagina per blocco, in inglese come quelli del mixer |
| `lista-spesa.csv` | tutti i pezzi sommati, col posto dove vanno |
| `montaggio.csv` | i valori che cambiano fra i 4 TAGLI e fra le 5 CELLE EQ |
| `datasheet.md` | i dati controllati sui datasheet |
| `pannello/pannello.svg`, `.pdf` | frontale approvato da Filippo il 24/12/2026 («Va bene com'è») |
| `frontale/` | tabella, disegno quotato e DXF dei fori; piano dei cavetti (todo 643) |
| `telaio.svg` | posto delle 15 schede nel telaio |
| `sim/RISULTATI-rumore-catena.md` | rumore dell'intero preamp |

Mancano i Gerber (esclusi da Filippo il 20/12/2026) e la prova al banco.

## Costo

<!-- COSTO -->
| Voce | Qtà | Totale, IVA esclusa | Fonte | Note |
|---|---|---|---|---|
| **Elettronica** | | **208 € – 383 €** | | |
| OPA1679, 4 amplificatori per chip | 26 | 23 € – 23 € | V | 0,77 $ JLCPCB, 24/12; prima OPA1654 a 2,64 $ |
| OPA1612, doppi | 5 | 28 € – 38 € | B | uno per cella EQ |
| TL072H, doppi | 6 | 2 € – 5 € | S | LED e meter |
| JFET doppio abbinato LSK389 | 10 | 40 € – 80 € | B | celle dell'EQ |
| CD74HC4053, interruttori dei tagli | 8 | 2 € – 5 € | V | Mouser da 0,35 a 0,63 $ |
| orologio a 250 kHz, triangolo, 4 comparatori veloci | 1 | 5 € – 12 € | S |  |
| condensatori 1 % dei tagli | 22 | 13 € – 44 € | S | C0G o film |
| ADG1434, interruttori dei kill | 2 | 12 € – 20 € | B | come la scheda LA |
| comparatori e logica dei kill, LED, LM3915 | 1 | 8 € – 18 € | S |  |
| regolatori locali, LM317L / LM337L | 10 | 9 € – 16 € | S | una coppia per TAGLIO, EQ e KILL |
| trimmer multigiro | 12 | 10 € – 24 € | S |  |
| altri passivi, diodi, ferriti (~520 pezzi) | 1 | 50 € – 85 € | S |  |
| XLR Neutrik | 2 | 4 € – 9 € | B | ingresso, uscita |
| rele' di silenzio all'accensione | 1 | 2 € – 4 € | B |  |
| **Comandi** | | **74 € – 171 €** | | |
| potenziometri singoli | 20 | 18 € – 40 € | B | 4 tagli, 5 GAIN, 5 POSITION, 5 WIDTH, ingresso |
| potenziometri doppi, GROWL e NASTRO | 2 | 2 € – 5 € | B |  |
| levette dei kill ON-OFF-(ON) | 5 | 30 € – 60 € | B |  |
| manopole | 22 | 24 € – 66 € | S |  |
| **Alimentazione** | | **68 € – 81 €** | | |
| alimentatore Yamaha PA-30, 17,5-0-17,5 V alternata, 1,4 A | 1 | 53 € – 53 € | V | Thomann, art. 119282, letto il 24/12/2026 |
| raddrizzatori, condensatori, regolatori, presa, interruttore | 1 | 15 € – 28 € | S | scheda ALIM |
| **Circuiti stampati** | | **57 € – 109 €** | | |
| 8 disegni da 100 x 100 mm, 5 copie l'uno | 8 | 32 € – 64 € | V | confronto prezzi pcbtools.eu: 4 $ a 2 strati, 8 $ a 4 strati |
| spedizione e dazio delle schede | 1 | 25 € – 45 € | S |  |
| **Telaio** | | **147 € – 207 €** | | |
| Modushop Slim Line 03/350, 3U, frontale 4 mm | 1 | 82 € – 82 € | V | lo spazio non e' un limite: si puo' salire a 4U |
| materiali per forare e stampare il frontale | 1 | 15 € – 35 € | S | lavoro di Filippo |
| cavetti fra le schede, distanziali, viti | 1 | 50 € – 90 € | S | di piu' che con due schede grandi |
| **Spedizioni** | | **60 € – 110 €** | | |
| 5-6 ordini | 1 | 60 € – 110 € | S |  |
| **Prova e correzioni** | | **77 € – 149 €** | | |
| secondo giro di schede: 3 disegni con spedizione | 1 | 37 € – 69 € | S | la schedina di prova e' la scheda TAGLIO stessa |
| pezzi di ricambio | 1 | 40 € – 80 € | S |  |

| Totale per un esemplare | IVA esclusa | IVA inclusa |
|---|---|---|
| se funziona al primo giro | 614 € – 1.061 € | **749 € – 1.294 €** |
| con correzioni e ricambi | 691 € – 1.210 € | **843 € – 1.476 €** |
| **versione scelta**: idem, con EQ a interruttori e kill comuni | 637 € – 1.102 € | **777 € – 1.344 €** |

Risparmi delle due scelte, IVA inclusa: EQ con gli interruttori dei tagli 53 € – 108 €; kill con chip comuni 13 € – 24 €.
<!-- /COSTO -->

Esclusi: lavoro, strumenti di misura, flight case. Gran parte della cifra è stima senza preventivo (fonte S).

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

1. Una scheda TAGLIO montata, come schedina di prova: disturbo a 250 kHz, colpo della manopola, rumore vero.
2. Pannello deciso da Filippo.
3. Ordine delle altre schede (già disegnate), montaggio, taratura.

Generati da: `python3 preamp/costo.py`, `python3 preamp/blocchi.py`, `python3 preamp/totale.py`.
Verificato in: conti sì / preventivi solo telaio e CD74HC4053 / banco no.
