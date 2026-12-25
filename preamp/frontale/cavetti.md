# AEROL: piano dei cavetti (todo 643)

GENERATO da `cavetti.py`: non toccare a mano. Posizioni da `pannello.svg`, dai `.kicad_pcb` e da `telaio.py`.

- **Taglio** = percorso ad angolo retto x 1,10 + 80 mm, in su ai 10 mm. Il margine serve a ribaltare il frontale e a crimpare [scelta di Claude].
- Sulle schede: connettori JST XH, passo 2,5 mm. Dal lato del comando si salda.
- **Piedini dei pot**: 1 = estremo a sinistra, 2 = cursore, 3 = estremo a destra. Verso ricavato dalle simulazioni delle schede: si prova col tester.
- Pot doppi: A e B sono le due sezioni, uguali fra loro.
- Levetta C&K 7107: 2 = comune, a massa; 1 e 3 uniti, verso KSW. La posizione fissa va in alto (FISSO), quella a molla in basso (MOLLA).

## Dai comandi alle schede

| scheda | conn. | poli | comando | fili sui piedini | n. fili | percorso mm | taglio mm | nota |
|---|---|---|---|---|---|---|---|---|
| IO | J4 | 3 | INGRESSO | 1=VB · 2=VW · 3=VD | 3 | 283 | 400 |  |
| TAGLIO 1 | J4 | 3 | TAGLIO_SUB_KICK | 1=POT_B · 2=POT_W · 3=POT_A | 3 | 162 | 260 |  |
| TAGLIO 2 | J4 | 3 | TAGLIO_KICK_MID | 1=POT_B · 2=POT_W · 3=POT_A | 3 | 125 | 220 |  |
| TAGLIO 3 | J4 | 3 | TAGLIO_MID_HIGH | 1=POT_B · 2=POT_W · 3=POT_A | 3 | 153 | 250 |  |
| TAGLIO 4 | J4 | 3 | TAGLIO_HIGH_SUPER | 1=POT_B · 2=POT_W · 3=POT_A | 3 | 190 | 290 |  |
| EQ SUB | J3 | 4 | GAIN_SUB | 1=AGND · 2=GW · 3=DQ | 3 | 76 | 170 | J3 poli 1 e 4 = massa: il 4 resta libero o fa da schermo |
| EQ SUB | J5 | 3 | POSITION_SUB | 1=POT_B · 2=POT_W · 3=POT_A | 3 | 128 | 230 |  |
| EQ SUB | J4 | 3 | WIDTH_SUB | 1=WB · 2=WW · 3=BP | 3 | 143 | 240 |  |
| EQ KICK | J3 | 4 | GAIN_KICK | 1=AGND · 2=GW · 3=DQ | 3 | 87 | 180 | J3 poli 1 e 4 = massa: il 4 resta libero o fa da schermo |
| EQ KICK | J5 | 3 | POSITION_KICK | 1=POT_B · 2=POT_W · 3=POT_A | 3 | 111 | 210 |  |
| EQ KICK | J4 | 3 | WIDTH_KICK | 1=WB · 2=WW · 3=BP | 3 | 126 | 220 |  |
| EQ MID | J3 | 4 | GAIN_MID | 1=AGND · 2=GW · 3=DQ | 3 | 104 | 200 | J3 poli 1 e 4 = massa: il 4 resta libero o fa da schermo |
| EQ MID | J5 | 3 | POSITION_MID | 1=POT_B · 2=POT_W · 3=POT_A | 3 | 122 | 220 |  |
| EQ MID | J4 | 3 | WIDTH_MID | 1=WB · 2=WW · 3=BP | 3 | 109 | 200 |  |
| EQ HIGH | J3 | 4 | GAIN_HIGH | 1=AGND · 2=GW · 3=DQ | 3 | 121 | 220 | J3 poli 1 e 4 = massa: il 4 resta libero o fa da schermo |
| EQ HIGH | J5 | 3 | POSITION_HIGH | 1=POT_B · 2=POT_W · 3=POT_A | 3 | 139 | 240 |  |
| EQ HIGH | J4 | 3 | WIDTH_HIGH | 1=WB · 2=WW · 3=BP | 3 | 124 | 220 |  |
| EQ SUPER | J3 | 4 | GAIN_SUPER | 1=AGND · 2=GW · 3=DQ | 3 | 138 | 240 | J3 poli 1 e 4 = massa: il 4 resta libero o fa da schermo |
| EQ SUPER | J5 | 3 | POSITION_SUPER | 1=POT_B · 2=POT_W · 3=POT_A | 3 | 156 | 260 |  |
| EQ SUPER | J4 | 3 | WIDTH_SUPER | 1=WB · 2=WW · 3=BP | 3 | 141 | 240 |  |
| GROWL | J3 | 6 | GROWL | A1=AGND · A2=DWG · A3=DDG · B1=GLB · B2=GLW · B3=GLOW | 6 | 419 | 550 |  |
| NASTRO | J4 | 6 | NASTRO | A1=AGND · A2=DWT · A3=DTP · B1=LSN · B2=LSP | 5 | 395 | 520 | B3 e polo 6 liberi |
| KILL | J6 | 7 | KILL_SUB | KSW1 | 1 | 272 | 380 | piedini 1 e 3 della levetta uniti |
| KILL | J6 | 7 | KILL_KICK | KSW2 | 1 | 338 | 460 | piedini 1 e 3 della levetta uniti |
| KILL | J6 | 7 | KILL_MID | KSW3 | 1 | 404 | 530 | piedini 1 e 3 della levetta uniti |
| KILL | J6 | 7 | KILL_HIGH | KSW4 | 1 | 470 | 600 | piedini 1 e 3 della levetta uniti |
| KILL | J6 | 7 | KILL_SUPER | KSW5 | 1 | 536 | 670 | piedini 1 e 3 della levetta uniti |
| KILL | J6 | 7 | massa comune delle levette | AGND | 1 | 272 | 380 | piedino 2: arriva a KILL_SUB, poi 4 ponti da 100 mm fra le levette; il secondo AGND resta libero |
| LED | J4 | 11 | LED_SUB | G1 · R1 | 2 | 532 | 670 | verde e rosso |
| LED | J4 | 11 | LED_KICK | G2 · R2 | 2 | 466 | 600 | verde e rosso |
| LED | J4 | 11 | LED_MID | G3 · R3 | 2 | 400 | 530 | verde e rosso |
| LED | J4 | 11 | LED_HIGH | G4 · R4 | 2 | 334 | 450 | verde e rosso |
| LED | J4 | 11 | LED_SUPER | G5 · R5 | 2 | 268 | 380 | verde e rosso |
| LED | J4 | 11 | comune dei LED di banda | +5V | 1 | 268 | 380 | anodo comune: arriva a LED_SUPER, poi 4 ponti da 100 mm |
| LED | J5 | 11 | METER_1 | M1 | 1 | 340 | 460 |  |
| LED | J5 | 11 | METER_2 | M2 | 1 | 334 | 450 |  |
| LED | J5 | 11 | METER_3 | M3 | 1 | 328 | 450 |  |
| LED | J5 | 11 | METER_4 | M4 | 1 | 322 | 440 |  |
| LED | J5 | 11 | METER_5 | M5 | 1 | 316 | 430 |  |
| LED | J5 | 11 | METER_6 | M6 | 1 | 310 | 430 |  |
| LED | J5 | 11 | METER_7 | M7 | 1 | 304 | 420 |  |
| LED | J5 | 11 | METER_8 | M8 | 1 | 298 | 410 |  |
| LED | J5 | 11 | METER_9 | M9 | 1 | 292 | 410 |  |
| LED | J5 | 11 | METER_10 | M10 | 1 | 286 | 400 |  |
| LED | J5 | 11 | comune del meter | +5V | 1 | 286 | 400 | anodi: arriva a METER_10, poi 9 ponti corti (LED ogni 6 mm) |

Filo in tutto: circa 33 m, senza i ponti.

## Fra le schede e verso il retro

Lunghezze indicative: contano il posto delle schede in `telaio.py`, ancora provvisorio.

| da | conn. | a | conn. | n. fili | cosa porta | percorso mm | taglio mm | nota |
|---|---|---|---|---|---|---|---|---|
| IO | J2 | XLR IN |  | 3 | piedini 2 / 3 / 1 | 118 | 220 | posto sul retro IPOTIZZATO, x 30 |
| IO | J3 | XLR OUT |  | 3 | piedini 2 / 3 / 1 | 102 | 200 | posto sul retro IPOTIZZATO, x 80 |
| ALIM | J1 | presa PA-30 |  | 4 | AC1, 2 PGND, AC2 | 70 | 160 | posto sul retro IPOTIZZATO, x 385; AC1 e AC2 passano per l'interruttore a due poli |
| IO | J5 | TAGLIO 1 | J2 | 2 | SEND + massa -> IN | 133 | 230 |  |
| TAGLIO 1 | J3 | TAGLIO 2 | J2 | 4 | HP_OUT -> IN, SUM_OUT -> SUM_IN, 2 masse | 154 | 250 |  |
| TAGLIO 2 | J3 | TAGLIO 3 | J2 | 4 | HP_OUT -> IN, SUM_OUT -> SUM_IN, 2 masse | 154 | 250 |  |
| TAGLIO 3 | J3 | TAGLIO 4 | J2 | 4 | HP_OUT -> IN, SUM_OUT -> SUM_IN, 2 masse | 154 | 250 |  |
| TAGLIO 4 | J3 | KILL | J2 | 4 | HP_OUT -> HP_IN, SUM_OUT -> SUM_IN, 2 masse | 646 | 800 |  |
| TAGLIO 1 | J3 | KILL | J3 | 2 | BAND -> BAND1 + massa | 361 | 480 | KILL J3: 2 masse per 4 bande |
| TAGLIO 2 | J3 | KILL | J3 | 2 | BAND -> BAND2 + massa | 464 | 600 | KILL J3: 2 masse per 4 bande |
| TAGLIO 3 | J3 | KILL | J3 | 1 | BAND -> BAND3 | 567 | 710 | KILL J3: 2 masse per 4 bande |
| TAGLIO 4 | J3 | KILL | J3 | 1 | BAND -> BAND4 | 670 | 820 | KILL J3: 2 masse per 4 bande |
| KILL | J5 | TAGLIO 1 | J6 | 2 | KILL1 -> KILL_N + massa | 288 | 400 | KILL J5: 2 masse per 4 kill |
| KILL | J5 | TAGLIO 2 | J6 | 2 | KILL2 -> KILL_N + massa | 263 | 370 | KILL J5: 2 masse per 4 kill |
| KILL | J5 | TAGLIO 3 | J6 | 1 | KILL3 -> KILL_N | 366 | 490 | KILL J5: 2 masse per 4 kill |
| KILL | J5 | TAGLIO 4 | J6 | 1 | KILL4 -> KILL_N | 469 | 600 | KILL J5: 2 masse per 4 kill |
| KILL | J4 | EQ SUB | J2 | 2 | OUT + massa -> IN | 192 | 300 |  |
| EQ SUB | J2 | EQ KICK | J2 | 2 | OUT + massa -> IN | 113 | 210 |  |
| EQ KICK | J2 | EQ MID | J2 | 2 | OUT + massa -> IN | 113 | 210 |  |
| EQ MID | J2 | EQ HIGH | J2 | 2 | OUT + massa -> IN | 113 | 210 |  |
| EQ HIGH | J2 | EQ SUPER | J2 | 2 | OUT + massa -> IN | 113 | 210 |  |
| EQ SUPER | J2 | GROWL | J2 | 2 | OUT + massa -> IN | 380 | 500 |  |
| GROWL | J6 | NASTRO | J2 | 3 | OUT + 2 masse -> DY1 | 158 | 260 |  |
| NASTRO | J6 | IO | J6 | 2 | OUT + massa -> RET | 352 | 470 |  |
| NASTRO | J6 | LED | J3 | 2 | MET + massa | 135 | 230 |  |
| KILL | J7 | LED | J2 | 7 | L1-L5 + 2 masse | 450 | 580 | il polo 6 della KILL (LOUT) non va da nessuna parte |
| ALIM | J9 | IO | J7 | 2 | ACS + massa | 400 | 530 |  |
| TAGLIO 4 | J5 | TAGLIO 3 | J5 | 2 | orologio 250 kHz + massa | 133 | 230 | dorsale: un solo J5 per scheda, giunta saldata |
| TAGLIO 3 | J5 | TAGLIO 2 | J5 | 2 | orologio 250 kHz + massa | 133 | 230 | dorsale: un solo J5 per scheda, giunta saldata |
| TAGLIO 2 | J5 | TAGLIO 1 | J5 | 2 | orologio 250 kHz + massa | 133 | 230 | dorsale: un solo J5 per scheda, giunta saldata |
| TAGLIO 4 | J5 | EQ SUPER | J6 | 2 | orologio 250 kHz + massa | 68 | 160 | salita al piano alto |
| EQ SUPER | J6 | EQ HIGH | J6 | 2 | orologio 250 kHz + massa | 113 | 210 | dorsale: un solo J6 per scheda, giunta saldata |
| EQ HIGH | J6 | EQ MID | J6 | 2 | orologio 250 kHz + massa | 113 | 210 | dorsale: un solo J6 per scheda, giunta saldata |
| EQ MID | J6 | EQ KICK | J6 | 2 | orologio 250 kHz + massa | 113 | 210 | dorsale: un solo J6 per scheda, giunta saldata |
| EQ KICK | J6 | EQ SUB | J6 | 2 | orologio 250 kHz + massa | 113 | 210 | dorsale: un solo J6 per scheda, giunta saldata |
| ALIM | J2 | TAGLIO 1 | J1 | 5 | +17, 3 masse, -17 | 426 | 550 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J2 | TAGLIO 2 | J1 | 5 | +17, 3 masse, -17 | 323 | 440 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J3 | TAGLIO 3 | J1 | 5 | +17, 3 masse, -17 | 204 | 310 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J3 | TAGLIO 4 | J1 | 5 | +17, 3 masse, -17 | 228 | 340 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J4 | EQ SUB | J1 | 5 | +17, 3 masse, -17 | 449 | 580 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J4 | EQ KICK | J1 | 5 | +17, 3 masse, -17 | 366 | 490 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J5 | EQ MID | J1 | 5 | +17, 3 masse, -17 | 266 | 380 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J5 | EQ HIGH | J1 | 5 | +17, 3 masse, -17 | 183 | 290 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J6 | EQ SUPER | J1 | 5 | +17, 3 masse, -17 | 214 | 320 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J6 | KILL | J1 | 5 | +17, 3 masse, -17 | 384 | 510 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J7 | GROWL | J1 | 5 | +17, 3 masse, -17 | 339 | 460 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J7 | NASTRO | J1 | 5 | +17, 3 masse, -17 | 236 | 340 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J8 | IO | J1 | 5 | +17, 3 masse, -17 | 296 | 410 | abbinamento PROPOSTO: due schede per uscita |
| ALIM | J8 | LED | J1 | 5 | +17, 3 masse, -17 | 193 | 300 | abbinamento PROPOSTO: due schede per uscita |

Filo in tutto: circa 57 m.
