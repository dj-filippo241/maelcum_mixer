# PREAMP: il 5-way come apparecchio separato

Progetto parallelo, nato il 2026-12-20 da una domanda di Filippo. Non tocca `docs/`, `sim/` e `pcb/`.
Stato: studio di fattibilità. Niente è simulato in LTspice, niente è costruito.

## Cosa è deciso

- **[F, 2026-12-20, «continui»]** I tagli delle bande si regolano con manopole continue, da muovere mentre si suona.

## Assunzioni di Claude, da confermare

- Mono, uscita unica: l'impianto entra nel VENU360 da un solo canale, e le casse le divide il VENU360.
- «Taglio» = confine fra due vie vicine. Cinque vie, quattro manopole.
- Corse che si toccano senza sovrapporsi [F, 2026-12-20, «si»; prima 120-400 / 600-2.400 / 3-10 kHz, coi buchi]. Da confermare all'ascolto:

| Manopola | Confine | Corsa | Oggi nel mixer (H) |
|---|---|---|---|
| 1 | SUB / KICK | 40-120 Hz | 60 |
| 2 | KICK / MID | 120-500 Hz | 250 |
| 3 | MID / HIGH | 500-2.700 Hz | 1.200 |
| 4 | HIGH / SUPER | 2,7-10 kHz | 8.000 |

## Topologia proposta

Ogni taglio è un filtro a variabili di stato del 4o ordine: quattro integratori, passa-basso e
passa-alto insieme, 24 dB/ottava. La fase si compensa in catena, dopo i kill:
`((SUB*A2 + KICK)*A3 + MID)*A4 + HIGH + SUPER`, con A2, A3, A4 allpass del 2o ordine.

- Servono 3 allpass invece dei 6 della banca del mixer (five-way §3.1). Vale anche per il mixer: da valutare alla ripresa.
- Integratori da accordare insieme: 4 sul taglio 1, 6 su ognuno degli altri. Totale 22 in mono.

## Numeri (`tagli_continui.py`, calcolo lineare ideale)

Somma a kill aperti: piatta in tutte le posizioni provate. Senza compensazione il buco va da -0,7 a
-3,2 dB, e arriva a -23 dB coi tagli 1 e 2 sovrapposti: la compensazione segue le manopole.

Scarto dal piatto se gli integratori non si muovono insieme (tagli H, 200 estrazioni):

| Errore di ogni integratore | Mediana | 95 % |
|---|---|---|
| ±0,5 % | 0,08 dB | 0,12 dB |
| ±1 % | 0,16 dB | 0,24 dB |
| ±5 % | 0,82 dB | 1,20 dB |
| ±20 % | 3,34 dB | 5,18 dB |

Calo della cassa KICK (VENU360 80/170 Hz LR4, rumore rosa) col kill KICK:

| Tagli 1 e 2 | Calo |
|---|---|
| 80 / 170, uguali al VENU360 | -6,4 dB |
| 60 / 250, oggi nel mixer | -12,9 dB |
| 40 / 400, KICK tutto largo | -23,3 dB |

Allargare la via approfondisce il kill. Uguagliare i tagli al VENU360 non conviene.

## Tecniche per muovere gli integratori insieme

Giudizi di Claude (deduzione), salvo dove c'è la fonte. Prezzi non cercati.

| Tecnica | Pezzi in mono | Giudizio |
|---|---|---|
| Pot a più sezioni | uno da 4 e tre da 6 sezioni | scartata: sezioni poco uguali fra loro, la somma perde dB |
| Resistenze commutate (interruttori veloci a ciclo variabile) | 22 interruttori, 4 generatori di ciclo | **prima scelta**: un pot semplice per taglio, precisione data da R e C |
| OTA LM13700 | 22 OTA, 11 chip | riserva: già usato nel filtro, ma più rumore e tarature |
| VCA V2181 | 22 chip | scartata: troppi chip |
| JFET come resistenza | 22 | scartata: distorsione e abbinamento |
| Pot digitali o DAC moltiplicatori | 22 canali | scartata: si muove a gradini, vuole un processore |
| Filtri a condensatori commutati | non contati | scartata: rumore e ripiegamento del clock |

## Da verificare

1. Resistenze commutate in LTspice: residuo della commutazione, rumore, distorsione, corsa, manopola mossa in fretta. Se non regge si passa all'OTA.
2. Tolleranza dei condensatori: ±1 % su ogni integratore vale già 0,24 dB.
3. Ingresso e uscita bilanciati, alimentatore, telaio, pannello (decide Filippo).
4. Costo completo e confronto con Sage e S&P (`dubthumb/ricette/sostituto-ligwa.md`).

Verificato in: Python sì / LTspice no / Live no.

## Pagina di prova (2026-12-20)

`preamp/prova/index.html`: file unico, si apre col doppio clic in Chrome. Si carica un brano dal computer
(WAV, AIFF, FLAC, MP3) e si suona il preamp mono coi quattro tagli continui.

- Motore: il lato L del 5-way del banco (`web/dsp/mc-5way-s-l.js`), copiato da `genera.mjs`. Cambiano solo i tagli. GROWL MEDI = FISSI +3.
- È il modello del suono: rumore, residui della commutazione ed errori di inseguimento del circuito non ci sono.
- Comandi e disposizione sono di servizio. Il pannello lo decide Filippo.
- Il motore si carica da un indirizzo `data:`: con `blob:` Chrome lo rifiuta da `file://`.
- Dopo una modifica: `node preamp/prova/genera.mjs && node preamp/prova/prova.mjs`.

Misure di `prova.mjs`: coi tagli 60/250/1,2k/8k l'uscita è identica al banco; somma piatta entro 0,001 dB in
sei posizioni, anche con due tagli vicini sulla stessa frequenza; kill KICK -19,5 dB (60/250) e -34,1 dB (40/400) al centro;
29 % di un core con GROWL e NASTRO a metà.

Verificato in: node sì / Chrome muto sì (WAV e AIFF, kill, tagli, manopole, nessun errore) / ascolto di Filippo no / LTspice no.
