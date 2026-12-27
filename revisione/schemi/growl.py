from disegna import Schema
s = Schema("growl", "preamp/pcb/growl/growl.kicad_pcb", "GROWL board: multiband saturation")
s.page("1. Input filter and band split", "Second 60 kHz low-pass removes what is left of the 250 kHz switching. Then a 4th-order low-pass gives GLOW; the remainder, filtered, gives GMID.")
s.two("C3", 100, 220, 170, 220); s.label("IN", 100, 220); s.terra("R3", 100, 320, "IN"); s.two("R1", 170, 220, 240, 220); s.wire((240, 220), (370, 220)); s.terra("R2", 250, 220); s.terra("C4", 345, 220); s.label("F1", 285, 220, "u")
s.buf(400, 210, "U1", "A"); s.wire((445, 210), (500, 210)); s.label("FB", 470, 210, "d"); s.two("R4", 500, 210, 570, 210); s.wire((570, 210), (610, 210)); s.label("F3", 590, 210, "d"); s.two("R5", 610, 210, 680, 210); s.wire((680, 210), (770, 210)); s.terra("C6", 710, 210); s.label("F4", 740, 210, "u"); s.buf(800, 200, "U1", "B"); s.wire((845, 200), (900, 200)); s.label("E5", 900, 200, "r"); s.wire((570, 210), (570, 130)); s.two("C5", 570, 130, 640, 130); s.wire((640, 130), (870, 130), (870, 200))
def sk(x, y, r1, r2, cu, cd, u, a, m, p, o):
    s.two(r1, x, y, x + 70, y)
    if a: s.label(a, x, y)
    s.wire((x + 70, y), (x + 110, y)); s.label(m, x + 90, y, "d"); s.two(r2, x + 110, y, x + 180, y); s.wire((x + 180, y), (x + 270, y)); s.terra(cd, x + 210, y); s.label(p, x + 240, y, "u"); s.buf(x + 300, y - 10, "U2", u); s.wire((x + 70, y), (x + 70, y - 80)); s.two(cu, x + 70, y - 80, x + 140, y - 80); s.wire((x + 140, y - 80), (x + 370, y - 80), (x + 370, y - 10)); s.wire((x + 345, y - 10), (x + 400, y - 10)); s.label(o, x + 385, y - 10, "d")
sk(120, 530, "R10", "R11", "C9", "C10", "A", "E5", "GA1", "GA2", "GLP1"); s.wire((520, 520), (560, 520), (560, 530)); sk(560, 530, "R12", "R13", "C11", "C12", "B", None, "GB1", "GB2", "GLOW"); s.tx(560, 660, "Low band", c="S")
s.inv(300, 830, "U2", "C", [("R16", "GLOW")], ["R17", "C102"], plus=None); s.wire((270, 840), (255, 840), (255, 900)); s.two("R14", 170, 900, 240, 900); s.label("E5", 170, 900); s.wire((240, 900), (255, 900)); s.terra("R15", 255, 900); s.label("GRP", 255, 870, "r")
s.wire((345, 830), (430, 830)); s.label("GREST", 390, 830, "d"); s.two("R18", 430, 830, 500, 830); s.wire((500, 830), (620, 830)); s.terra("C13", 550, 830); s.label("GMC", 590, 830, "u"); s.buf(650, 820, "U2", "D", None, "GMID"); s.tx(650, 920, "Mid band: E5 minus GLOW, then a one-pole low-pass", c="S")
s.page("2. Two diode clippers, blend and output", "One GROWL knob, two ganged sections: section 2 drives the low clipper, section 1 sets how much of the result returns. The mid boost is fixed at +3 dB by R25/R26 with a jumper on J5 1-2.")
def catena(y, x1, x2, l, pre=None):
    """l = pezzi in fila fra x1 e x2, passo 70"""
    x = x1; d = 1 if x2 > x1 else -1
    for r in l: s.two(r, x, y, x + 70 * d, y); x += 70 * d
    if x != x2: s.wire((x, y), (x2, y))
s.manopola(130, 300, "GLOW", "GLW", "GLB", "GROWL\nsection 2"); s.terra("R19", 230, 420, "GLB"); s.terra("R20", 320, 420, "GLW"); s.buf(330, 290, "U3", "B", "GLW"); s.wire((375, 290), (400, 290)); s.label("GLD", 390, 290, "d")
def clip(x, y, u, rin, fb, a, b):
    s.op("U3", u, x, y); s.two(rin, x - 200, y - 10, x - 130, y - 10); s.wire((x - 130, y - 10), (x - 30, y - 10)); s.wire((x - 30, y + 10), (x - 38, y + 10), (x - 38, y + 20)); s.gnd(x - 38, y + 20); s.wire((x + 30, y), (x + 170, y)); L, R = x - 120, x + 160
    s.wire((L, y - 10), (L, y - 230)); s.wire((R, y), (R, y - 230)); catena(y - 60, L, R, [fb[0]]); catena(y - 112, L, R, [fb[1]]); catena(y - 170, L, R, a); catena(y - 230, R, L, b)
clip(640, 380, "A", "R21", ("R22", "C103"), ["D1", "R23"], ["D2", "D3", "D4", "R24"]); s.wire((400, 290), (400, 370), (440, 370)); s.label("GLGN", 530, 370, "d"); s.label("GLOUT", 810, 380, "r")
clip(640, 760, "C", "R25", ("R26", "C104"), ["D5", "D6", "D7", "R27"], ["D8", "D9", "D10", "R28"]); s.label("GMR", 440, 750); s.label("GMGN", 530, 750, "d"); s.label("GMOUT", 810, 760, "r")
s.two("C16", 980, 240, 1050, 240); s.label("GLOUT", 980, 240); s.two("C17", 980, 292, 1050, 292); s.label("GMOUT", 980, 292)
s.inv(1180, 250, "U3", "D", [("R29", None), ("R30", None), ("R31", "GLOW"), ("R32", "GMID")], ["R33", "C105"], "DDG")
s.manopola(1010, 600, "DDG", "DWG", "AGND", "GROWL\nsection 1"); s.terra("R9", 960, 760, "DWG"); s.buf(1180, 590, "U1", "D", "DWG", "DBG"); s.inv(1240, 780, "U1", "C", [("R6", "E5"), ("R7", "DBG")], ["R8", "C101"]); s.wire((1285, 780), (1340, 780)); s.label("DY1", 1310, 780, "d"); s.two("R34", 1340, 780, 1410, 780); s.label("OUT", 1410, 780, "r")
s.page("3. Connectors and decoupling")
for i, (c, n) in enumerate((("J1", "supply ±17 V"), ("J2", "input"), ("J3", "GROWL, 10k + 10k lin"), ("J5", "mid boost: jumper 1-2"), ("J6", "output"))): s.conn(c, 120 + 200 * i, 180, n)
for i in range(5): s.tp("TP%d" % (i + 1), 120 + 200 * i, 350)
x = 120
for r in ("U1", "U2", "U3"): x = s.alim(r, x, 480, (4, 11)) + 50
s.resto(120, 700)
import sys; sys.exit(0 if s.scrivi() else 1)
