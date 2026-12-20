# Tagli continui a resistenze commutate: risultati (2026-12-20, todo 639)

**Verdetto: in simulazione reggono, con condensatori all'1 % e commutazione a 250 kHz centrata.** Serve un prototipo
per il disturbo a 250 kHz e per l'offset. La riserva OTA non serve per ora.

## Circuito

Un interruttore SPDT (CD74HC4053, ±4,5 V) per integratore: la resistenza va al nodo a massa virtuale per la frazione D del
periodo, a massa per il resto. Frequenza = D x massimo. Un triangolo solo a 250 kHz e un comparatore per manopola.
D va dal 17 % al 95 %.

| Taglio | Corsa | C | R |
|---|---|---|---|
| 1 | 40-120 Hz | 100 nF | 12,6 k |
| 2 | 120-500 Hz | 47 nF | 6,4 k |
| 3 | 500-2.700 Hz | 10 nF | 5,6 k |
| 4 | 2,7-10 kHz | 2,7 nF | 5,6 k |

In mono: 22 interruttori (8 chip da 3), 37 op-amp, 22 condensatori. Valori [PROVVISORI].

## Numeri

| Prova | Risultato | Da |
|---|---|---|
| Somma, commutazione esatta a 250 kHz, 7 posizioni | ±0,011 dB | `banca_pwm.mjs 250` |
| Lo stesso a 100 kHz / con impulso a dente di sega | fino a 0,07 / 0,10 dB | `banca_pwm.mjs 100`, `250 dente` |
| Somma con op-amp OPA1654, banca mediata | da -0,080 a +0,103 dB | `banca-ac.cir` |
| Scarto con condensatori ±1 %, ritardi ±5 ns (95 % dei casi) | 0,26-0,29 dB | `tolleranze.py` |
| Lo stesso con condensatori ±5 % / ±0,25 % | 1,29 / 0,16 dB | `tolleranze.py` |
| Kill KICK al centro, 60/250 e 40/400 | -19,5 e -34,1 dB, come il modello ideale | `banca_pwm.mjs 250` |
| Distorsione a +10 dBu interni, 1 e 5 kHz (Partial) | fino a 0,001 % | `cella-27.cir`, `cella-80.cir` |
| Tutto il residuo dopo il filtro a 60 kHz (Total) | 0,001-0,052 % (è commutazione, non armoniche) | idem |
| Rumore della banca, tutto il ripiegamento compreso | da -91,2 a -89,2 dBu A | `banca-rumore.cir`, `rumore.py` |
| Spostamento dell'offset muovendo il taglio 4 da 2,7 a 8 kHz | 17 mV | `cella-*.cir`, con 5 pC ipotizzati |

Rumore nel modulo: la banca lavora 6 dB sotto, quindi in uscita vale circa -84,6 dBu A. Sommata al 5-way intero di oggi
(-85,9, che contiene già la banca vecchia) dà al massimo circa -82 dBu A: sotto il limite di -80 del modulo [deduzione].

## Vincoli che ne escono

1. Impulso centrato (triangolo, non dente di sega) e un orologio solo per tutti i tagli.
2. Filtro passa-basso a 60 kHz fra la banca e GROWL/NASTRO: prima del filtro il residuo a 250 kHz arriva a -26 dB e i saturatori lo mescolerebbero alla musica.
3. Filtro anti-radio all'ingresso: quello che arriva vicino a 250 kHz scende in banda audio.
4. Condensatori ±1 % o scelti a gruppi. Gli integratori di uno stesso taglio sullo stesso chip o su chip dello stesso lotto.
5. Accoppiamento in alternata o servo dopo la banca, per l'offset che si muove con la manopola.

## Limiti

- `cella-*` commuta solo il taglio 4; la banca intera che commuta è calcolata con op-amp ideali.
- Buco fra i contatti 5 ns, 10 pF e 5 pC sono ipotesi: il datasheet TI (SCHS122O) non dà la carica iniettata. Ron 40 ohm tipici, 120 massimi, dal datasheet; nei conti 60.
- Il modello dell'OPA1654 è lineare: la sua distorsione non c'è. Non simulati: disturbo irradiato, masse, manopola mossa in fretta nel circuito commutato.

Rifare: `python3 preamp/sim/genera_netlist.py`, poi `sim/run_ltspice.sh preamp/sim/<nome>.cir`.

Verificato in: calcolo esatto sì / LTspice sì (coi limiti sopra) / banco no / ascolto sul modello ideale.
