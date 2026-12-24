# MOLLY MILLIONS, sirena dub in rack: circuito v0.1 (2026-12-24)

> Stato: schema, scheda e fori del pannello; parte davanti simulata, niente al banco. Valori [PROVVISORIO]. La grafica del pannello è di
> Filippo. Comandi: dec. 202, 205 e 212. Nome: dec. 204. Riferimento sonoro: `web/sirena/`.

## 1. Catena

```
VELOCITÀ ─► rampa ─► triangolo, sega, quadra, seno ─► ONDA ─► INVERTI ─► PROFONDITÀ ─┐
              ▲                                                                      ├─► somma ─► voce ─► TRIGGER ─► VOLUME ─► eco ─► uscita
           RIPARTI                                                          PITCH ───┘                                          (FLETCHER)
```

Schema: `pcb/molly/molly.py`; da leggere: `pcb/molly/leggibile/molly.pdf`. Prove: `sim/molly/RISULTATI-molly.md`.

## 2. Perché così

- **Un nucleo solo per le quattro onde.** Un condensatore sale e un TLC555 lo scarica: è il dente di sega. Le altre tre onde
  si ricavano da lì. Così RIPARTI, che scarica il condensatore, le riporta tutte al punto più basso.
- **RIPARTI agisce quando premi**, con un impulso di 0,1 ms. Tenerlo premuto non blocca l'onda.
- **INVERTI** è un op-amp che vale +1 o −1. Il pulsante ha la ritenuta: resta premuto finché non lo premi ancora (dec. 210).
- **Manopole lineari per PITCH e VELOCITÀ.** La curva musicale la fanno due coppie di transistor uguali (BCM857BS):
  a ogni tratto di corsa corrispondono le stesse ottave, su tutta la gamma.
- **La voce gira al doppio e si divide per due** (CD4013): la quadra è esatta al 50 %.
- **LED dell'LFO** (dec. 207 e 208): segue l'onda, solo a trigger acceso. La levetta del trigger è a due vie, ON-OFF-(ON):
  una via porta il suono, l'altra chiude il LED verso massa. Serve quindi un pezzo a sei contatti.
- **Dal trigger in poi è la FLETCHER**: eco corta con un V3205D (fino a 0,41 s, dec. 206), saturazione nel giro, uscita 0 dBu, 12 V da alimentatore a spina.
  Cambia il passa-alto: 32 Hz (30 nella pagina).

## 3. Scelte aperte (di Filippo)

1. Forme d'onda e gamme: confermate da Filippo (dec. 212).
2. Pannello: disposizione approvata (dec. 209 e 213), colori e grafica di Filippo.

## 4. Limiti noti

- **Temperatura.** Fra 10 e 40 °C la nota agli estremi del PITCH si sposta di 3-5 semitoni; a metà corsa resta ferma. Per una
  sirena la compensazione non serve (giudizio di Claude). Se dà fastidio: un resistore PTC al posto dell'1k su PITB.
- **Accensione.** Il primo giro dell'LFO parte più in basso del normale; alla velocità minima dura fino a 20 s.
- **Reperibilità** (2026-12-24): BCM857BS 0,17 $ e oltre 43.000 a magazzino (catalogo JLCPCB). V3102D esaurito da
  op-electronics.com; V3205SD e V3102D disponibili da aionfx.com (USA). Niente ordini.
