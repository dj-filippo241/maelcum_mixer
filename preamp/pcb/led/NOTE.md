# LED (2026-12-20, todo 641)

100 x 100 mm, 4 strati, una sola. Cinque LED di banda a tre colori e meter da 10 LED. PASSA al primo tentativo.
I LED stanno sul frontale e arrivano coi fili (J4, J5): la posizione la decide Filippo, la scheda non cambia.

- Soglie simulate (banda 1, 1 kHz): verde -18,3, giallo +11,8, rosso +17,7 dBu. La dec. 177 dice -18, +12, +18: resistenze comuni dal 24/12, dec. 211.
- **Differenza dal 5-way**: là i LED leggono dopo EQ e saturazione, con un banco di filtri fissi. Qui i tagli si muovono, quindi leggono le
  bande vere dalla KILL, prima di kill, EQ e saturazione. Una banda spenta col kill continua a mostrare il suo livello. Il livello
  d'uscita lo dice il meter.
- Meter: LM3915, passi da 3 dB da -6 a +21 dBu. Simulato (`sim-meter.cir`): ogni LED entro 0,11 dB. Prima finiva a +24, oltre il taglio
  dell'uscita (+23 dBu coi ±17 V): l'ultimo LED non si sarebbe mai acceso. Ora avvisa 2 dB prima. Il chip LM3915 è preso ideale.
- LED bicolori ad anodo comune. L'alimentazione dei LED è un LM317 in contenitore SMD a 5,1 V.
- Condensatori dei chip a 6-13 mm (consigliati 3): solo luci, accettato.

## 2026-12-23

Serigrafia: nome della scheda e nome di ogni filo, aggiunti con `../solo_scritte.py`. Pezzi e piste non cambiano. DRC rifatto: 0 errori.
