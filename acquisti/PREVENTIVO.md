# Preventivo: 1 FLETCHER + 1 MOLLY MILLIONS + 1 AEROL (2026-12-24, richiesta di Filippo)

Saldato in fabbrica (JLCPCB). **Telai e frontali li fa Filippo: qui non ci sono** (sue parole: «vorrei che mi saldassero le parti in
fabbrica, frontali e telai li faccio io»). Euro, IVA compresa. Calcolo: `python3 acquisti/preventivo.py`. Cambio BCE del 23/12:
1 € = 1,0678 $. Margine (stima): ±15 % le prime due, ±25 % l'AEROL. V = letto oggi, P = dal 18/12, S = stima. Niente è ordinato.

| Voce | FLETCHER da sola | MOLLY da sola | AEROL da solo | Insieme | Fonte |
|---|---|---|---|---|---|
| Circuiti stampati JLCPCB, 5 per tipo (il minimo) | 47 | 53 | 227 | 327 | V, IVA S |
| Montaggio e pezzi, 2 copie (il minimo) | 72 | 97 | 953 | 1123 | V le prime due, AEROL calcolo; IVA S |
| Spedizione JLCPCB | 35 | 35 | 46 | 69 | V le prime due, resto S |
| Chip dell'eco e il suo clock, da infilare | 17 | 17 | 0 | 34 | V |
| Pot | 23 | 24 | 70 | 117 | V; AEROL S (22, anche doppi e a scatto) |
| Manopole, levette, jack, prese, alimentatore, LED, fili | 30 | 43 | 158 | 230 | levette e PA-30 V, resto P / S |
| Spedizioni dei negozi | 35 | 35 | 45 | 50 | S |
| **Totale** | **260** | **304** | **1499** | **1950** | |

- **Prezzi letti su JLCPCB coi file veri** (24/12, senza spedizione): FLETCHER 98,12 € (circuiti 38,81 + montaggio e pezzi 59,31);
  MOLLY 122,70 € (43,12 + 79,58). Il sito non dice se l'IVA è compresa: qui è aggiunta per prudenza.
- Separate 2062, insieme 1950: 112 in meno, tutti di spedizioni. Prima dei valori comuni e dell'OPA1679 la stima era 2136.
- **La fabbrica monta minimo 2 copie**: i pezzi montati sono pagati doppi e resta una seconda serie di schede montate per ogni macchina.
- **AEROL in 4 pannelli** (`preamp/fabbrica.py`): 4 TAGLIO; 5 EQ e un posto vuoto (200 × 240); KILL, GROWL, IO, LED; NASTRO e ALIM (200 × 100).
  Montaggio 695 $, contro 1.070 una scheda alla volta (`python3 acquisti/montaggio_aerol.py`). Se la fabbrica chiede un sovrapprezzo
  per più disegni in un pannello, qui manca. NASTRO e ALIM non sono pronte da ordinare: per questo stanno da sole.
- I pezzi coi piedini non pagano il sovrapprezzo per tipo: FLETCHER ne paga 5, MOLLY 9 (letto sul sito).
- L'AEROL a mano costava ~683 senza telaio: la saldatura in fabbrica vale circa 780.

**Resta da fare a mano:** i 14 pot di FLETCHER e MOLLY (gli Alpha non sono in catalogo; si possono spedire alla fabbrica), i chip dell'eco e
l'LM3915 negli zoccoli, i fili di levette, jack, prese e pot dell'AEROL. LM337LM da far cercare alla fabbrica.

## Pezzi più comuni: cosa è cambiato (fatto il 2026-12-24, dec. 211)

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

Il 110k resta solo nel triangolo di MOLLY. Le due schede sono ridisegnate e passano i controlli.

| Chip | Cambio | Risparmio | Giudizio |
|---|---|---|---|
| AEROL: 26 OPA1654 (2,64 $) | OPA1679 (0,77 $), stessi piedini | ~111 (2 copie) | **sì**: rumore uguale (4,5 nV/√Hz), banda 16 invece di 18 MHz, 9 invece di 10 V/µs |
| FLETCHER e MOLLY: 14 TLC2272 per coppia di macchine | TL072 | ~14 (28 pezzi: 2 schede per tipo) | no: a 9 V il TL072 non arriva vicino all'alimentazione (deduzione, non simulato) |
| TLC555, CD4013, CD4046, CD4069, BCM857BS | nessuno | - | costano già 0,17-0,69 $ |

AEROL, resistenze all'1 %: rifatte con valori comuni le manopole di TAGLIO 1 e 3, EQ KICK, HIGH e SUPER (capi della corsa spostati al massimo
del 3,2 %), i regolatori locali (4,44 V invece di 4,48), il LED (soglie 0,35-0,48 dB più basse) e un partitore della IO. Restano 17
sovrapprezzi. Lasciate precise TAGLIO 2 e 4, EQ SUB e MID: coi valori comuni si spostavano di più. Anche quelle allo 0,1 % restano (54).

## File per la fabbrica (FLETCHER e MOLLY caricati solo per il prezzo; AEROL non caricato)

| Macchina | Cartella | Pezzi montati |
|---|---|---|
| FLETCHER | `pcb/lickshot/fabbrica/` | 100 |
| MOLLY MILLIONS | `pcb/molly/fabbrica/` | 161 |
| AEROL, 4 pannelli | `preamp/fabbrica/taglio`, `eq`, `misto`, `nastro-alim` | vedi sotto |

In ogni cartella: circuito stampato (`gerber.zip`), elenco pezzi, posizioni, e `a-mano.csv` con i pezzi che la fabbrica non ha.

Da guardare prima di caricarli:
- **Verso dei pezzi**: corretto codice per codice (`GIRA_COD` in `pcb/tools/fabbrica.py`), misurato con `pcb/tools/versi_jlc.py` contro il
  catalogo. Si riguarda comunque nell'anteprima prima di pagare: un codice cambiato può avere un verso diverso.
  AEROL, 22 codici non controllati (il catalogo ha bloccato le richieste): connettori a 7, 8 e 11 vie, LED 0805, diodo SOD-323, relè,
  alcuni chip SOIC ed elettrolitici. Hanno il verso della loro forma; si guardano nell'anteprima quando si carica l'AEROL.
- **AEROL, relè**: il codice era del G6K-2F-Y, che ha i piedini a passo diverso (Omron: 3,2 e 2,2 mm). La scheda vuole il G6K-2F: C397197,
  7,99 $, 30 pezzi disponibili il 24/12. Le due clip del fusibile si saldano a mano.
- **AEROL, 4 condensatori** (GROWL C4, C5, C13; NASTRO C6): all'1 % non ci sono, il codice nel file è al 5 %. I 6 da 2,7 nF di TAGLIO 4 al 2 %.
- **AEROL, pezzi non trovati**: LM337LM (10), film da 47 a 180 nF, elettrolitici bipolari, 100 nF C0G del LED, 5,1 nF, 11,1k.
- **AEROL, NASTRO**: i ponticelli PT1 e PT2 si saldano a mano, coi cappucci **chiusi**: così suona come approvato. Senza cappucci il suono cambia.
- **FLETCHER**: il film da 1 µF può essere più largo del disegno di 0,5 mm; il CD4046 in catalogo non è quello di Texas Instruments.

## Prima di pagare

1. Clock dell'eco, MN3102 (riletto il 24/12 sera): **OP Electronics, Italia, 4,50 €, 15 pezzi**; riserva electronic-studio.com, Germania,
   2,45 €, disponibile (spedizione in Italia non letta). Musikding esaurito. V3205SD da Musikding, 12,50 €, disponibile.
2. Lorlin CK1026: TME ne ha 0, minimo 50 pezzi; RS lo dà a 3,02 £ più IVA (risultato di ricerca, pagina non letta).
3. Retroamplis è chiuso dal 25/12 al 3/1.
4. Farnell scrive della partita IVA per gli ordini: controllare se vende a un privato.
5. AEROL, alimentatore: scelto lo Yamaha PA-30 (dec. 216), 53 € da Thomann, art. 119282, disponibile il 24/12. ALIM è ridisegnata.
   Prima di ordinare lo stampato: PA-30 in mano, tensione a vuoto misurata, presa a 3 poli trovata, prova al banco.
6. Pulsanti di MOLLY: INVERTI = PBS-11A, Pollin (Germania), 0,70 €, disponibile, spedizione in Italia 9,99 €. RIPARTI = PBS-11B:
   esaurito da Pollin il 24/12 in tutti i colori trovati; Lüdeke lo ha ma non spedisce fuori dalla Germania. Si riguarda a gennaio.
   Il 27/12 una ricerca lo dà da SOS Electronic, codice 44560: pagina non letta. Ordine per negozio: `ORDINE-GENNAIO.md`.
7. Le prove al banco e le verifiche nelle NOTE delle schede. AEROL: prima una scheda TAGLIO sola (`preamp/01-progetto.md`).

## Fonti lette oggi

- Schede e spedizione: https://cart.jlcpcb.com/quote (4 strati, 5 pezzi: 280 × 95 41,50 $, 360 × 95 46,10 $, 100 × 100 8 $; UPS da 25,68 $).
- Montaggio: https://jlcpcb.com/help/article/pcb-assembly-price. Pezzi e tipi «Basic»: catalogo JLCPCB via jlcsearch.tscircuit.com.
- OPA1679: https://www.ti.com/lit/ds/symlink/opa1679.pdf (SBOS855E); OPA1654: https://www.ti.com/lit/ds/symlink/opa1654.pdf (SBOS477B).
- Levette: https://it.farnell.com/multicomp-pro/1md5t1b1m1qe/interruttore-dpdt/dp/9473572 (2,79 € + IVA) e
  https://it.farnell.com/multicomp-pro/1ms5t1b1m1qe/interruttore-spdt/dp/9473475 (2,35 € + IVA). Tutte e due ON-OFF-(ON).
- Pot: retroamplis.com, articolo POT-A9F15P. Eco: https://www.musikding.de/V3205SD; clock:
  https://www.op-electronics.com/en/delay-chips/929-mn3102.html e https://electronic-studio.com/MN3102-BBD-clock-generator/driver_1.
- Pulsanti: https://www.pollin.de/p/einbau-druckschalter-pbs-11a-rund-ein-aus-schwarz-420468 e, a molla,
  https://www.pollin.de/p/einbau-drucktaster-pbs-11b-rund-schliesser-schwarz-420472; spedizione: https://www.pollin.de/versand-bezahlen.
- Frontali: modushop.biz, foratura (product_id 490) e stampa. Telaio 3U: 100,04 €. Telaio 1U: 18/12, non riletto.
