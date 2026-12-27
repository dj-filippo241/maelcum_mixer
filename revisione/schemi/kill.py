from disegna import Schema
s = Schema("kill", "preamp/pcb/kill/kill.kicad_pcb", "KILL board: click-free kill logic, final sum")
s.page("1. Zero-crossing kill logic, five identical channels", "Each kill lever is latched only when that band crosses zero: comparator, edge detector (Schmitt inverter + XOR), D flip-flop. DITH keeps the comparators toggling when there is no music.")
BB = [("BAND1", "R12", "R13", "R14", "R34", "C18", "D1", "U3", (2, 4, 5), 1, 2, "U6", (1, 2, 3), "U10", (2, 3, 5, 1, 4), "R39", "R40", "C26"), ("BAND2", "R15", "R16", "R17", "R35", "C19", "D2", "U3", (1, 6, 7), 3, 4, "U6", (4, 5, 6), "U10", (12, 11, 9, 13, 10), "R41", "R42", "C27"),
      ("BAND3", "R18", "R19", "R20", "R36", "C20", "D3", "U3", (14, 8, 9), 5, 6, "U6", (9, 10, 8), "U11", (2, 3, 5, 1, 4), "R43", "R44", "C29"), ("BAND4", "R21", "R22", "R23", "R37", "C21", "D4", "U3", (13, 10, 11), 9, 8, "U6", (12, 13, 11), "U11", (12, 11, 9, 13, 10), "R45", "R46", "C30"),
      ("HP_IN", "R24", "R25", "R26", "R38", "C22", "D5", "U4", (2, 4, 5), 11, 10, "U7", (1, 2, 3), "U12", (2, 3, 5, 1, 4), "R47", "R48", "C32")]
for i, (b, ri, rh, rp, rd, cd, d, cu, cp, ia, iu, xu, xp, fu, fp, rs, rk, ck) in enumerate(BB, 1):
    y = 190 + 178 * (i - 1); s.two(ri, 100, y, 170, y); s.label(b, 100, y); s.wire((170, y), (300, y)); s.two(d, 190, y + 60, 190, y); s.gnd(190, y + 60); s.op(cu, "", 330, y - 10, pin=cp); s.wire((290, y - 20), (300, y - 20)); s.label("DITH", 290, y - 20); s.label("CI%d" % i, 225, y, "u")
    s.wire((260, y), (260, y + 68), (300, y + 68)); s.two(rh, 300, y + 68, 370, y + 68); s.wire((370, y + 68), (420, y + 68), (420, y - 10)); s.wire((360, y - 10), (790, y - 10)); s.two(rp, 450, y - 75, 450, y - 10); s.pw("+4V5", 450, y - 75); s.label("ZC%d" % i, 560, y - 10, "u")
    s.wire((500, y - 10), (500, y + 30)); s.two(rd, 500, y + 30, 570, y + 30); s.wire((570, y + 30), (655, y + 30)); s.two(cd, 600, y + 30, 600, y + 80); s.gnd(600, y + 80); s.label("ZR%d" % i, 635, y + 30, "u")
    s.ln((655, y + 30), (665, y + 30)); s.ln((665, y + 16), (690, y + 30), (665, y + 44), (665, y + 16)); s.p.g.append('<circle class="o" cx="694" cy="%d" r="4"/>' % (y + 30)); s.ln((698, y + 30), (710, y + 30)); s.term(655, y + 30, "U5", str(ia)); s.term(710, y + 30, "U5", str(iu)); s.tx(659, y + 26, str(ia), c="p"); s.tx(706, y + 26, str(iu), c="p"); s.tx(682, y + 60, "U5", c="r")
    s.wire((710, y + 30), (790, y + 30)); s.label("ZN%d" % i, 750, y + 30, "u"); q = s.box(xu, 835, y - 10, [(xp[0], ""), (xp[1], "")], [(xp[2], "")], w=60, passo=40, nome="XOR"); s.tx(835, y + 14, "=1", c="r"); s.wire(q[str(xp[2])], (1120, y - 10)); s.label("CK%d" % i, 960, y - 10, "u")
    if i == 1: s.tp("TP4", 1040, y - 10, "d")
    q = s.box(fu, 1180, y - 30, [(fp[0], "D"), (fp[1], "CK"), (fp[3], "CLR"), (fp[4], "PRE")], [(fp[2], "Q")], nome="74HC74D"); s.label("KD%d" % i, *q[str(fp[0])]); s.wire(q[str(fp[3])], q[str(fp[4])]); s.label("+4V5", *q[str(fp[4])]); s.label("KILL%d" % i, *q[str(fp[2])], "r")
    s.two(rs, 1420, y - 85, 1420, y - 25, "l"); s.pw("+4V5", 1420, y - 85); s.label("KSW%d" % i, 1420, y - 25, "l"); s.two(rk, 1420, y - 25, 1490, y - 25); s.wire((1490, y - 25), (1510, y - 25)); s.terra(ck, 1510, y - 25); s.label("KD%d" % i, 1510, y - 25, "r")
s.page("2. Final sum, SUPER kill, 60 kHz filter, dither oscillator", "SUM_IN is the sum of the four lower bands, HP_IN the SUPER band. The Sallen-Key low-pass removes the residue of the 250 kHz switching.")
s.inv(480, 260, "U1", "A", [("R5", "SUM_IN")], ["R7", "C101"]); s.two("R6", 180, 420, 250, 420); s.label("HP_IN", 180, 420); s.sw("U2", "A", 285, 420, "KILL5"); s.wire((250, 420), (260, 420)); s.wire((310, 438), (322, 438), (322, 452)); s.gnd(322, 452); s.wire((310, 420), (420, 420), (420, 250)); s.label("NS", 420, 360, "r")
s.wire((525, 260), (600, 260)); s.label("SO", 560, 260, "u"); s.two("R8", 600, 260, 670, 260); s.wire((670, 260), (760, 260)); s.terra("C7", 710, 260); s.label("F1", 690, 260, "u"); s.buf(790, 250, "U1", "B"); s.wire((835, 250), (880, 250)); s.label("F2", 860, 250, "d"); s.two("R9", 880, 250, 950, 250); s.wire((950, 250), (990, 250)); s.two("R10", 990, 250, 1060, 250); s.label("F3", 970, 250, "d"); s.wire((1060, 250), (1150, 250)); s.terra("C9", 1100, 250); s.label("F4", 1080, 250, "u"); s.buf(1180, 240, "U1", "C")
s.wire((950, 250), (950, 160)); s.two("C8", 950, 160, 1030, 160); s.wire((1030, 160), (1250, 160), (1250, 240)); s.wire((1225, 240), (1310, 240)); s.label("FO", 1280, 240, "d"); s.two("R11", 1310, 240, 1380, 240); s.label("OUT", 1380, 240, "r")
s.op("U4", "", 480, 720, pin=(1, 6, 7)); s.wire((450, 730), (430, 730), (430, 830)); s.two("R27", 300, 760, 300, 830); s.pw("+4V5", 300, 760); s.wire((300, 830), (430, 830)); s.terra("R28", 300, 830); s.label("OV", 370, 830, "u"); s.two("R29", 460, 830, 530, 830); s.wire((430, 830), (460, 830)); s.wire((530, 830), (580, 830), (580, 720)); s.wire((510, 720), (640, 720)); s.two("R30", 620, 650, 620, 720); s.pw("+4V5", 620, 650); s.label("OQ", 640, 720, "r")
s.wire((450, 710), (400, 710), (400, 640)); s.two("R31", 450, 640, 520, 640); s.wire((400, 640), (450, 640)); s.wire((520, 640), (560, 640), (560, 720)); s.wire((300, 640), (400, 640)); s.two("C15", 300, 640, 300, 700) if 0 else s.terra("C15", 200, 640); s.wire((200, 640), (300, 640)); s.label("OC", 260, 640, "u")
s.two("C16", 780, 700, 850, 700); s.label("OC", 780, 700); s.two("R32", 850, 700, 920, 700); s.label("OD", 850, 700, "d"); s.wire((920, 700), (960, 700)); s.terra("R33", 940, 700); s.label("DITH", 960, 700, "r"); s.tx(560, 940, "Slow oscillator: tiny dither for the zero-crossing comparators", c="S")
for i, (n, r, o) in enumerate((("BAND1", "R49", "L1"), ("BAND2", "R50", "L2"), ("BAND3", "R51", "L3"), ("BAND4", "R52", "L4"), ("HP_IN", "R53", "L5"), ("FO", "R54", "LOUT"))): s.two(r, 1250, 560 + 55 * i, 1320, 560 + 55 * i); s.label(n, 1250, 560 + 55 * i); s.label(o, 1320, 560 + 55 * i, "r")
s.tx(1285, 520, "Taps to the LED board", c="S")
s.page("3. Local ±4.5 V supplies, connectors, decoupling")
s.reg45(200, 170)
for i, (c, n) in enumerate((("J1", "supply ±17 V"), ("J2", "from crossover 4"), ("J3", "bands"), ("J4", "output"), ("J5", "kills to crossovers"), ("J6", "kill levers"), ("J7", "levels to LEDs"))): s.conn(c, 580 + 145 * i, 170, n)
for i, t in enumerate(("TP1", "TP2", "TP3", "TP5")): s.tp(t, 580 + 145 * i, 370)
x = 560
for r, p in (("U1", (4, 11)), ("U2", (16, 7, 8, 6)), ("U3", (3, 12)), ("U4", (3, 12)), ("U5", (14, 7)), ("U6", (14, 7)), ("U7", (14, 7)), ("U10", (14, 7)), ("U11", (14, 7)), ("U12", (14, 7))): x = s.alim(r, x, 450, p) + 27
s.tx(980, 570, "Unused sections, tied off", c="S"); s.buf(600, 640, "U1", "D"); s.wire((570, 650), (560, 650), (560, 665)); s.gnd(560, 665)
def legati(ref, x, y, a, m, nome):
    b = s.box(ref, x, y, [(p, n) for p, n in a], [], nome=nome, w=60)
    for p, n in a: (s.gnd(*b[str(p)]) if len(a) == 1 else s.label(s.P[ref][2][str(p)], *b[str(p)]))
legati("U2", 800, 610, [(15, "Y"), (1, "Y1"), (2, "Y0"), (10, "SY"), (4, "Z"), (3, "Z1"), (5, "Z0"), (9, "SZ")], 0, "4053 B, C")
legati("U4", 960, 610, [(8, "−"), (9, "+"), (10, "−"), (11, "+")], 0, "LM339"); legati("U7", 1120, 610, [(4, "A"), (5, "B"), (9, "A"), (10, "B"), (12, "A"), (13, "B")], 0, "XOR ×3"); legati("U12", 1280, 610, [(12, "D"), (11, "CK"), (13, "CLR"), (10, "PRE")], 0, "74HC74"); legati("U5", 1420, 610, [(13, "in")], 0, "HC14")
s.resto(60, 790, 40)
import sys; sys.exit(0 if s.scrivi() else 1)
