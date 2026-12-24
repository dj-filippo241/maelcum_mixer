# MOLLY MILLIONS: parte davanti simulata (2026-12-24)

> Valori della parte davanti cambiati lo stesso giorno per usare pezzi di FLETCHER e AEROL (`acquisti/`). I numeri qui
> sotto sono dei valori nuovi, rifatti tutti, con due BCM857BS al posto del THAT 320 (modello del transistor scritto a memoria).
Netlist: `comune.inc`, `lfo.inc`, `voce.inc`, inclusi da `lfo-*`, `riparti-*`, `voce-*`, `insieme`. LTspice 26.0.2, 27 °C
dove non è scritto. Alimentazione da zero in 20 µs: coi 9 V già presenti il `.op` falliva e un giro durava 40 s invece di 0,5.

## LFO (`lfo-a/b/c.cir`, `confronta_onde.py`)

| VELOCITÀ | Circuito | Pagina |
|---|---|---|
| 0 | 0,114 Hz | 0,10 Hz |
| 0,45 | 1,42 Hz | 1,30 Hz |
| 1 | 31,7 Hz | 30 Hz |

Forma contro la pagina, a PROFONDITÀ tutta (±2 ottave), errore massimo: sega 0,06 ottave, quadra 0,01, triangolo 0,12,
seno 0,32 (diodi). Escluso l'1 % attorno al ritorno della rampa e, per la quadra, il 4 % attorno al fronte.

## RIPARTI (`riparti-0/1.cir`)

Dente di sega, pulsante a 1,000 s. A 1,002 s l'onda sta a −1,46 V (dritta) o +1,46 V (rovesciata), cioè all'inizio.
L'estremo è ±1,5 V.

## Voce (`voce-*.cir`, trimmer a 270k)

| PITCH | Circuito | Pagina |
|---|---|---|
| 0 | 60,9 Hz | 60 Hz |
| 0,25 | 164 Hz | 160 Hz |
| 0,5 | 427 Hz | 424 Hz |
| 0,75 | 1109 Hz | 1128 Hz |
| 1 | 3327 Hz | 3000 Hz |
| 0, LFO al minimo | 15,5 Hz | 15 Hz |
| 1, LFO al massimo | 13,6 kHz | 12 kHz |

Temperatura (`voce-*-t10/t40`): a metà corsa 426,7 e 429,1 Hz. Agli estremi 54,3 e 66,7 Hz, 3930 e 2970 Hz a 10 e 40 °C:
fra 10 e 40 °C circa 3-5 semitoni, verso il centro quando scalda. Nessuna compensazione (vedi `docs/fase4/molly.md` §4).

## Insieme (`insieme.cir`)

PITCH 60, PROFONDITÀ 40, triangolo: a regime nota da 370 a 1042 Hz, contro 360-1092 della pagina. VMID si muove di 9 mV.
Il primo giro dopo l'accensione parte da 0 V e non da 2,25: la nota lì scende sotto il minimo.

## Schema

`confronta_schema.py`: 50 R e C uguali per nodi e valore fra netlist e `pcb/molly/molly.py`. I tre che stampa come diversi
sono il 47k di PROFONDITÀ (sta in `insieme.cir`), il 750k (nel netlist è sommato al trimmer) e l'1k del LED (`led.cir`).

## Non simulato

- TLC555 vero: macro mia, col partitore interno di CONT e il ritardo dedotti. L'intonazione si tara col trimmer.
- Dal passa-alto a 31 Hz in poi: vale `sim/lickshot/RISULTATI-scheda.md`. Lì il condensatore è 100 nF, qui due in serie: 32 Hz coi valori della dec. 211.
- Il divisore CD4013, il rimbalzo dei pulsanti, rumore, clock del BBD.

Verificato in: Python sì (confronto con la pagina) / LTspice sì (parte davanti) / Live no.

## LED (`led.cir`, dec. 207)

Corrente da 0,59 mA (onda in basso) a 3,44 mA (onda in alto).

## Valori comuni (2026-12-24, dec. 211)

Resistenze rare rifatte con due comuni in fila; trimmer di intonazione a ~330k. Tutto rifatto coi valori nuovi.

| Prova | Esito |
|---|---|
| PITCH a 0, 25, 50, 75, 100 % | 61,7 / 164,6 / 427,5 / 1100 / 3280 Hz |
| Velocità LFO, minimo, metà, massimo | 0,111 / 1,410 / 32,55 Hz |
| Scarto delle onde dalla pagina, ottave | triangolo 0,13, sega 0,06, quadra 0,01, seno 0,33 |
| Temperatura 10 e 40 °C, metà corsa | 426,2 e 428,3 Hz |
| Temperatura, estremi | 55,2 e 66,8 Hz; 3856 e 2941 Hz |
| `insieme.cir` | nota da 371 a 1042 Hz |

`confronta_schema.py`: 54 uguali; i «diversi» sono il 47k, l'1k del LED e i 470k + 220k sommati al trimmer nel netlist.
