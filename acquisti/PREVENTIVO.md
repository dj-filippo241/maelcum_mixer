# Preventivo: 1 FLETCHER + 1 MOLLY MILLIONS + 1 AEROL (2026-12-24, richiesta di Filippo)

Saldato in fabbrica (JLCPCB). **Telai e frontali li fa Filippo: qui non ci sono** (sue parole: «vorrei che mi saldassero le parti in
fabbrica, frontali e telai li faccio io»). Euro, IVA compresa. Calcolo: `python3 acquisti/preventivo.py`. Cambio BCE del 23/12:
1 € = 1,0678 $. Margine (stima): ±15 % le prime due, ±25 % l'AEROL. V = letto oggi, P = dal 18/12, S = stima. Niente è ordinato.

| Voce | FLETCHER da sola | MOLLY da sola | AEROL da solo | Insieme | Fonte |
|---|---|---|---|---|---|
| Circuiti stampati JLCPCB, 5 per tipo (il minimo) | 47 | 53 | 227 | 327 | V, IVA S |
| Montaggio dei pezzi piccoli, 2 copie (il minimo) | 62 | 78 | 1061 | 1202 | listino V, tipi rari contati |
| Montaggio dei pezzi coi piedini, 2 copie | 21 | 21 | 88 | 130 | listino V, pezzi S |
| Spedizione JLCPCB | 35 | 35 | 46 | 69 | V le prime due, resto S |
| Chip dell'eco e il suo clock, da infilare | 17 | 17 | 0 | 34 | V, clock esaurito |
| Pot | 23 | 24 | 70 | 117 | V; AEROL S (22, anche doppi e a scatto) |
| Manopole, levette, jack, prese, alimentatore, LED, fili | 30 | 43 | 135 | 207 | levette V, resto P / S |
| Spedizioni dei negozi | 35 | 35 | 45 | 50 | S |
| **Totale** | **271** | **306** | **1672** | **2136** | |

- Separate 2248, insieme 2136: 112 in meno, tutti di spedizioni.
- **La fabbrica monta minimo 2 copie**: i pezzi montati sono pagati doppi e resta una seconda serie di schede montate per ogni macchina.
- **AEROL in 4 pannelli da 200 × 200 mm** (4 TAGLIO; 4 EQ; EQ SUPER + KILL + GROWL + NASTRO; IO + LED + ALIM): 879 $ di montaggio
  contro 1.282 una scheda alla volta (`python3 acquisti/montaggio_aerol.py`). Pannelli da disegnare; se la fabbrica chiede un
  sovrapprezzo sul circuito stampato per più disegni insieme, qui manca.
- Non so se i pezzi coi piedini pagano anche il sovrapprezzo per tipo: se sì, fino a ~280 in più.
- L'AEROL a mano costava ~683 senza telaio: la saldatura in fabbrica vale circa 1.000.

**Resta da fare a mano:** i 14 pot di FLETCHER e MOLLY (gli Alpha non sono in catalogo; si possono spedire alla fabbrica), i chip dell'eco e
l'LM3915 negli zoccoli, i fili di levette, jack, prese e pot dell'AEROL. LM337LM da far cercare alla fabbrica.

## Pezzi più comuni: cosa cambia (proposta, schede non toccate)

FLETCHER e MOLLY, valori rari che pagano 3,07 $ a tipo. Quasi tutti si rifanno con due valori comuni in fila.

| Oggi | Diventa | Differenza | A cosa serve |
|---|---|---|---|
| 110k | 100k + 10k | 0 | livello del suono, triangolo |
| 12,7k | 10k + 2,7k | 0 | saturazione dell'eco, seno, VELOCITÀ |
| 47 Ω grande (1206) | 47 Ω piccola (0805) | 0 (scalda ~0,03 W su 0,125) | alimentazione dell'eco |
| 10,7k | 10k + 680 | -0,2 % | taglio dei bassi nell'eco |
| 40,2k | 20k + 20k | -0,5 % | livello verso l'eco, triangolo, PITCH |
| 19,1k con 110k | 17,4k (15k + 2,4k) con 100k | +0,2 % di livello | volume del colpo |
| 3,3 µF | 2,2 µF + 1 µF in parallelo | -3 % | filtro di un piedino del chip dell'eco |
| 750k (solo MOLLY) | 470k + 220k | 0 dopo la taratura (trimmer a ~330k) | intonazione |

Se si usa la coppia 17,4k / 100k, il 110k resta solo nel triangolo di MOLLY. Risparmio: circa 53. Servono 5-10 resistenze in più per
scheda e le due schede vanno ridisegnate.

| Chip | Cambio | Risparmio | Giudizio |
|---|---|---|---|
| AEROL: 26 OPA1654 (2,64 $) | OPA1679 (0,77 $), stessi piedini | ~111 (2 copie) | **sì**: rumore uguale (4,5 nV/√Hz), banda 16 invece di 18 MHz, 9 invece di 10 V/µs |
| FLETCHER e MOLLY: 14 TLC2272 per coppia di macchine | TL072 | ~14 (28 pezzi: 2 schede per tipo) | no: a 9 V il TL072 non arriva vicino all'alimentazione (deduzione, non simulato) |
| TLC555, CD4013, CD4046, CD4069, BCM857BS | nessuno | - | costano già 0,17-0,69 $ |

Nell'AEROL, col montaggio in fabbrica, 47 sovrapprezzi sono di resistenze all'1 % rare: rifatte con valori comuni, fino a ~165 in meno.
Da scegliere una per una. Quelle allo 0,1 % (57 sovrapprezzi) restano: tengono precisi i filtri.

## Prima di pagare

1. Clock dell'eco (MN3102 / V3102D): esaurito da Musikding e da op-electronics.com. Aion FX (USA) lo dà disponibile, 4,50 $;
   spedizione e dogana non lette. V3205SD disponibile da Musikding, 12,50 €.
2. Lorlin CK1026: TME ne ha 0, minimo 50 pezzi; RS lo dà a 3,02 £ più IVA (risultato di ricerca, pagina non letta).
3. Retroamplis è chiuso dal 25/12 al 3/1.
4. Farnell scrive della partita IVA per gli ordini: controllare se vende a un privato.
5. Le prove al banco e le verifiche nelle NOTE delle schede. AEROL: prima una scheda TAGLIO sola (`preamp/01-progetto.md`).

## Fonti lette oggi

- Schede e spedizione: https://cart.jlcpcb.com/quote (4 strati, 5 pezzi: 280 × 95 41,50 $, 360 × 95 46,10 $, 100 × 100 8 $; UPS da 25,68 $).
- Montaggio: https://jlcpcb.com/help/article/pcb-assembly-price. Pezzi e tipi «Basic»: catalogo JLCPCB via jlcsearch.tscircuit.com.
- OPA1679: https://www.ti.com/lit/ds/symlink/opa1679.pdf (SBOS855E); OPA1654: https://www.ti.com/lit/ds/symlink/opa1654.pdf (SBOS477B).
- Levette: https://it.farnell.com/multicomp-pro/1md5t1b1m1qe/interruttore-dpdt/dp/9473572 (2,79 € + IVA) e
  https://it.farnell.com/multicomp-pro/1ms5t1b1m1qe/interruttore-spdt/dp/9473475 (2,35 € + IVA). Tutte e due ON-OFF-(ON).
- Pot: retroamplis.com, articolo POT-A9F15P. Eco: https://www.musikding.de/V3205SD e https://www.musikding.de/MN3102-V3102D.
- Frontali: modushop.biz, foratura (product_id 490) e stampa. Telaio 3U: 100,04 €. Telaio 1U: 18/12, non riletto.
