# GROWL (2026-12-20, todo 641)

100 x 100 mm, 4 strati, una sola. Alternata, pad -6 dB, secondo filtro a 60 kHz, GROWL a bande (dec. 165, 175). PASSA al primo tentativo.
Nasce dalla vecchia COLORE, divisa in GROWL e NASTRO perché in 100 x 100 non ci stava. Nessuna taratura.

- **Pot**: un doppio lineare 10k+10k (J3). Le curve le fanno le resistenze: miscela 30 % a metà corsa.
- **Spinta dei medi**: il 5-way usa una terza sezione. Qui J5 ponte 1-2 = fissa al massimo. Numeri in `../nastro/RISULTATI.md`:
  a fine corsa è uguale; a metà corsa i medi forti distorcono di più (1 kHz 2,3 contro 1,5 %; 3 kHz 1,4 contro 0,6 %).
  Con un pot a tre sezioni: reostato 5k fra J5-1 e J5-2, orario = 0 ohm.
- Piste lunghe: GRN 59 mm, DS1N, GDN e GLGN ~47 mm (consigliati 25). Su questa scheda non passa l'orologio a 250 kHz.
- Cavi: J2 dalla CELLA EQ 5, J6 alla NASTRO (livello -6 dB, invertito).
