from disegna import Schema
s = Schema("nastro", "preamp/pcb/nastro/nastro.kicad_pcb", "NASTRO board: tape-style saturation")
s.page("1. Pre-emphasis and drive", "Three low-shelf cuts and two high-shelf cuts shape the signal before the JFET stage; the mirror-image network on sheet 3 restores it.\nNASTRO knob, section 2 (10k, J4: LSP and LSN) is in parallel with R12 and sets the drive.")
x = 100; a = "DY1"
for i, (c, r, g, u, e, o) in enumerate((("C3", "R1", "R2", "A", "NE1", "NU1"), ("C4", "R3", "R4", "B", "NE2", "NU2"), ("C5", "R5", "R6", "C", "NE3", "NU3"))):
    s.par(x, x + 80, 250, [r, c]); 
    if a: s.label(a, x, 250)
    s.wire((x + 80, 250), (x + 220, 250)); s.terra(g, x + 130, 250); s.label(e, x + 180, 250, "d"); s.buf(x + 250, 240, "U4", u); s.wire((x + 295, 240), (x + 360, 240), (x + 360, 250), (x + 400, 250)); s.label(o, x + 325, 240, "u"); x += 400; a = None
s.wire((1300, 250), (1300, 430), (60, 430), (60, 560), (100, 560))
s.two("R7", 100, 560, 170, 560); s.wire((170, 560), (290, 560)); s.two("R8", 210, 560, 210, 630); s.label("NE4C", 210, 630, "r"); s.terra("C6", 210, 630); s.label("NE4", 250, 560, "u"); s.buf(320, 550, "U4", "D"); s.wire((365, 550), (430, 550)); s.label("NU4", 395, 550, "d"); s.two("R9", 430, 550, 500, 550); s.wire((500, 550), (560, 550)); s.two("R10", 530, 550, 530, 620); s.label("NE5C", 530, 620, "r"); s.terra("C9", 530, 620); s.label("NUS", 530, 550, "u")
s.wire((560, 550), (610, 550)); s.ni(740, 500, "U5", "A", "R11", ["R12"], None, "LSP"); s.label("LSN", 690, 465, "l")
s.tx(700, 740, "Drive stage", c="S")
s.page("2. JFET stage", "Q1 works as a common-source stage: its curvature gives the even harmonics. D101/D102 limit the gate. Shunts PT1 and PT2 are both closed (the approved sound).\nU5B is the gain stage that brings the level back up after the JFET (RV1 trims it).")
s.two("R13", 120, 420, 190, 420); s.label("LSP", 120, 420); s.wire((190, 420), (320, 420)); s.label("LGATE", 220, 420, "u"); s.two("D101", 260, 420, 260, 490); s.label("LGZ", 260, 490, "r"); s.two("D102", 260, 560, 260, 490); s.gnd(260, 560)
s.fet("Q1", 350, 420, ("3", "1", "2"), True); s.wire((360, 390), (360, 320)); s.two("R14", 360, 250, 360, 320); s.pw("+17V", 360, 250); s.two("R15", 360, 450, 360, 520); s.wire((360, 520), (450, 520)); s.terra("R16", 360, 520); s.terra("C10", 450, 520); s.label("LJS1", 360, 450, "l"); s.label("LJS2", 450, 520, "r"); s.wire((360, 320), (520, 320)); s.label("LDRAIN", 420, 320, "u")
s.wire((520, 320), (520, 380)); s.two("C24", 520, 320, 620, 320); s.two("C11", 520, 380, 590, 380); s.box("PT1", 700, 380, [(1, "")], [(2, "")], w=30, nome="closed"); s.wire((590, 380), (670, 380)); s.label("LTAP", 630, 380, "d"); s.wire((730, 380), (760, 380), (760, 320)); s.wire((620, 320), (800, 320)); s.label("LTAC", 690, 320, "u")
s.pot("RV1", 800, 355, 1, 3); s.wire((840, 355), (840, 390), (800, 390)); s.wire((840, 390), (880, 390)); s.label("LTR", 840, 390, "d"); s.inv(1010, 400, "U5", "B", [("R17", None)], ["R18", "C101"], "NWN", plus=None)
s.wire((980, 410), (970, 410), (970, 520)); s.two("R46", 830, 520, 900, 520); s.label("LSP", 830, 520); s.wire((900, 520), (1080, 520)); s.terra("C25", 930, 520); s.label("LTP", 1020, 520, "u"); s.box("PT2", 1125, 520, [(1, "")], [(2, "")], w=30, nome="closed"); s.wire((1080, 520), (1095, 520)); s.gnd(1155, 520)
s.page("3. De-emphasis", "Mirror image of sheet 1.")
s.two("R19", 100, 280, 170, 280); s.label("NWN", 100, 280); s.wire((170, 280), (290, 280)); s.two("R20", 210, 280, 210, 350); s.label("ND1C", 210, 350, "r"); s.terra("C12", 210, 350); s.label("ND1", 210, 280, "u")
s.op("U5", "C", 440, 270); s.wire((410, 280), (290, 280)); s.wire((410, 260), (380, 260)); s.two("R22", 350, 380, 350, 450) if 0 else None
s.wire((380, 260), (380, 160)); s.two("R21", 380, 212, 485, 212); s.two("C102", 380, 160, 485, 160); s.wire((485, 160), (485, 270), (470, 270)); s.wire((380, 260), (330, 260), (330, 390)); s.two("R22", 330, 390, 330, 460); s.label("ND2N", 330, 350, "r"); s.label("ND2C", 330, 460, "r"); s.terra("C13", 330, 460); s.wire((485, 270), (560, 270)); s.label("NW2", 530, 270, "u")
x = 560; y = 270
for r, c, g, u, n, o in (("R28", "C16", "R27", "A", "ND3N", "NW3"), ("R30", "C17", "R29", "B", "ND4N", "NW4"), ("R32", "C18", "R31", "C", "ND5N", "NW")):
    X = x + 190; s.ni(X, y, "U6", u, g, [r, c]); s.wire((x, y), (x, y + 50), (x + 60, y + 50)); s.label(n, X - 50, y - 84, "l"); s.wire((X + 45, y), (X + 90, y)); s.label(o, X + 70, y, "u" if o != "NW" else "u"); x = X + 90
s.page("4. Blend, output amplifier and DC servo", "DSEL is the added part only (saturated minus clean). The NASTRO knob sets how much of it returns. The servo keeps DC out of the output.")
s.inv(260, 270, "U5", "D", [("R25", "DY1")], ["R26", "C103"], plus=None); s.wire((230, 280), (215, 280), (215, 370)); s.two("R23", 130, 370, 200, 370); s.label("NW", 130, 370); s.wire((200, 370), (215, 370)); s.terra("R24", 215, 370); s.label("NXP", 215, 330, "r")
s.wire((305, 270), (370, 270)); s.label("DSEL", 340, 270, "d"); s.two("R33", 370, 270, 440, 270); s.label("DTP", 440, 270, "r"); s.manopola(620, 300, "DTP", "DWT", "AGND", "NASTRO\nsection 1"); s.two("R34", 740, 380, 810, 380); s.label("DTP", 740, 380); s.label("DWT", 810, 380, "r"); s.terra("R35", 700, 460, "DWT"); s.buf(900, 290, "U6", "D", "DWT", "DBT")
s.inv(1180, 280, "U7", "A", [("R36", "DY1"), ("R37", "DBT")], ["R38", "C104"], "DY2"); s.two("R41", 1310, 420, 1380, 420); s.label("DY2", 1310, 420); s.label("MET", 1380, 420, "r")
s.inv(400, 740, "U7", "B", [("R39", "DY2")], ["R40", "C105"], plus=None); s.wire((370, 750), (355, 750), (355, 860)); s.wire((445, 740), (660, 740)); s.label("VOUT", 500, 740, "u"); s.two("R45", 660, 740, 730, 740); s.label("OUT", 730, 740, "r")
s.terra("R44", 355, 860); s.two("R43", 260, 860, 330, 860); s.wire((330, 860), (355, 860)); s.label("SVO", 260, 860); s.label("MUP", 355, 800, "r")
s.inv(1010, 750, "U7", "C", [("R42", "VOUT")], ["C21"], "SVO"); s.label("SVI", 965, 740, "d"); s.tx(1010, 850, "DC servo", c="S"); s.tx(400, 960, "Output amplifier, +6 dB", c="S")
s.page("5. Connectors and decoupling")
for i, (c, n) in enumerate((("J1", "supply ±17 V"), ("J2", "from GROWL"), ("J4", "NASTRO, 10k + 10k lin"), ("J6", "output and meter"))): s.conn(c, 120 + 210 * i, 180, n)
for i in range(5): s.tp("TP%d" % (i + 1), 120 + 200 * i, 360)
x = 120
for r in ("U4", "U5", "U6", "U7"): x = s.alim(r, x, 480, (4, 11)) + 50
s.tx(800, 440, "Unused op-amp, tied off", c="S"); s.buf(800, 520, "U7", "D"); s.wire((770, 530), (760, 530), (760, 545)); s.gnd(760, 545)
s.resto(120, 700)
import sys; sys.exit(0 if s.scrivi() else 1)
