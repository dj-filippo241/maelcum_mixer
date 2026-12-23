# TAGLIO: un taglio continuo (2026-12-20, todo 641)

Scheda da 100 x 100 mm, 4 strati, 98 componenti compresi fori e punti di misura. Se ne montano quattro uguali; cambiano solo i valori.
La prima è il **taglio 4** (2,7-10 kHz) e fa da MASTER, cioè porta il triangolo a 250 kHz. Si prova da sola al banco.

Il kill della banda sta qui e non sulla scheda KILL: il chip deve stare sul nodo di somma, che non può viaggiare su un cavo.
Sulla scheda KILL restano la logica dei cinque kill, il kill della SUPER, la somma finale e il filtro a 60 kHz.

## Esito del circuito stampato

**PASSA** al primo tentativo di Freerouting: 0 collegamenti aperti, 0 errori di distanza.
I posti dei chip sono scelti a mano (`POSTI` in `taglio.py`): col piazzamento automatico l'impulso a 250 kHz correva accanto ai nodi
a massa virtuale (fino a 0,25 pF stimati, soglia 0,05). Ora nessun nodo supera la soglia.
Restano sopra la lunghezza consigliata di 25 mm i nodi M1-M6, SS, PW e SW: da 25 a 67 mm, il peggiore è M4. Accettato per la
prima prova; se il banco mostra disturbo, si accorciano per primi.

## Varianti

| | Taglio 1 | Taglio 2 | Taglio 3 | Taglio 4 |
|---|---|---|---|---|
| Corsa | 40-120 Hz | 120-500 Hz | 500-2.700 Hz | 2,7-10 kHz |
| C degli integratori (C7 C8 C9 C14 C17 C18) | 100 nF | 47 nF | 10 nF | 2,7 nF |
| R degli integratori (R12 R13 R14 R16 R32 R33) | 12,4k | 6,34k | 5,49k | 5,49k |
| R41 sopra la manopola | 750 | 549 | 442 | 604 |
| R42 sotto la manopola | 5,49k | 3,65k | 2,8k | 4,22k |
| R43 piega della corsa | 1,96k | 1,74k | 1,5k | 1,78k |
| Non montare | U3, R21 R22 R23 R28 R29 R32 R33, C17 C18 e i tre dell'orologio | R34 R35; C21 = 0 ohm | R34 R35; C21 = 0 ohm | niente (MASTER) |

R34, R35 e C21 fanno il triangolo: montati su una scheda sola, altrimenti due orologi battono fra loro.

## Cavi

- IN del taglio 1 = ingresso; HP_OUT di ogni taglio va a IN del taglio dopo.
- SUM_OUT di ogni taglio va a SUM_IN del taglio dopo.
- HP_OUT del taglio 4 = banda SUPER. SUM_OUT del taglio 4 = somma delle altre quattro.
- TRI in parallelo su tutte. KILL_N a massa = banda spenta; staccato = accesa.

## Controlli fatti

`simula.py` ricava i netlist dai collegamenti della scheda, non dal circuito di partenza.

| Prova | Esito |
|---|---|
| Banda bassa + uscita alta, 20 Hz-20 kHz, valori commerciali | da -0,12 a +0,05 dB |
| Catena SUM_IN -> SUM_OUT | da -0,09 a +0,01 dB |
| Uscita alta e banda a 5,26 kHz (incrocio a 5,26 kHz) | -6,3 e -5,9 dB |
| Kill chiuso | muto (interruttore ideale; col chip vero `../../sim/RISULTATI-eq-kill.md`) |
| Triangolo | 251 kHz, da 0,2 a 4,3 V |
| Ciclo con la manopola a zero, metà, fondo | 26,7 / 49,8 / 94,2 % = 2,8 / 5,2 / 9,9 kHz |

Il comparatore è un modello semplice col ritardo del datasheet. I numeri dell'incrocio non contano la dispersione dei condensatori.

## Prove al banco, nell'ordine

1. Solo alimentazione: ±17 V, ±4,48 V, corrente sotto 60 mA per ramo [stima].
2. TP2 triangolo, TP1 impulso: frequenza 250 kHz +-10 %, l'impulso si allarga girando la manopola.
3. IN con un brano, uscita HP_OUT e TP4: ascolto dei due lati del taglio e della somma.
4. Manopola girata piano e in fretta, senza musica e con musica: colpi e fruscio.
5. KILL_N a massa e aperto: scoppio (qui scatta secco, senza il taglio allo zero).
6. Disturbo a 250 kHz su HP_OUT e SUM_OUT, con oscilloscopio. Al computer: rumore e distorsione fino a 20 kHz.

## Da decidere prima dell'ordine

- Condensatori da 100 nF e 47 nF C0G 1 % in 1206: reperibilità da verificare. Riserva: 5 % scelti col capacimetro.
- Protezione dall'alimentazione rovesciata: non c'è, J1 ha il verso obbligato.

Rifare: `<python di KiCad> preamp/pcb/taglio/taglio.py`, poi `simula.py` e `sim/run_ltspice.sh`.

## Correzione del 2026-12-20, dopo il confronto con progetti pubblicati

C90, elettrolitico da 10 uF 25 V, fra massa e -4V5 accanto a U9: il LM337L lo chiede per non oscillare (TI SNVS780E). Prima c'erano solo
ceramici. C5 e C6 spostati di 0,6 mm per fargli posto; le sigle degli altri pezzi non cambiano. Rifatta: PASSA. Prove: `../../confronto-schede.md`.

C91, lo stesso elettrolitico fra +4V5 e massa (sì di Filippo, 2026-12-20): smorza il LM317L coi ceramici. In uscita ci sono ora 20 uF:
sopra 10 uF onsemi consiglia un diodo da uscita a ingresso, per un ingresso messo in corto. Non c'è: a 4,5 V l'energia è poca [valutazione mia].

## Correzioni del 2026-12-23, dopo la revisione indipendente

- **10 pF C0G** (sigle da C101) fra ingresso invertente e uscita: SV, SH, SS, SW. La capacità d'ingresso dell'op-amp toglieva margine di stabilità.
  Margine di fase, modello `../stabilita.py` (op-amp lineare con 8 pF d'ingresso e 4 pF di pista): SH da 24 a 78 gradi, SW da 21 a 74, SS da 39 a 86. Al banco: onda quadra e oscilloscopio.
- U9 è **LM337LM/NOPB** (TI): il codice onsemi di prima non risulta in vendita. Stesso contenitore, stessi piedini (revisione del 23/12).
- Serigrafia: nome della scheda e nome di ogni filo accanto ai connettori.
- U1 e U2 spostati di pochi millimetri per far posto ai condensatori.
- Condensatori da 100 e 47 nF: al 5 %, scelti uguali col capacimetro. All'1 % non si trovano (`../../datasheet.md`).
