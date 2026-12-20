# Rumore dell'intero preamp (2026-12-20, todo 641)

Metodo: V(onoise) a 16 punti, 20 Hz-20 kHz, pesato A (`sim/mic/noise_total.py`). KILL, GROWL + NASTRO e IO dai netlist delle schede vere
(`rumore-catena.py`, che scrive `rum-*.cir`). Tagli ed EQ dalle prove già fatte, caso peggiore. Somma in potenza.

| Pezzo | dBu A |
|---|---|
| Quattro TAGLI insieme (`RISULTATI-tagli-continui.md`) | -89,2 |
| Cinque EQ, posizioni peggiori (`RISULTATI-eq-kill.md`) | -92,1 |
| KILL, somma e filtro | -107,8 |
| GROWL + NASTRO, manopole a zero | -100,3 |
| ... GROWL a metà / al massimo | -89,1 / -79,0 |
| ... NASTRO a metà / al massimo | -94,9 / -91,9 |
| IO, INGRESSO a tre quarti / a sinistra | -102,4 / -104,6 |

| Intero preamp | dBu A |
|---|---|
| piatto, GROWL e NASTRO a zero | -87,1 |
| NASTRO al massimo | -80,0 |
| GROWL a meta' | -85,1 |
| GROWL al massimo | -78,3 |

- Il volume INGRESSO sta davanti a tutto: abbassarlo non abbassa questo rumore.
- Limite di riferimento del mixer: -78 (dec. 89). Passa in ogni caso, al massimo del GROWL di poco.
- Il GROWL al massimo spinge i bassi di 20 dB a basso livello: è la sua natura, non un difetto della scheda.
- Non compreso: residuo dell'orologio a 250 kHz, ronzio dei cavi, rumore vero del 4053. Il guadagno del colore sui pezzi precedenti è preso a 1 kHz.
