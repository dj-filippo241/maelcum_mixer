# CELLA EQ: una banda con GAIN, POSITION e WIDTH (2026-12-20, todo 641)

Scheda da 100 x 80 mm, 4 strati. Se ne montano cinque, in fila; cambiano solo i valori. Il disegno porta i valori della banda 3 (MID).

Circuito stampato: **PASSA** al primo tentativo, 0 aperti, 0 errori. Nessun nodo a massa virtuale supera la soglia di disturbo
dall'impulso. Piste oltre il consigliato: M1 45 mm, NS 38 mm (consigliati 25), e i fili di GAIN e WIDTH (100 e 85 mm, a bassa impedenza).

## GAIN

Il cablaggio del 5-way (pot fra +DQ e -DQ) a sinistra passa oltre il buco: era il todo 132. Qui il pot sta fra massa e DQ, e una
resistenza fissa da -DQ fa il buco. Pot singolo 10k lineare con scatto al centro.

| Manopola | 0 % | 10 % | 20 % | 30 % | 40 % | 50 % | 60 % | 70 % | 80 % | 90 % | 100 % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SUB, KICK, MID | -55,6 | -7,9 | -4,8 | -2,9 | -1,5 | 0,0 | 1,6 | 3,4 | 5,8 | 9,2 | 15,0 |
| HIGH | -55,6 | -7,9 | -4,5 | -2,7 | -1,3 | 0,0 | 1,4 | 2,9 | 4,9 | 7,6 | 12,1 |
| SUPER | -55,6 | -7,6 | -4,1 | -2,3 | -1,1 | 0,0 | 1,1 | 2,2 | 3,7 | 5,7 | 9,0 |

**Taratura**: trimmer RV1 (CENTRO), 0 dB con la manopola sullo scatto. Copre pot con tolleranza +-20 %. È l'unica taratura della scheda.
La curva è [PROVVISORIA] fino all'ascolto di Filippo. La pagina di prova la segue dal 24/12 (dec. 214).

## Varianti

| | 1 SUB | 2 KICK | 3 MID | 4 HIGH | 5 SUPER |
|---|---|---|---|---|---|
| Corsa di POSITION, Hz | 20 - 121 | 78 - 395 | 250 - 1502 | 789 - 5151 | 3081 - 19451 |
| A metà manopola, Hz | 49 | 176 | 613 | 2048 | 7669 |
| Massimo del GAIN | +15 dB | +15 dB | +15 dB | +12 dB | +9 dB |
| C7 C8 | 100 nF | 47 nF | 10 nF | 4,7 nF | 1 nF |
| R9 R10 | 12,4k | 8,06k | 10k | 6,34k | 7,5k |
| R13 (massimo del GAIN) | 1,33k | 1,33k | 1,33k | 1,87k | 2,67k |
| R25 sopra POSITION | 402 | 470 | 402 | 300 | 470 |
| R26 sotto POSITION | 2,55k | 3k | 2,55k | 2,4k | 2,4k |
| R27 piega della corsa | 1,37k | 1,5k | 1,37k | 1,5k | 1,2k |

## Cavi

- IN e OUT (J2): le celle stanno in fila, OUT di una va a IN della dopo. Ogni cella inverte la polarità: cinque celle la invertono.
  La somma finale della KILL inverte anche lei, quindi alla COLORE il segnale arriva diritto.
- TRI (J6): lo stesso triangolo a 250 kHz dei tagli. La scheda non ne fa uno suo.
- Il secondo filtro a 60 kHz sta all'ingresso della COLORE, così le cinque celle restano uguali. Lì sta anche l'accoppiamento in alternata.

## Controlli fatti

`simula.py` ricava i netlist dai collegamenti della scheda; interruttori mediati, resistenze commerciali.

| Prova, cinque bande | Esito |
|---|---|
| GAIN al massimo | +15,0 / +15,0 / +15,0 / +12,1 / +9,0 dB |
| GAIN sullo scatto | 0,0 dB su tutta la banda |
| GAIN a sinistra | buco da -53 a -76 dB (dipende dalle resistenze allo 0,1 %) |
| WIDTH | Q da 3,0 a 0,3; circa 1 a metà. Il massimo del GAIN non cambia |
| POSITION | come in tabella: capi entro il 3 % delle corse del 5-way |

Non rifatti su questa scheda: rumore, distorsione, cinque celle che commutano insieme (`../../sim/RISULTATI-eq-kill.md` li ha sulla cella di partenza).

Rifare: `<python di KiCad> preamp/pcb/cella-eq/cella-eq.py`, poi `simula.py` e `sim/run_ltspice.sh`.

## Correzione del 2026-12-20, dopo il confronto con progetti pubblicati

C90, elettrolitico da 10 uF 25 V, fra massa e -4V5 accanto a U9: il LM337L lo chiede per non oscillare (TI SNVS780E). Prima c'erano solo
ceramici. C5 e C6 spostati di 0,6 mm per fargli posto; le sigle degli altri pezzi non cambiano. Rifatta: PASSA. Prove: `../../confronto-schede.md`.

C91, lo stesso elettrolitico fra +4V5 e massa (sì di Filippo, 2026-12-20): smorza il LM317L coi ceramici. In uscita ci sono ora 20 uF:
sopra 10 uF onsemi consiglia un diodo da uscita a ingresso, per un ingresso messo in corto. Non c'è: a 4,5 V l'energia è poca [valutazione mia].

## Correzioni del 2026-12-23, dopo la revisione indipendente

- **10 pF C0G** (sigle da C101) fra ingresso invertente e uscita: NS, NO, NI. La capacità d'ingresso dell'op-amp toglieva margine di stabilità.
  Margine di fase, modello `../stabilita.py` (op-amp lineare con 8 pF d'ingresso e 4 pF di pista): NS da 32 a 80 gradi, NI da 26 a 65. Al banco: onda quadra e oscilloscopio.
- U9 è **LM337LM/NOPB** (TI): il codice onsemi di prima non risulta in vendita. Stesso contenitore, stessi piedini (revisione del 23/12).
- Serigrafia: nome della scheda e nome di ogni filo accanto ai connettori.
- C7 e C8 da 100 e 47 nF: al 5 %, scelti uguali col capacimetro. All'1 % non si trovano (`../../datasheet.md`).
