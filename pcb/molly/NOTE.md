# MOLLY MILLIONS, scheda unica v0.1 (2026-12-24)

Fonte unica: `molly.py`. Rigenerare (~2 minuti): Python di KiCad, `pcb/molly/molly.py`; con `--solo-schema` pochi secondi.

**PASSA**: Freerouting chiuso al 1o tentativo su 6, DRC senza errori né aperti, ERC 0. Controllo audio: A1 8, A2 12, A4 0, A5 0.
Restano avvisi di serigrafia (scritte sovrapposte). **Non da ordinare**: vedi sotto.

- 360 × 95 mm, 4 strati, componenti sopra. Copre le x da 32 a 392 mm del pannello. Bordo davanti y = 95.
- Il nucleo dell'intonazione (Q1, Q3, U1, U2, U4, U8, U14) è piazzato a mano. Con l'automatico PITB arrivava a 289 mm, VCAP
  a 98 e RAMP a 96. Ora PITB sta sotto i 25 mm, VCAP a 33, RAMP a 58.
- Incavi nel bordo davanti: ONDA 31 × 30 mm, RIPARTI e INVERTI insieme 48 × 34, TRIGGER 18 × 22.
- Connettori JST XH: J1 12 V (4 vie), J2 TRIGGER (6), J3 uscita (3), J5 ONDA (5), J4 J6 J7 accensione, INVERTI, RIPARTI (2).
  I tre a 2 vie si possono scambiare: vanno a contatti semplici, si inverte la funzione ma non si rompe niente (deduzione).

## Pezzi scelti il 2026-12-24

- **Q1 e Q3: BCM857BS-7-F** (Diodes DS37299), due PNP uguali entro 2 mV. Al posto del THAT 320: 0,34 $ in due contro 9,18 $
  (prezzi letti il 24/12: catalogo JLCPCB e risultato di ricerca su Mouser). I 2 mV spostano la nota dell'8 %, si recuperano
  col trimmer; sull'LFO restano, fino all'8 % di velocità. Un PNP qualunque (BC857BS, non uguale) non va bene.
- **ONDA: Lorlin CK1026**, 3 vie 4 posizioni con fermo, contatti a saldare, albero 6,35 mm come i pot (datasheet Farnell
  4633463). Foro 9,6 mm; corpo 28,2 mm, 21,1 mm fino ai terminali. Si usa una via sola. La spina antirotazione si taglia,
  oppure un foro da 3,2 mm a 9,5 mm dal centro. Prezzo e disponibilità del CK1026 non letti.
- **INVERTI: tipo PBS-11A**, con ritenuta (dec. 210). **RIPARTI: lo stesso tipo a molla.** Foro 12, corpo 18,4 mm, lungo 30 in
  tutto: misure dei venditori, datasheet non letto. Il gemello a molla (PBS-11B) non l'ho trovato in vendita.

## Prima dell'ordine

1. Pulsanti in mano: foro e incavo sono provvisori (`docs/pannelli/molly_fori.py`).
   La levetta è letta dal datasheet Multicomp Pro 1MD, DPDT: corpo 11,43 × 12,7 mm, 12,85 mm dietro. Codice: 1MD5T1B1M1QE, On-Off-(On),
   letto da Farnell il 24/12.
2. Le stesse verifiche della FLETCHER sui pezzi in mano: pot, V3205SD, V3102, linguetta dei pot (`pcb/lickshot/NOTE.md`).
3. Clock dell'eco: V3102D esaurito da op-electronics.com, disponibile da aionfx.com (letto il 24/12). Serve anche alla FLETCHER:
   prenderne insieme per le due macchine.
4. **Telaio: oggi MOLLY non entra** (controllo del 24/12). Slim Line, 415 mm dentro, fianchi da 10: centrato, l'interno va da x 33,8 a 448,8. La
   scheda parte da x 32 e ACCENSIONE sta a x 25, sul fianco. Proposta: comandi e scheda 16 mm a destra, il circuito stampato non cambia.
   Aspetta la scelta di Filippo.
5. File per la fabbrica in `fabbrica/`: versi visti nell'anteprima il 24/12. Da riguardare Q2, passato al 2N3904BU onsemi (C124482).

Verificato in: Python sì / LTspice sì (parte davanti, valori di oggi) / Live no.

## Valori comuni (2026-12-24, dec. 211)

40,2k = 20k + 20k; 12,7k = 10k + 2,7k; 10,7k = 10k + 680; 19,1k / 110k = (15k + 2,4k) / 100k; 750k = 470k + 220k; 3,3 µF = 2,2 + 1;
47 Ω in 0805. VELOCITÀ: 51k + 8,2k. Scheda rigenerata: PASSA. File per la fabbrica: `python3 pcb/tools/fabbrica.py pcb/molly/molly.kicad_pcb`.
