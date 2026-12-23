# KILL: levette, kill della SUPER, somma finale, filtro a 60 kHz (2026-12-20, todo 641)

Scheda da 100 x 100 mm, 4 strati, una sola. Nessuna taratura.

## Come scatta un kill

1. La levetta chiude a massa (ON-OFF-(ON): su fisso, giù a molla). Antirimbalzo 1 ms.
2. Un comparatore vede la banda passare per lo zero. Un impulso di ~0,2 us fa copiare la levetta al flip-flop.
3. KILLn va alla scheda TAGLIO della banda (basso = spenta). Per la SUPER l'interruttore sta qui.

**Banda muta**: sulla soglia c'è un triangolo lento di +-13 mV a ~100 Hz, che non tocca l'audio. Lo zero arriva comunque entro ~10 ms.
Sostituisce il tempo massimo del 5-way: 8 chip di logica invece di 12 per cinque vie.

**Trovato in simulazione**: un diodo Schottky dal comparatore a +4,5 V perde ~1 uA; su 22k fa 20 mV e i kill delle bande mute non
scattano mai. Qui non c'è. Il 5-way ha lo stesso diodo verso +5VF (LA/RA) ma ha anche il tempo massimo: lì sposta solo la
soglia. Da riguardare alla ripresa del mixer.

## Controlli fatti

Netlist ricavati dai collegamenti della scheda (`simula.py`). Porte e comparatori sono modelli semplici coi ritardi.

| Prova | Esito |
|---|---|
| SUM_IN -> OUT e HP_IN -> OUT, 20 Hz-20 kHz | da 0 a -0,02 dB e da -0,05 a -0,07 dB |
| Filtro | -3 dB a 60 kHz, -37 dB a 250 kHz |
| SUPER spenta | -118 dB a 1 kHz, -92 dB a 20 kHz |

Valore della banda nell'istante del taglio e della riaccensione, segnale 2,19 V di picco (+6 dBu):

| Banda | Spegne | Riaccende |
|---|---|---|
| SUB 40 Hz | 4 mV | 5 mV |
| KICK muta | 0 | 0 |
| MID 500 Hz | 19 mV | 14 mV |
| HIGH muta con 1 mV di rumore | 0,3 mV | 0,2 mV |
| SUPER 10 kHz | 0,27 V | 0,24 V |

Le due bande mute hanno il comparatore al caso peggiore (6,6 mV, uno per verso) e scattano lo stesso, entro 9 ms dalla levetta.

La SUPER taglia a 0,27 V perché a 10 kHz un ritardo di ~2 us conta: dura poco e cade fra le frequenze della banda stessa.
Non simulati: carica iniettata dal 4053, rimbalzi veri della levetta, ascolto.

Circuito stampato: **PASSA** al primo tentativo in due giri su due, 0 aperti, 0 errori. Nessun disturbo sopra soglia su NS e F4
(ingressi delicati dell'audio). NS è lunga 54 mm contro i 25 consigliati. Undici piedini di alimentazione della logica stanno
a 5-9 mm dal loro condensatore, contro i 3 consigliati: sono ingressi fissi (preset, clear, comparatori liberi), accettati.

## Polarità

La somma finale inverte, le cinque celle EQ invertono: insieme tornano diritte. La COLORE non deve raddrizzare niente.

## Cavi

J2 dal TAGLIO 4 · J3 BAND dei quattro TAGLI · J4 alla CELLA EQ 1 · J5 KILL ai TAGLI · J6 levette · J7 alla scheda LED.

## Da verificare

- LM339B, non LM339: errore di soglia 3,5 mV massimo, 5,5 in temperatura (datasheet TI, tab. 6.7). Con isteresi e corrente d'ingresso
  fanno ~9 mV, sotto i 13 del triangolo. Il datasheet dà i numeri da 5 V in su; qui lavora a 4,48 V (funziona da 2 V).
- LED delle vie e meter: scheda a parte dietro il frontale, coi circuiti del 5-way (`docs/fase2/five-way-led-livello.md`).

Rifare: `<python di KiCad> preamp/pcb/kill/kill.py`, poi `simula.py` e `sim/run_ltspice.sh`.

## Correzione del 2026-12-20, dopo il confronto con progetti pubblicati

C90, elettrolitico da 10 uF 25 V, fra massa e -4V5 accanto a U9: il LM337L lo chiede per non oscillare (TI SNVS780E). Prima c'erano solo
ceramici. C5 e C6 spostati di 0,6 mm per fargli posto; le sigle degli altri pezzi non cambiano. Rifatta: PASSA. Prove: `../../confronto-schede.md`.

C91, lo stesso elettrolitico fra +4V5 e massa (sì di Filippo, 2026-12-20): smorza il LM317L coi ceramici. In uscita ci sono ora 20 uF:
sopra 10 uF onsemi consiglia un diodo da uscita a ingresso, per un ingresso messo in corto. Non c'è: a 4,5 V l'energia è poca [valutazione mia].

## Correzioni del 2026-12-23, dopo la revisione indipendente

- **10 pF C0G** (sigle da C101) fra ingresso invertente e uscita: NS. La capacità d'ingresso dell'op-amp toglieva margine di stabilità.
  Margine di fase, modello `../stabilita.py` (op-amp lineare con 8 pF d'ingresso e 4 pF di pista): NS da 5 a 67 gradi (15 pF per lato dell'interruttore compresi). Al banco: onda quadra e oscilloscopio.
- U9 è **LM337LM/NOPB** (TI): il codice onsemi di prima non risulta in vendita. Stesso contenitore, stessi piedini (revisione del 23/12).
- Serigrafia: nome della scheda e nome di ogni filo accanto ai connettori.
