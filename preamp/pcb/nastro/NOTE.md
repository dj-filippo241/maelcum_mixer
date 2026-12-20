# NASTRO (2026-12-20, todo 641)

100 x 100 mm, 4 strati, una sola. NASTRO a bande B9 (dec. 166, 175), +6 dB, servo della continua. PASSA al primo tentativo.

- **Pot**: un doppio lineare 10k+10k (J4), al posto di due sezioni di valore diverso.
- **Taratura RV1**: livello del ramo NASTRO, perché i JFET J310 sono tutti diversi. In simulazione 12,2k. Procedura da scrivere al banco.
- GROWL + NASTRO a zero: da -0,11 a -0,15 dB fra 20 Hz e 20 kHz, -3,2 dB a 60 kHz, -37 dB a 250 kHz. Le due schede insieme invertono.
- Saturazione contro i circuiti approvati: livello entro 0,3 dB a 0 dBu ed entro 1,2 dB a +10 dBu, tabella in `RISULTATI.md`. Transistor tipico.
- Non fatti: rumore delle due schede, livelli oltre +10 dBu.
- Cavi: J2 dalla GROWL, J6 OUT alla IO e MET alla LED.

Rifare: `simula.py` (Python di KiCad), poi LTspice sui `sim-*` e `rif-*`, poi `tabella.py`.
