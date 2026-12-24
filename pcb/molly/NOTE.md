# MOLLY MILLIONS, scheda unica v0.1 (2026-12-24)

Fonte unica: `molly.py`. Rigenerare (~2 minuti): Python di KiCad, `pcb/molly/molly.py`; con `--solo-schema` pochi secondi.

**PASSA**: Freerouting chiuso al 1o tentativo su 6, DRC senza errori né aperti, ERC 0. Controllo audio: A1 8, A2 5, A4 0, A5 0.
Restano avvisi di serigrafia (scritte sovrapposte). **Non da ordinare**: vedi sotto.

- 360 × 95 mm, 4 strati, componenti sopra. Copre le x da 32 a 392 mm del pannello. Bordo davanti y = 95.
- Il nucleo dell'intonazione (THAT 320, U1, U2, U4, U8, U14) è piazzato a mano. Con l'automatico PITB arrivava a 289 mm, VCAP
  a 98 e RAMP a 96. Ora PITB sta sotto i 25 mm, VCAP a 32, RAMP a 54.
- Incavi nel bordo davanti: ONDA 30 × 38 mm, RIPARTI e INVERTI insieme 42 × 32, TRIGGER 18 × 22.
- Connettori JST XH: J1 12 V (4 vie), J2 TRIGGER (6), J3 uscita (3), J5 ONDA (5), J4 J6 J7 accensione, INVERTI, RIPARTI (2).
  I tre a 2 vie si possono scambiare: vanno a contatti semplici, si inverte la funzione ma non si rompe niente (deduzione).

## Prima dell'ordine

1. Scegliere commutatore e pulsanti: i loro incavi e fori sono provvisori (`docs/pannelli/molly_fori.py`).
   La levetta è letta dal datasheet Multicomp Pro 1MD, DPDT: corpo 11,43 × 12,7 mm, 12,85 mm dietro. Il codice ON-OFF-(ON) è
   da confermare.
2. Le stesse verifiche della FLETCHER sui pezzi in mano: pot, V3205SD, V3102, linguetta dei pot (`pcb/lickshot/NOTE.md`).
3. Trovare THAT 320, V3205SD e V3102: disponibilità non controllata.
4. Provare la scheda nel telaio 1U della FLETCHER: dentro ci sono 415 mm, la scheda è 360 (misura da `pcb/lickshot/PREVENTIVI.md`).
5. File per la fabbrica non generati.

Verificato in: Python sì / LTspice sì (parte davanti, valori di oggi) / Live no.
