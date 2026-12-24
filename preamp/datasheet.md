# PREAMP: dati controllati sui datasheet (2026-12-20)

| Pezzo | Dato che decide | Valore nel datasheet | Nel progetto |
|---|---|---|---|
| LM317 (TI) | scarto minimo | 3 V consigliati | ±17 V al posto di ±18 |
| LM337 (TI) | scarto | prove da 2,5-3 V in su | come sopra |
| OPA1679 (TI, SBOS855E; al posto dell'OPA1654 dal 24/12) | alimentazione | ±2,25-±18 V, 36 V in tutto | 34 V |
| OPA1679 | corrente per canale | 2 mA tipici, 2,8 massimi in temperatura | 26 chip: 208-291 mA |
| OPA1679 | rumore, banda, velocità | 4,5 nV/√Hz, 16 MHz, 9 V/µs (OPA1654: 4,5, 18 e 10) | margine peggiore 65 gradi, come prima |
| OPA1612 (TI) | corrente per canale | 3,6 mA tipici, 4,5 massimi | 5 chip: 36-45 mA |
| CD74HC4053 (TI) | VCC - VEE | massimo assoluto 10,5 V | 9 V |
| MCP6562 (Microchip) | alimentazione | 1,8-5,5 V | 4,5 V |
| LM393B, LM339B (TI) | ingresso | fino a VCC - 2 V; basta un ingresso nel campo | rispettato |
| G6K-2F 12 V (Omron) | bobina | 1.315 ohm, 9,1 mA | 11,9 V, 9,05 mA |
| MMBFJ310 (onsemi) | tensioni | 25 V massimi | dipende dalla punta del JFET: da guardare al banco |
| LM3915 | LED, alimentazione | letto il gemello LM3914 (TI): 25 V massimi, LED = 10 x corrente del riferimento | 17 V, ~2 mA per LED |

## Condensatori di precisione

- 100 nF C0G 1206: trovato solo al 5 % (Murata GRM31C5C1E104JA01L). All'1 % non compare in nessun catalogo cercato.
- 47 nF C0G 1206: 1 % esiste sulla carta (KEMET C1206C473F5GAC) ma non si trova a scorta normale. Al 5 % è comune.
- Servono 6 pezzi da 100 nF e 8 da 47 nF, uguali fra loro dentro ogni scheda. Strada: comprarne ~25 per valore al 5 % e fare gruppi col
  capacimetro. Se il gruppo intero è fuori del 5 %, si sposta solo la corsa della manopola; contano le differenze dentro il gruppo.

## Non controllati

TL072H oltre l'alimentazione; caduta vera dell'alimentatore a spina; LED del frontale: nessun modello scelto.

## Frontale

- Pot: famiglia Alpha RV16AF, 16 mm, filetto M7 x 0,75 (disegno Alpha): foro 7,2 mm.
- Levette: C&K 7107, ON-OFF-(ON) di serie, filetto 1/4-40 (da riassunti di ricerca, PDF non aperto): foro 6,5 mm.
- Telaio Slim Line 3U 350: interno 415 x 350 x 120 mm (rivenditore Audiophonics, da riassunto di ricerca): da misurare prima di forare.
