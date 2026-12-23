# GROWL (2026-12-20, todo 641)

100 x 100 mm, 4 strati, una sola. Alternata, pad -6 dB, secondo filtro a 60 kHz, GROWL a bande (dec. 165, 175). PASSA al primo tentativo.
Nasce dalla vecchia COLORE, divisa in GROWL e NASTRO perché in 100 x 100 non ci stava. Nessuna taratura.

- **Pot**: un doppio lineare 10k+10k (J3). Le curve le fanno le resistenze: miscela 30 % a metà corsa.
- **Medi fissi a +3 dB**: scelta di Filippo del 18/12/2026 (GROWL MEDI = FISSI +3). Ponte su J5, R = 7,15k e 14k. La prima versione
  della scheda li aveva a +6 dB per errore: corretta, rifatta, PASSA. Numeri in `../nastro/RISULTATI.md`: uguale al circuito approvato.
- Piste lunghe: GRN 59 mm, DS1N, GDN e GLGN ~47 mm (consigliati 25). Su questa scheda non passa l'orologio a 250 kHz.
- Cavi: J2 dalla CELLA EQ 5, J6 alla NASTRO (livello -6 dB, invertito).

## Correzioni del 2026-12-23, dopo la revisione indipendente

- **10 pF C0G** (sigle da C101) fra ingresso invertente e uscita: DS1N, GRN, GLGN, GMGN, GDN. La capacità d'ingresso dell'op-amp toglieva margine di stabilità.
  Margine di fase, modello `../stabilita.py` (op-amp lineare con 8 pF d'ingresso e 4 pF di pista): GRN da 22 a 76 gradi, GMGN da 9 a 73, GDN da 56 a 91. Al banco: onda quadra e oscilloscopio.
- Serigrafia: nome della scheda e nome di ogni filo accanto ai connettori.
