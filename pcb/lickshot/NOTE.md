# LICKSHOT, scheda unica v0.1-bozza (2026-11-18, todo 376)

Schema, PCB e distinta della lickshot in rack 1U (dec. 179-196), scritti col generatore. Fonte
unica: `lickshot.py`. Circuito da `docs/fase4/lickshot.md` v0.3 e dai netlist di `sim/lickshot/`
(`profondita.cir`, `giro-att14.cir`, `mix-uscita.cir`); comandi alle x di
`docs/pannelli/lickshot-1u.json` (dec. 196).

Rigenerare (~4 minuti; con `--solo-schema` pochi secondi):

```bash
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 pcb/lickshot/lickshot.py
```

## Stato

- **PASSA** v0.3 (2026-12-23, correzioni della revisione): Freerouting chiuso al 1o tentativo su 6, DRC senza
  errori né aperti, ERC 0. Controllo audio: A1 1, A2 2 (SATD ha 2 via), A3 7, A4 0. **Non ancora da ordinare**:
  vedi «Prima dell'ordine».
  - LED dell'LFO: U1D a riposo sta a 4,5 V e, collegato direttamente al rivelatore, teneva acceso il LED anche a
    FIRE aperto, contro la dec. 200. Ora 1 uF in serie (C12) e 1N4148W verso massa (D5). LTspice
    (`sim/lickshot/led-fire-prima.cir`, `led-fire.cir`), FIRE aperto: da 0,447 mA a meno di 1 nA; FIRE chiuso:
    0,447 mA a 64 e a 16 Hz.
  - VGG del BBD: 3,3 uF verso massa (C23), a 4 mm da U20.14, come nello schema del datasheet V3205D p. 4.
  - Connettori JST XH col verso obbligato: J1 (12 V) a 4 vie, J3 (uscita) a 3, J2 (FIRE) e J4 (accensione) a 2.
    J1 e J3 non si scambiano più. J2 e J4 si possono ancora scambiare, ma vanno a due contatti semplici.
  - Scritte in serigrafia: nome, funzione dei connettori, + e - su J1, S (segnale) e G (massa) su J3.
  - Distinta: codici dei pot e LED ad alta efficienza in `bom.csv`; pezzi non saldati in `bom-fuori-scheda.csv`.
- **PASSA** v0.2 (2026-12-18, dec. 201): pannello nuovo, specchiatura corretta, incavo per FIRE, pot
  Alpha RD901F-20. Freerouting chiuso al 2o tentativo su 6. Controllo audio: A1 1, A2 1, A3 7, A4 0.
  U6 = make-up + mix, U7 = buffer del giro + saturazione (prima mescolati: i passivi dei diodi
  finivano a 62 mm dal loro op-amp). Il circuito non cambia.
- PASSA con levetta e LED a FIRE (2026-11-19, dec. 199-200): Freerouting chiuso al 1o
  tentativo su 6. Controllo audio A2 da 4 a 7.
- PASSA a un BBD (2026-11-19, dec. 198): Freerouting chiuso al 4o tentativo su 6. Margine
  stretto: se un giro nuovo dà NON PASSA, alzare `d.route_tries`.
- PASSA a due BBD (2026-11-19, v0.1 corretta: RISULTATI-scheda §2-§3). Scheda allungata da 80 a 95 mm
  di profondità: col trimmer di taratura della make-up il blocco dell'eco non trovava più posto
  (due giri NON PASSA). Freerouting chiuso al 1o tentativo su 6 (`d.route_tries = 6`,
  `d.link_pairs = True` per i trimmer a reostato). Controllo audio A1 da 2 a 3.
- Giro del 2026-11-18 (280 x 80, prima delle correzioni): PASSA al 4o tentativo su 4.
- Silicio (dec. 198: un BBD e un clock): TLC2272 x5, CD4069UB, CD4046B, V3205D, V3102, 78L09, 78L05, 2N3904, 1N5819,
  1N4148 + 1N4148W x4 (v0.3). Trimmer: 2 polarizzazioni, 2 cancellazioni del clock, fondo scala di TEMPO
  (3266W), taratura del giro (3224W SMD 500k). Dopo la dec. 198: una polarizzazione e una
  cancellazione.
- Preventivi per 5 schede: `PREVENTIVI.md` (calcolati su 280 x 80).

## Forma della scheda

- 280 x 95 mm, 4 strati, orizzontale nel rack, componenti in alto. Bordo davanti (y = 95, in basso
  nel disegno) contro il pannello; la scheda copre le x da 85 a 365 mm del pannello (`X0`).
- **Difetto corretto il 2026-12-18**: fino alla v0.1 il bordo davanti era y = 0. Coi componenti in
  alto, ALTEZZA usciva a destra e LIVELLO ECO a sinistra: manopole specchiate rispetto al pannello.
  DRC e controllo audio non lo vedono: si controlla guardando la scheda dal lato del pannello.
- **Incavo** di 18 x 22 mm nel bordo davanti (`d.tacche`, nuovo in `pcbgen.py`): ci stanno il corpo
  e i fili della levetta FIRE, che ha l'asse a 6,5 mm dal piano della scheda.
- Pot Alpha **RD901F-20-15R1** (albero parallelo alla scheda, a 6,5 mm dal piano; boccola M7 lunga 5 mm: con un
  frontale da 4 mm il dado non entra e la scheda la reggono i distanziali). Impronta in `pcb/tools/maelcum_fp.pretty`, quote dal disegno
  Alpha TW-700147. Il fronte del corpo sporge 1,6 mm dal bordo. Al posto dei Bourns PTV09 scelti il
  21/11: i Bourns non hanno il 250k e il 100k C non si trova a magazzino. Il LED da 3 mm è a 90
  gradi (impronta Z 6 mm) e sporge 4 mm.
- Levetta di accensione (dec. 199) davanti a sinistra: fili su J4, in serie sul +12 V prima del
  1N5819. LED dell'LFO solo a FIRE premuto (dec. 200): U1D + 1 uF in serie + rivelatore di picco + 2N3904 sul catodo.
- FIRE (levetta ON-OFF-(ON), dec. 201, i due contatti in parallelo), jack d'uscita e presa DC stanno
  sui pannelli e arrivano coi fili: J2 (FIRE, dietro l'incavo), J3 (uscita) e J1 (DC) sul bordo dietro.
- Quattro fori M3 senza pad: la massa arriva solo dal MONO (RISULTATI §6).

## Prima dell'ordine

1. Un pot vero in mano: passo 2,5 mm, albero a 6,5 mm dal piano, piedino 1 a sinistra col tester, prova sulla
   stampa in scala 1:1.
2. Un V3205SD vero in mano: 15,24 mm fra i piedini 1 e 4.
3. Un MN3102 / V3102D / BL3102 disponibile (esaurito da Musikding il 2026-12-23).
4. Linguetta dei pot: il disegno Alpha ne mostra una larga 2 mm che sporge 0,7 mm dal fronte, 6 mm sotto l'asse.
   Il pannello non ha il foro: ~3 mm sotto ogni pot, oppure 1 mm d'aria fra pot e pannello. Da vedere sul pezzo.
5. I file per la fabbrica (Gerber, foratura, posizioni) non esistono ancora.

All'ascolto, non sull'ordine: con la porta vera del CD4069 l'LFO arriva a 28-30 colpi/s invece di 33 (simulato);
RV3 sposta solo ~14 ms e non recupera il +-20 % del pot TEMPO; accendere la FLETCHER col MONO chiuso (colpo
sotto l'udibile fino a ~4,5 V sul jack).

## Le scelte NOTA (da decidere o verificare)

1. Scheda orizzontale coi pot a 90 gradi: lickshot.md §5 lasciava aperta anche la scheda verticale.
   Coi comandi tutti in una riga (dec. 196) basta una scheda sola. [C] da confermare.
2. Altezza dei pot sulla scheda: l'albero sta a 17,45 mm dal fondo del pannello (y 27 su 44,45).
   Albero Alpha a 6,5 mm dal piano, scheda da 1,6 mm: distanziali da ~9,35 mm sul fondo del telaio,
   più lo spessore del fondo da togliere. Il LED va alla stessa altezza (Z dell'impronta).
3. ALTEZZA: reostato fra cursore e capo orario di un pot **logaritmico inverso (C)**: R scende in
   modo esponenziale, ottave uguali, nota che sale in senso orario (deduzione mia dal modello:
   `r_alt`). Un pot A coi capi scambiati NON fa la curva C. VELOCITÀ e TEMPO lineari; VOLUME e LIVELLO ECO A.
4. Saturazione del giro: i netlist hanno RIPETIZIONI x 1,1, partitore 15k/10k e x2,5. Qui il 1,1 è
   dentro il partitore (12,7k/10k = 0,44) e l'x2,5 resta dopo i diodi: un op-amp in meno.
   **Confermata** (RISULTATI-scheda §2): fondo corsa esatto (+0,83 dB), -0,7 dB a 1/4 e 3/4,
   -0,9 dB a metà. A RIPETIZIONI tutto il giro si tiene a 0,90 V, come la v0.2.
5. Uscite dei BBD: **corretta** il 2026-11-18. Lo schema d'applicazione del V3205D mette 100k
   per uscita (anche RL delle caratteristiche) e 5,6k + 5,6k per sommarle: qui 100k e il trimmer
   10k. Il cursore del trimmer (~3k) davanti ai 10k della make-up toglieva fino a 2,1 dB al giro:
   make-up ora con ingresso 47k e reazione 100k + trimmer 500k (taratura del giro, copre la
   dispersione di -4...+4 dB per chip del datasheet). RISULTATI-scheda §2.
6. Polarizzazione dei BBD: trimmer 10k fra +5 V e massa, 100k verso l'ingresso, 1 uF sul cursore.
   Ingresso dal dominio a 9 V con 1 uF, senza buffer (sorgente 8k del partitore -14 dB): costa
   0,7 dB, recuperati dal trimmer della make-up. Confermata. Lo schema d'applicazione tara lo
   stesso punto con un trimmer da 100k «per la minima distorsione»: si tara sul pezzo.
7. Clock (dec. 198): un solo V3102, R fra OX2 e OX1, C **220 pF** C0G fra OX3 e OX1 (MN3102
   p. 107, letto dall'immagine): 50-5 kHz, 41-405 ms. TEMPO = 250k + 22k + trimmer 10k.
8. Condensatori grandi in ceramica X7R 1206 (1 uF dei BBD e della make-up): film se all'ascolto
   si sente. Il 10 uF del colpo non c'è più: il colpo entra con 100 nF film e 110k (sotto).
9. FIRE: contatto in serie fra il guadagno del colpo e VOLUME (dec. 201: levetta, centro = aperto),
   100k verso VDD/2 a contatto aperto.
10. Pinout di V3102 e V3205D dai datasheet citati nella `desc` dei simboli. Il V3102 viene dal
    gemello MN3102: da confermare sul foglio CoolAudio o sul pezzo (lickshot.md §4).
11. **Corretta** il 2026-11-18: il colpo entrava con 10 uF -> partitore 1k/100 verso VMID. Il VCO
    gira sempre: a ogni fronte +-4 mA nel buffer di VDD/2, VMID scosso di +-0,2 V e disturbo nel
    giro anche a FIRE aperto. Ora 100 nF film -> 110k nell'invertente (19,1k): stesso plateau
    0,78 V, stesso passa-alto 14,5 Hz, VMID entro +-10 mV (RISULTATI-scheda §3).

Verificato in: Python no / LTspice sì (stadi audio della scheda col TLC2272 tarato sul modello TI,
BBD ideali: `sim/lickshot/scheda.inc`, RISULTATI-scheda.md) / Live no.

## Valori comuni (2026-12-24, dec. 211)

Le note sopra citano i valori di prima. Ora: 40,2k = 20k + 20k; 12,7k = 10k + 2,7k; 10,7k = 10k + 680; colpo 100 nF -> 100k con
15k + 2,4k di reazione (passa-alto 15,9 Hz); 3,3 uF = 2,2 + 1; 47 ohm in 0805. Guadagno del giro +0,035 dB (`scheda-anello`).
Scheda rigenerata: PASSA. File per la fabbrica: `python3 pcb/tools/fabbrica.py pcb/lickshot/lickshot.kicad_pcb`.
