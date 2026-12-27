#!/usr/bin/env python3
"""Pacchetti di revisione in inglese per ALIM, TAGLIO e FLETCHER: scopo + netlist letta dal .kicad_pcb. Uso: python3 revisione/pacchetti.py
Per un'altra IA, un forum o un tecnico. I dubbi già noti NON ci sono scritti: si confrontano dopo (preamp/confronto-schede.md, NOTE delle schede)."""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(Q, ".."); sys.path.insert(0, os.path.join(R, "pcb", "tools"))
from sexpr import parse
REPO = "https://github.com/dj-filippo241/maelcum_mixer"
def scheda(pcb):
    pezzi, reti = [], {}
    for e in parse(open(os.path.join(R, pcb)).read()):
        if not (isinstance(e, list) and e[0] == "footprint"): continue
        L = [x for x in e if isinstance(x, list)]; pr = {x[1]: x[2] for x in L if x[0] == "property"}
        ref, val, fp = pr["Reference"], pr["Value"], e[1].split(":")[-1]
        if fp.startswith("MountingHole"): continue
        pin = {}
        for p in L:
            if p[0] != "pad" or p[1] == "": continue
            q = {z[0]: z[1:] for z in p if isinstance(z, list)}
            pin[p[1]] = (q.get("net", ["(not connected)"])[-1] or "(not connected)", (q.get("pinfunction") or [""])[0])
        pezzi.append((ref, val, fp, pin))
        for k, (n, _) in pin.items(): reti.setdefault(n, []).append(ref + "." + k)
    ch = lambda r: ("".join(c for c in r if c.isalpha()), int("".join(c for c in r if c.isdigit()) or 0))
    pezzi.sort(key=lambda x: ch(x[0])); n = lambda s: s.replace("+18V", "+17V").replace("-18V", "-17V")
    o = ["COMPONENTS (reference, value, footprint: pin[function]=net)"]
    for ref, val, fp, pin in pezzi:
        o.append("%s %s, %s: %s" % (ref, val, fp, ", ".join("%s%s=%s" % (k, "[%s]" % f if f and f != k else "", n(x)) for k, (x, f) in pin.items())))
    o += ["", "NETS (net: pins)"] + ["%s: %s" % (n(k), " ".join(v)) for k, v in sorted(reti.items()) if k != "(not connected)"]
    return "\n".join(o)
CHIEDI = """
WHAT I NEED
Please review this as an experienced analog audio engineer would before a production order. The design was made with the help of an AI and nothing has been built or measured yet. I am not an engineer.
1. List the errors that would stop it working or damage something. For each: the component references and nets involved, why, how sure you are, and the fix.
2. List the risks that would only show up as noise, hum, oscillation, clicks or heat.
3. Say what you checked and found correct, and what you could not check from this file.
Check pinouts against the manufacturer datasheets, not from memory; if you cannot open the datasheet, say so. Do not invent problems: "I found nothing here" is a useful answer.
"""
LEGENDA = """PIN CONVENTIONS (KiCad): diodes and LEDs pin 1 = cathode, pin 2 = anode. Polarised capacitors pin 1 = positive. SOT-23 MOSFET 1 = gate, 2 = source, 3 = drain.
2-pin resistors and ceramic capacitors have no polarity. Potentiometers pin 1 = counter-clockwise end, 2 = wiper, 3 = clockwise end. IC, transistor and regulator pins are the manufacturer pin numbers.
The V3205D is the only exception, explained above if present."""
T = {
"alim": ("preamp/pcb/alim/alim.kicad_pcb", """POWER SUPPLY BOARD ("ALIM") of a mono 5-band dub preamp for a sound system. 100 x 100 mm, 4 layers.
Input: Yamaha PA-30 external adapter, 35 V AC centre-tapped (17.5-0-17.5 V), 1.4 A, on J1 (AC1, 0, 0, AC2), through a two-pole power switch.
Output: regulated +17 V and -17 V on seven connectors, feeding 14 boards. Load: positive 0.42 A typical / 0.60 A max, negative 0.35 / 0.48 A.
U1 (LM317T) and U2 (LM337T) are bolted with insulating kits to an aluminium bar on the side of a closed 3U rack. J9 (ACS) goes to a mute-on-power-loss detector on another board.
PGND is the charging-current ground; it joins AGND at one point only, through R90 and R91 (0 ohm)."""),
"taglio": ("preamp/pcb/taglio/taglio.kicad_pcb", """CROSSOVER BOARD ("TAGLIO") of the same mono preamp. 100 x 100 mm, 4 layers. Four identical boards in series, only some values change.
Each board splits the signal at a crossover frequency set continuously by one front-panel pot: LR4-type low and high outputs, plus an allpass that realigns the sum of the lower bands (SUM_IN to SUM_OUT).
The integrator resistors are switched at about 250 kHz by CD74HC4053 analog switches at virtual-ground nodes; the duty cycle (pot against a triangle wave, MCP6562 comparator) sets the frequency.
The 4053 runs from local +4.44 V and -4.44 V regulators (LM317L / LM337L); op-amps (OPA1679) run from +17 V and -17 V. KILL_N low mutes this band.
Only the MASTER board makes the triangle and sends it to the others on TRI.
VALUES PER BOARD (board 1 40-120 Hz | board 2 120-500 Hz | board 3 500-2700 Hz | board 4 2.7-10 kHz, MASTER)
C7 C8 C9 C14 C17 C18: 100n | 47n | 10n | 2.7n (C0G)
R12 R13 R14 R16 R32 R33: 12.4k | 6.34k | 5.49k | 5.49k
R41: 1k | 549 | 330 | 604      R42: 5.6k | 3.65k | 2.7k | 4.22k      R43: 3k | 1.74k | 1.5k | 1.78k
Not fitted: board 1 U3 R21 R22 R23 R28 R29 R32 R33 C17 C18 R34 R35; boards 2 and 3 R34 R35. On boards 1, 2 and 3 C21 is a 0 ohm link.
Pot (10k linear) wired to J4. Simulated: low + high flat within 0.12 dB, crossover outputs -6 dB, triangle 251 kHz from 0.2 to 4.3 V."""),
"fletcher": ("pcb/lickshot/lickshot.kicad_pcb", """FLETCHER, a one-voice dub "lickshot" sound generator with a built-in BBD echo, 1U rack. One board, 280 x 95 mm, 4 layers. 12 V DC external supply.
Chain: LFO (CD4069UB Schmitt trigger + integrator, VELOCITA pot) -> depth pot -> VCO (CD4046B, VCO only, ALTEZZA pitch pot, 64-700 Hz) -> high-pass and gain to 0 dBu -> FIRE switch -> VOLUME -> dry.
Dry + feedback -> -14 dB pad -> V3205D BBD (4096 stages, MN3205-compatible, 5 V, one V3102 / MN3102 clock driver, 50 kHz down to 5 kHz, 41-405 ms) -> trimmed make-up gain = POST.
POST -> 150 Hz high-pass -> RIPETIZIONI (feedback, up to 1.1x) -> diode soft clipper -> feedback. Output = dry + LIVELLO ECO x POST, on a mono jack, 0 dBu nominal.
9 V rail (78L09) for CMOS and TLC2272 op-amps, 5 V rail (78L05) for BBD and clock. VMID = buffered 4.5 V. No anti-alias or reconstruction filter, on purpose (character).
The V3205D has a special 8-pin body: its pins 1,2,3,4,5,6,7,8 sit in holes 1,2,6,7,8,9,13,14 of a DIP-14 footprint, so U20 pin numbers below are HOLE numbers.
Pots: ALTEZZA RV5 100k reverse-log, VELOCITA RV6 500k lin, PROFONDITA RV7 10k lin, VOLUME RV8 10k log, TEMPO RV9 250k lin, RIPETIZIONI RV10 10k lin, LIVELLO ECO RV11 10k log. RV1 bias, RV2 clock null, RV3 max time, RV4 loop gain are trimmers."""),
}
for k, (pcb, testo) in T.items():
    s = "%s\n\nKiCad files, schematics and notes (in Italian): %s\n%s\n%s\n" % (testo, REPO, CHIEDI, LEGENDA + "\n\n" + scheda(pcb))
    open(os.path.join(Q, k + ".txt"), "w").write(s); print(k, len(s), "caratteri")
