# NASTRO (2026-12-20, todo 641)

100 x 100 mm, 4 strati, una sola. NASTRO a bande B9 (dec. 166, 175), +6 dB, servo della continua. PASSA al primo tentativo.

- **Pot**: un doppio lineare 10k+10k (J4), al posto di due sezioni di valore diverso.
- **Taratura RV1**: livello del ramo NASTRO, perché i JFET J310 sono tutti diversi. In simulazione 12,2k. Procedura da scrivere al banco.
- GROWL + NASTRO a zero: da -0,11 a -0,15 dB fra 20 Hz e 20 kHz, -3,2 dB a 60 kHz, -37 dB a 250 kHz. Le due schede insieme invertono.
- Saturazione contro i circuiti approvati: livello entro 0,3 dB a 0 dBu ed entro 1,2 dB a +10 dBu, tabella in `RISULTATI.md`. Transistor tipico.
- Non fatti: rumore delle due schede, livelli oltre +10 dBu.
- Cavi: J2 dalla GROWL, J6 OUT alla IO e MET alla LED.

Rifare: `simula.py` (Python di KiCad), poi LTspice sui `sim-*` e `rif-*`, poi `tabella.py`.

## Correzioni del 2026-12-23, dopo la revisione indipendente

- **10 pF C0G** (sigle da C101) fra ingresso invertente e uscita: DS2N, LTN, ND2N, NXN, NMU. La capacità d'ingresso dell'op-amp toglieva margine di stabilità.
  Margine di fase, modello `../stabilita.py` (op-amp lineare con 8 pF d'ingresso e 4 pF di pista): LTN da 12 a 73 gradi, NXN da 15 a 74, ND2N da 24 a 78, NMU da 26 a 77. Al banco: onda quadra e oscilloscopio.
- **J4 (manopola) a 6 poli**, il sesto vuoto. Prima era uguale a J1: la spina dei ±17 V ci entrava e portava -17 V su U5.
- **C11 da 10 a 1 uF** (taglio a 3,3 Hz). Il circuito approvato ha 10 uF: lo stesso difetto c'è anche lì, da riguardare alla ripresa del mixer.
- **Q1 protetto**: D101 (BZT52C5V1) e D102 (1N4148W) da LGATE a massa tengono il gate sopra circa -5,7 V. La revisione proponeva 7,5 V:
  col drain a +17 V lasciava 25 V, cioè il limite. A -5,7 V il transistor è spento anche all'estremo del datasheet.
- Q1 si ordina come MMBFJ310LT1G.
- Serigrafia: nome della scheda e nome di ogni filo accanto ai connettori.

Prove LTspice, `scoppio.py`, NASTRO al massimo (uscita OUT, in volt; «prima» = C11 da 10 uF, senza diodi):

| Prova | Prima | Ora |
|---|---|---|
| Accensione, a 1,55 s, JFET tipico (ora resta 0,3 V fino a 3 s) | -8,8 | +0,2 |
| idem, JFET ai due estremi | -7,1 / -11,8 | +0,3 / -0,6 |
| Nota di 200 Hz a 0 dBu, media dei primi 0,1 s | 4,2 | 2,1 |
| idem, media dei 0,1 s dopo | 3,2 | 0,1 |
| Tensione gate-drain di Q1, 8 V di picco in ingresso (limite 25) | 32,6 | 22,4 |

**Resta aperto**: lo spostamento sul colpo si dimezza e si spegne in 0,1 s, ma non sparisce. Con 0,22 uF scende ancora e il taglio sale a
15 Hz [revisione]. Il valore di C11 si sceglie al banco e a orecchio. C11 è forato: si cambia col saldatore.
