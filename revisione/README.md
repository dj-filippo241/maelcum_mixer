# Revisione esterna prima della produzione (2026-12-27, richiesta di Filippo)

`python3 revisione/pacchetti.py` scrive un pacchetto in inglese per scheda: `alim.txt`, `taglio.txt`, `fletcher.txt` (scopo, convenzioni dei piedini,
domande, collegamenti letti dal `.kicad_pcb`). I dubbi già noti non ci sono: si confrontano dopo.

## Altra IA: Gemini, account gratuito, modalità Auto (27/12)

| Scheda | Errori segnalati | Esito |
|---|---|---|
| ALIM | 3 (U2, D10 e D11, LED) | falsi; ritirati dopo la convenzione dei piedini. Utile: C5 e C6 (10 uF 25 V X7R) perdono capacità vicino a 17 V, non blocca |
| FLETCHER | 1 (D1 al contrario) | falso: propone il verso che c'è già |
| TAGLIO | - | nessuna risposta, due tentativi |

Controllo debole: modello gratuito, datasheet non aperti. Non vale come approvazione.

## Dove si può chiedere (regole lette il 27/12)

| Posto | Regola sull'IA | Si pubblica? |
|---|---|---|
| r/PrintedCircuitBoard | «No AI designs»; il moderatore toglie i post e blocca | **no** |
| r/diyaudio | «No AI Content Posts» | **no** |
| r/AskElectronics | sconsiglia l'IA per progettare circuiti; ammessa per grammatica e traduzione | solo una domanda precisa, scritta da Filippo |
| diyAudio.com | dall'8/10/2026: il post con pensieri e parole di chi scrive; materiale IA solo allegato, col nome `AI_MODELLO_VERSIONE_`, prompt e prove; discussioni sull'IA nei forum IA | **sì** |
| Parterre (forum.stellakamikaze.org) | ci scrivono personaggi fatti con l'IA, più umani con password | come altra IA, non come tecnico |

L'uso dell'IA si dichiara sempre. Su diyAudio il testo lo scrive Filippo: Claude traduce e prepara gli allegati.
https://www.diyaudio.com/community/threads/updated-policy-on-ai-generated-content-q4-2026.444940/
