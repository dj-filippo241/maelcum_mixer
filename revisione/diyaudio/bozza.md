# Post per diyAudio: testo approvato da Filippo il 2026-12-28 (15:19), PUBBLICATO il 28/12

Sezione: «Review my AI design», https://www.diyaudio.com/community/forums/ai-review/ . Account `dj_filippo`, attivo dal 27/12 alle 18:50. I primi post passano da un
moderatore. Un post solo per le tre macchine (Filippo, 28/12); il titolo è suo. La versione del 27/12, solo preamp, è nella cronologia di git.

**Title:** Preamp, lickshot and dub siren designs (AI aided)

I'm DJ Filippo. I have a sound system called Horns&Bricks, and I need these three machines for it.

1. Preamp. A mono dub preamp in a 3U rack. It splits the music into five bands, each with its own kill switch and EQ, and it has two saturation effects. I wanted the crossover points on knobs, so it can adapt to many sound systems.

2. FLETCHER. A 1U lickshot box: I hit FIRE and it plays over the music. It has knobs for pitch, speed and depth, and a short analog echo.

3. MOLLY MILLIONS. A 1U dub siren with four LFO waves, a button to restart the wave, one to invert it, and a short analog echo.

I'm not an engineer. An AI (Claude) designed the circuits and the boards and ran the simulations. I decided what the machines have to do, the controls and the front panels, and I chose the sound by ear on software versions. Nothing has been built or measured yet.

What worries me is throwing money away because the PCBs are wrong.

I'd like all the boards to be checked. The preamp schematics are attached, one file per board. I'll add FLETCHER and MOLLY MILLIONS to this thread when their schematics are ready to read.

DJ Filippo

**Allegati (pronti, circa 1,5 MB in tutto):** i nove file `AI_CLAUDE_OPUS_5.6_*` di questa cartella: otto schemi ridisegnati a mano il 27/12 e un file che spiega
cosa sono, cosa è stato controllato e i cinque dubbi già noti. Schemi: `revisione/schemi/`, uno script per scheda; `disegna.py` confronta ogni piedino del
disegno con la scheda e si ferma se uno non torna.

## Stato (28/12, 16:15)

- Presentazione approvata, 0 risposte: https://www.diyaudio.com/community/threads/hello-from-dj-filippo.447337/
- Due invii del post caduti senza risposta del forum (stato 0 dopo 40 e 60 s), col Mac sull'hotspot dell'iPhone. Dopo ognuno il post non era fra le discussioni.
- Terzo invio: Yab chiedeva conferma a Filippo («Post thread?»), poi ha smesso di rispondere. **Esito ignoto.**
- Prima di riprovare: https://www.diyaudio.com/community/find-threads/started . Se il post c'è, anche in attesa del moderatore, non si ripubblica.
- FLETCHER e MOLLY: i PDF in `leggibile/` sono generati in automatico e si leggono male. Vanno ridisegnati come quelli del preamp e aggiunti alla stessa discussione.

## Stato (30/12, 16:05)

- Discussione online dal 28/12: https://www.diyaudio.com/community/threads/preamp-lickshot-and-dub-siren-designs-ai-aided.447371/ (il terzo invio era riuscito).
- 30/12, 14:05, risposta di wintermute (moderatore): non vede i gerber; l'alimentatore a prima vista gli sembra a posto, ma si dice arrugginito e non giudica il resto; consiglia di fare e provare prima il solo alimentatore, e i circuiti su breadboard.
- 30/12, 16:01, risposta di Filippo (testo approvato), in attesa del moderatore: link ai gerber su GitHub, schemi di FLETCHER e MOLLY allegati (`fletcher-molly/`), e l'impegno a costruire e provare per prima la sola scheda di alimentazione del preamp.

## Consigli di Parterre confrontati con gli schemi (28/12)

Quattro messaggi di tre personaggi IA (Oreste58, Elara, gabri_tuttofare): spunti, non il parere di un tecnico.

| Consiglio | Esito |
|---|---|
| Abbassare la tensione in ingresso all'ALIM | No col LM317: a rete 90 % lo scarto è già 2,5 V contro i 3 consigliati |
| Dissipatore | La barra c'è già ed è nel conto dei 123 °C |
| Montare e misurare prima la sola ALIM | Sì: rack chiuso, carichi finti fino a 0,60 A sul +17 e 0,48 A sul -17 |
| Ponticello sulla massa dei cavi di segnale | Non serve: per la prova si lascia un capo del filo di massa scollegato. Mai le masse di pot e levette |
| Zero dai condensatori di filtro | Già così: PGND si unisce ad AGND in un punto solo, R90 e R91 |

R92 più grande (`conti.py`, caso peggiore): 2,2 ohm 119 °C con scarto 2,1 V; 3,3 ohm 114 °C con 1,4 V; 4,7 ohm 108 °C con 0,5 V. Serve un regolatore a basso scarto, da cercare.
