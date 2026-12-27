from disegna import Schema
s = Schema("led", "preamp/pcb/led/led.kicad_pcb", "LED board: band indicators and level meter")
def picco(i, y, ing, r, c, d, u, uscita=None):
    """raddrizzatore di picco con tenuta: r = (serie, massa, uscita, scarica), c = (compensazione, tenuta)"""
    s.two(r[0], 90, y, 160, y); s.label(ing, 90, y); s.wire((160, y), (290, y)); s.terra(r[1], 200, y); s.label("I%d" % i, 240, y, "u"); s.op(u, "A", 320, y - 10); s.wire((350, y - 10), (400, y - 10)); s.label("O%d" % i, 375, y - 10, "d"); s.two(r[2], 400, y - 10, 470, y - 10); s.two(d, 470, y - 10, 540, y - 10); s.label("A%d" % i, 470, y - 10, "d"); s.wire((540, y - 10), (740, y - 10)); s.label("H%d" % i, 600, y - 10, "u")
    s.wire((290, y - 20), (275, y - 20), (275, y - 100), (560, y - 100), (560, y - 10)); s.wire((390, y - 10), (390, y - 62)); s.two(c[0], 390, y - 62, 460, y - 62); s.wire((460, y - 62), (560, y - 62)); s.terra(c[1], 620, y - 10); s.terra(r[3], 700, y - 10); s.buf(770, y - 20, u, "B"); s.wire((815, y - 20), (870, y - 20)); s.label("E%d" % i, 845, y - 20, "u")
def canale(i, y):
    k = 8 * (i - 1); R = lambda n: "R%d" % (n + k); C = lambda n: "C%d" % (n + 6 * (i - 1)); L = "U%d" % (20 + i)
    picco(i, y, "L%d" % i, (R(9), R(10), R(11), R(12)), (C(10), C(11)), "D%d" % (2 * i - 1), "U%d" % (10 + i))
    for j, (u, v, o) in enumerate((((14, 8, 9), "VY", "KR"), ((13, 10, 11), "VG", "KG"), ((1, 6, 7), "VR", "LT"))):
        Y = y - 10 + 95 * j; s.op(L, "", 960, Y, pin=u); s.wire((870, Y - 10), (930, Y - 10)); s.wire((915, Y + 10), (930, Y + 10)); s.label(v, 915, Y + 10)
    s.wire((870, y - 20), (870, y + 170)); t = lambda n: "%s%d" % (n, i)
    s.wire((990, y - 10), (1330, y - 10)); s.label(t("KR"), 1030, y - 10, "u"); s.two(R(15), 1330, y - 10, 1400, y - 10); s.label(t("R"), 1400, y - 10, "r")
    s.wire((990, y + 180), (1130, y + 180)); s.two(R(13), 1010, y + 115, 1010, y + 180); s.pw("+5V", 1010, y + 115); s.terra(C(13), 1060, y + 180); s.label(t("LT"), 1090, y + 180, "u"); s.wire((1130, y + 180), (1130, y + 190), (1150, y + 190)); s.op(L, "", 1180, y + 180, pin=(2, 4, 5)); s.wire((1140, y + 170), (1150, y + 170)); s.wire((1140, y + 170), (1140, y + 155)); s.label("VTL", 1140, y + 155, "u")
    s.wire((1210, y + 180), (1290, y + 180), (1290, y + 90)); s.two("D%d" % (2 * i), 1240, y - 10, 1240, y + 60, "l"); s.wire((1240, y + 60), (1240, y + 180)); s.two(R(14), 1340, y + 180, 1410, y + 180); s.wire((1290, y + 180), (1340, y + 180)); s.label("+5V", 1410, y + 180, "r"); s.label(t("LQ"), 1310, y + 180, "d")
    s.fet("Q%d" % i, 1320, y + 90); s.wire((1330, y + 60), (1330, y + 40)); s.label(t("F"), 1330, y + 50, "l"); s.two(R(16), 1330, y + 40, 1400, y + 40); s.label(t("G"), 1400, y + 40, "r"); s.wire((1330, y + 120), (1330, y + 140), (1200, y + 140), (1200, y + 85), (990, y + 85)); s.label(t("KG"), 1060, y + 85, "d")
nota = "Peak rectifier with hold, then four comparators: green above VG, red above VY (the green LED is then switched off by Q), VR stretches the clip flash for about half a second.\nFive identical channels."
for p, l in (("1. Band LEDs, channels 1 and 2", (1, 2)), ("2. Band LEDs, channels 3 and 4", (3, 4))):
    s.page(p, nota)
    for j, i in enumerate(l): canale(i, 240 + 430 * j)
s.page("3. Band LED channel 5 and level meter", nota); canale(5, 240)
picco(6, 700, "MET", ("R49", "R50", "R51", "R52"), ("C40", "C41"), "D11", "U16")
b = s.box("U8", 1080, 640, [(5, "SIG"), (6, "RHI"), (4, "RLO"), (7, "REF OUT"), (8, "REF ADJ"), (9, "MODE"), (3, "V+"), (2, "V−")], [(p, "LED %d" % n) for n, p in enumerate((1, 18, 17, 16, 15, 14, 13, 12, 11, 10), 1)], w=150)
s.wire((870, 680), (930, 680), (930, 640), b["5"]); s.label("+5V", *b["6"]); s.gnd(b["4"][0] - 24, b["4"][1]); s.wire(b["4"], (b["4"][0] - 24, b["4"][1])); s.label("MR", *b["7"]); s.wire(b["8"], (b["8"][0] - 60, b["8"][1])); s.gnd(b["8"][0] - 60, b["8"][1]); s.label("+17V", *b["9"]); s.label("+17V", *b["3"]); s.wire(b["2"], (b["2"][0], 810)); s.gnd(b["2"][0], 810)
for n, p in enumerate((1, 18, 17, 16, 15, 14, 13, 12, 11, 10), 1): s.label("M%d" % n, *b[str(p)], "r")
s.terra("R53", 1380, 700, "MR"); s.tx(1080, 920, "Bar-graph meter, common anode +5 V", c="S")
s.page("4. +5 V supply, thresholds, connectors, decoupling")
b = s.box("U7", 220, 190, [(3, "IN")], [(2, "OUT"), None, (1, "ADJ")]); s.pw("+17V", *b["3"]); s.wire(b["2"], (440, 190)); s.two("R1", 360, 190, 360, 250); s.wire(b["1"], (300, 230), (300, 250), (360, 250)); s.terra("R2", 360, 250); s.label("ADJ", 360, 250, "r"); s.label("+5V", 440, 190, "r")
s.two("R3", 560, 150, 560, 220); s.pw("+17V", 560, 150); s.two("R4", 560, 220, 560, 290); s.two("R5", 560, 290, 560, 360); s.terra("R6", 560, 360)
for n, c, y in (("VR", "C4", 220), ("VY", "C5", 290), ("VG", "C6", 360)): s.label(n, 560, y, "l")
for i, (n, c) in enumerate((("VR", "C4"), ("VY", "C5"), ("VG", "C6"))): s.terra(c, 200 + 90 * i, 420, n)
s.two("R7", 560, 500, 560, 570); s.pw("+5V", 560, 500); s.terra("R8", 560, 570); s.wire((560, 570), (650, 570)); s.terra("C7", 650, 570); s.label("VTL", 610, 570, "u")
for i, (c, n) in enumerate((("J1", "supply ±17 V"), ("J2", "levels from KILL"), ("J3", "from NASTRO"), ("J4", "band LEDs, common anode"), ("J5", "meter LEDs"))): s.conn(c, 780 + 170 * i, 170, n)
x = 740
for i in range(11, 17): x = s.alim("U%d" % i, x, 480, (8, 4)) + 30
x = 740
for i in range(21, 26): x = s.alim("U%d" % i, x, 610, (3, 12)) + 30
s.resto(60, 760, 40)
import sys; sys.exit(0 if s.scrivi() else 1)
