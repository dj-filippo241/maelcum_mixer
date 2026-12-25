# Fori e cavetti del frontale di AEROL (todo 643, 24/12/2026)

La fonte è `../pannello/pannello.svg`, che qui si legge soltanto.

| File | Contenuto |
|---|---|
| `fori.svg` | disegno quotato, visto da davanti |
| `fori.csv` | tabella dei 42 fori e delle 4 asole |
| `fori.dxf` | gli stessi fori in scala 1:1, in mm, per il taglio |
| `cavetti.md`, `cavetti.csv` | piano dei cavetti |

Rifare: `python3 preamp/frontale/fori.py`, poi `<python di KiCad> preamp/frontale/cavetti.py`.

## Misure dai datasheet, aperti il 24/12/2026

| Pezzo | Dato | Fonte |
|---|---|---|
| Pot Alpha RV16AF-10 | filetto M7 x 0,75 lungo 6,5; corpo 17 di diametro, 9,1 dietro; terminali fino a 13,5 dal centro; dente antirotazione 2,8 x 1,2 a 7,8 dal centro | Taiwan Alpha, «16mm Rotary Type, Metal Shaft Series», copia Conrad 2257329, p. 2 |
| Pot doppio RV16A01F-10 | stesso filetto e stesso dente | idem, p. 4 |
| Levetta C&K 7107SYZQE | foro 6,35; corpo 6,86 x 12,70; 8,89 dietro più 3,94 di terminali; ON-OFF-(ON), comune = 2 | C&K «7000 Series», copia pccomponents.com, pp. A-4, A-6, A-9 |
| LED 3 mm, esempio | corpo 3,0 ±0,25, collare 4,0 | Kingbright WP115WEGW, p. 1. Solo per le misure: ha il catodo comune, alla scheda serve l'anodo comune |
| Telaio Slim Line 03/350 3U, frontale 4 mm | interno 120 x 415 x 350, frontale 132 x 483 x 4 | modushop.biz, prodotto 1SL03350N |

## Scelte di Filippo (24/12/2026)

- **LED: fori da 3,1 mm** (dec. 217). Si allargano se il LED scelto non entra.
- **Incavi del dente** (dec. 218): 22 incavi ciechi **dal retro**, 3,2 mm, profondi 2,5, 7,8 mm a sinistra del pot visto da davanti, coi
  terminali in basso. Il dente sporge 2,0 mm (quota sul disegno Alpha, pp. 2 e 4): restano 0,5 mm di gioco in fondo e 1,5 mm di alluminio.
  Nel DXF stanno nel livello `INCAVI_RETRO_PROF_2.5`, viste da davanti: **chi lavora dal retro specchia il disegno**. Non sono fori passanti.
- **FISSO** 1,5 mm più in alto (dec. 219). Dado stimato 8 mm, 9,2 sugli spigoli: restano circa 1,9 mm di luce.

Modello dei pot e della levetta: `../datasheet.md`. Codice esatto e lunghezza dell'albero non sono ancora scelti.
