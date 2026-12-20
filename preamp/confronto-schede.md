# Confronto con progetti pubblicati (2026-12-20, todo 641)

Chiesto da Filippo prima di ordinare. Guardate TAGLIO, ALIM, IO, e in breve CELLA EQ e KILL. GROWL, NASTRO e LED no.
Confronto, non copia. Niente è provato al banco. **I tre errori qui sotto sono corretti** col sì di Filippo (2026-12-20): ALIM, IO, TAGLIO,
CELLA EQ e KILL rifatte, tutte PASSA. Le colonne «Noi» descrivono le schede di prima. Dei dubbi, il 7 è chiuso coi quattro
diodi (D90-D93); 4, 5, 6 e 8 restano aperti.

**Limite.** Non ho trovato un progetto pubblicato con tagli a resistenze commutate come i nostri, né una PCB aperta di un preamp dub a 5 bande.
La ricerca è stata breve: «non trovato» non vuol dire che non esista. La TAGLIO è quindi confrontata a pezzi (orologio, interruttori, layout).

## Corretti prima dell'ordine

| # | Scheda | Loro | Noi (misurato sui file) | Giudizio |
|---|---|---|---|---|
| 1 | ALIM | ESP P05-Mini: la massa dell'alternata va solo al trasformatore; unita alla massa d'uscita dà ronzio «inaccettabile» [1] | J1 entra nello stesso piano AGND, su 4 strati, che porta la massa alle 7 uscite. Ci passano i picchi dei raddrizzatori (~4 A, simulati) | **Errore probabile**: ronzio. A mano non si corregge bene |
| 2 | TAGLIO, EQ, KILL (10 schede) | LM337L: 1 uF tantalio o 10 uF elettrolitico in uscita, «required for stability» [2] | Sul -4,5 V solo ceramici: C6 da 10 uF X7R e i 100 nF | **Errore probabile**: il regolatore può oscillare. Si corregge a mano |
| 3 | IO | Schermo del cavo legato al telaio dove entra [3]; condensatori anti-radio vicini al connettore, verso il telaio con un percorso a bassa induttanza [4] | CHASSIS è una pista da 0,19-0,25 mm, 77 mm in tutto, e nessun documento dice dove tocca il metallo | **Errore probabile**: ronzio e radio. Si corregge in parte a mano |

Correzioni fatte:
1. ALIM: massa dei picchi separata (J1 e i quattro 3300 uF), unita alla massa pulita in un punto solo, dopo i condensatori.
2. Un elettrolitico da 10-47 uF fra -4V5 e massa vicino a U9, su tre disegni.
   Fatto anche sul +4V5 (C91, secondo sì di Filippo), dove onsemi dice che certi valori di capacità fanno «ringing» [5].
3. IO: un'area larga per CHASSIS fra i due connettori, e un filo corto dal piedino 1 di ogni XLR al metallo del telaio.

## Dubbi da provare al banco

| # | Scheda | Loro | Noi | Cosa guardare |
|---|---|---|---|---|
| 4 | TAGLIO | TI, modulatore a 500 kHz: i fronti veloci possono rientrare nel segnale; piste corte, analogico e impulso separati [6]. OPA1654: piste d'ingresso più corte possibile [7] | GATES 107 mm, SQ 101, TRI 120; nodi d'ingresso M1-M6 da 31 a 67 mm. I 100 nF invece sono a 2,1-2,4 mm: bene | Disturbo a 250 kHz su HP_OUT e SUM_OUT. È il rischio maggiore della scheda |
| 5 | TAGLIO, EQ | Il datasheet del 4053 non dà la carica iniettata [8] | La simulazione usa 5 pC ipotizzati | Colpo girando la manopola in fretta |
| 6 | TAGLIO, EQ, KILL | LM317L: carico minimo 3,5 mA tipici, 10 massimi, dato a 40 V di scarto [5] | Partitore da 5,2 mA, scarto 12,5 V | +4V5 sotto 4,7 V. Il 4053 regge 10,5 V fra i due rami [8] |
| 7 | IO | THAT: diodi dalle uscite alle alimentazioni, se l'uscita finisce in un ingresso microfonico coi 48 V [4] | Nessun diodo | Non collegarla a ingressi coi 48 V accesi. Quattro diodi la proteggono |
| 8 | tutte | - | La massa passa sia dal cavo di alimentazione sia dai cavi audio e del triangolo: più percorsi chiusi (osservazione mia, senza fonte) | Ronzio con le schede collegate |

## Scelte che tornano

- Orologio: la stessa struttura di TI (integratore, comparatore con uscita attiva, condensatore C0G) [6]. Il ritardo consigliato è sotto 1/10
  del periodo, cioè 400 ns: il MCP6562 ne ha al massimo 80 [9].
- ALIM: una semionda per ramo da una sola alternata, come ESP [1]. ESP conta la corrente continua a circa metà di quella del trasformatore:
  da 2 A circa 1 A, a noi ne servono 0,55. Diodi di protezione presenti. La ESP però è pensata per preamp piccoli, circa 0,1 A.
- IO: ferriti e 100 pF verso il telaio come nello schema THAT [4]. Resistenze da 0,1 %, meglio dell'1 % che ESP chiede come minimo [10].
- Piedini di LM337L controllati sul datasheet: giusti [2].
- KILL: guardato solo lo schema, nessun progetto equivalente trovato. Nessun errore nuovo oltre al punto 2.

## Fonti aperte

1. ESP, Project 05-Mini: https://sound-au.com/project05-mini.htm (schema; la PCB si compra, non l'ho vista)
2. TI, LM337L: https://www.ti.com/lit/ds/symlink/lm337l.pdf
3. Rane, Sound System Interconnection: https://www.ranecommercial.com/legacy/pdf/ranenotes/Sound_System_Interconnection.pdf
4. THAT 1606/1646, fig. 8: https://thatcorp.com/datashts/THAT_1606-1646_Datasheet.pdf (schema, non PCB)
5. onsemi, LM317L: https://www.onsemi.com/pdf/datasheet/lm317l-d.pdf
6. TI, Analog Pulse Width Modulation, SLAU508: https://www.ti.com/lit/pdf/slau508 (schema e PCB, §5.1)
7. TI, OPA1654 §10.1: https://www.ti.com/lit/ds/symlink/opa1654.pdf
8. TI, CD74HC4053: https://www.ti.com/lit/ds/symlink/cd74hc4053.pdf
9. Microchip, MCP6562, DS20002139E (ritardo letto a 1,8 V di alimentazione; noi 4,5 V)
10. ESP, Project 87: https://sound-au.com/project87.htm (schema)

Verificato in: lettura delle fonti e misura sui file sì / controlli delle schede rifatte sì / simulazione del difetto no / banco no.
