"""Pagine uguali su FLETCHER e MOLLY MILLIONS: alimentazione ed eco. Le sigle sono quelle della FLETCHER; Mappa le traduce per MOLLY."""
import re
class Mappa:
    """come lo Schema, ma cambia le sigle in ogni testo passato (parole intere, una volta sola)"""
    def __init__(s, sch, m): s.sch = sch; s.m = m; s.re = re.compile(r"\b(%s)(?=[A-F]?\b)" % "|".join(sorted(map(re.escape, m), key=len, reverse=True)))
    def t(s, v): return s.re.sub(lambda k: s.m[k[1]], v) if isinstance(v, str) else type(v)(map(s.t, v)) if isinstance(v, (list, tuple)) else v
    def __getattr__(s, n):
        f = getattr(s.sch, n); return lambda *a, **k: f(*map(s.t, a), **{q: s.t(v) for q, v in k.items()})
def alimentazione(s):
    s.page("1. Supply", "12 V DC in, no mains inside. +9 V for the CMOS chips and op-amps, +5 V for the delay line. VMID (half of +9 V) is the reference of every op-amp stage.")
    s.conn("J1", 90, 220, "DC in, 12 V"); s.conn("J4", 90, 440, "power switch")
    s.label("SW12", 270, 220); s.two("D1", 270, 220, 340, 220); s.wire((340, 220), (540, 220)); s.label("VIN", 360, 220, "u"); s.terra("C1", 390, 220); s.terra("C2", 470, 220)
    def reg(r, y, c1, c2, n):
        s.box(r, 600, y, [("3", "IN"), ("2", "GND")], [("1", "OUT")]); s.wire((540, y + 20), (540, y + 40)); s.gnd(540, y + 40); s.wire((660, y), (860, y)); s.terra(c1, 720, y); s.terra(c2, 800, y); s.pw(n, 860, y)
    reg("U10", 220, "C3", "C4", "+9V"); reg("U11", 460, "C6", "C7", "+5V")
    s.label("VIN", 270, 460); s.two("R1", 270, 460, 340, 460); s.wire((340, 460), (540, 460)); s.terra("C5", 400, 460); s.label("VIN5", 480, 460, "u")
    s.pw("+9V", 1000, 220); s.two("R2", 1000, 220, 1000, 290); s.two("R3", 1000, 290, 1000, 360); s.gnd(1000, 360); s.wire((1000, 290), (1180, 290)); s.terra("C8", 1080, 290); s.label("VMIDR", 1130, 290, "u"); s.buf(1210, 280, "U3", "A", None, "VMID")
    s.tx(1130, 440, "Half-supply reference", c="S")
def eco(s, n):
    s.page("%d. Echo: bucket-brigade delay" % n, "Dry signal plus feedback, attenuated by 14 dB, goes into one 4096-stage delay chip on +5 V. RV1 sets its input bias, RV2 cancels the clock.\nU6A restores the level: RV4 is trimmed so that the gain from SUM to POST is 0 dB.")
    s.inv(260, 240, "U5", "B", [("R19", "DRY"), ("R20", "FB")], ["R21"], plus=None); s.wire((230, 250), (215, 250), (215, 320)); s.label("VMID", 215, 320, "d"); s.wire((305, 240), (360, 240)); s.label("SUM", 332, 240, "u")
    s.two("R22", 360, 240, 430, 240); s.two("R23", 430, 240, 500, 240); s.wire((500, 240), (570, 240)); s.two("R24", 530, 240, 530, 310); s.label("VMID", 530, 310, "d"); s.two("C20", 570, 240, 640, 240); s.wire((640, 240), (890, 240)); s.label("BBD1IN", 690, 240, "u")
    s.two("R25", 760, 240, 760, 310); s.wire((760, 310), (760, 380)); s.pot("RV1", 680, 380, 1, 3); s.wire((720, 380), (760, 380)); s.pw("+5V", 680, 345); s.gnd(680, 415); s.terra("C21", 760, 380); s.label("BIAS1", 760, 345, "r")
    s.box("U20", 960, 240, [("13", "IN"), None, ("9", "CP1"), ("2", "CP2"), ("14", "VGG")], [("6", "OUT1"), None, None, ("7", "OUT2"), ("8", "VDD"), ("1", "GND")], w=110); s.label("CP1A", 890, 280); s.label("CP2A", 890, 300); s.label("VGGA", 890, 320); s.label("+5V", 1030, 320, "r"); s.label("AGND", 1030, 340, "r")
    s.wire((1030, 240), (1220, 240)); s.wire((1030, 300), (1190, 300), (1190, 310), (1220, 310)); s.pot("RV2", 1220, 275, 1, 3); s.wire((1110, 240), (1110, 180)); s.two("R26", 1110, 180, 1180, 180); s.gnd(1180, 180); s.terra("R27", 1140, 300); s.wire((1260, 275), (1300, 275)); s.label("BBD1OUT", 1300, 275, "r")
    s.box("U22", 330, 680, [("6", "OX2"), ("7", "OX1"), ("5", "OX3")], [("2", "CP1"), ("4", "CP2"), ("8", "VGG")], w=110, passo=40); s.label("CP1A", 400, 680, "r"); s.label("CP2A", 400, 720, "r"); s.wire((400, 760), (560, 760)); s.terra("C23", 450, 760); s.terra("C24", 520, 760); s.label("VGGA", 560, 760, "r")
    s.two("R28", 190, 680, 260, 680); s.wire((190, 680), (120, 680)); s.pot("RV3", 120, 645, 3, 1); s.wire((160, 645), (160, 610), (120, 610)); s.pot("RV9", 120, 575, 3, 1); s.comando(120, 575, "TIME"); s.wire((160, 575), (160, 540), (120, 540)); s.label("OSC1", 160, 540, "r")
    s.wire((260, 720), (190, 720)); s.label("OSC1", 190, 720); s.two("C26", 220, 720, 220, 760, "l"); s.wire((220, 760), (260, 760)); s.tx(330, 860, "Two-phase clock, 50 to 5 kHz (41 to 405 ms)", c="S")
    s.label("BBD1OUT", 800, 700); s.two("C27", 800, 700, 870, 700); s.two("R29", 870, 700, 940, 700); s.wire((940, 700), (1040, 700)); s.op("U6", "A", 1070, 710); s.wire((1040, 720), (1025, 720), (1025, 750)); s.label("VMID", 1025, 750, "d")
    s.wire((980, 700), (980, 590)); s.two("R30", 980, 590, 1050, 590); s.wire((1050, 590), (1130, 590)); s.pot("RV4", 1130, 625, 1, 3); s.wire((1170, 625), (1170, 660), (1130, 660)); s.wire((1170, 660), (1170, 710), (1100, 710)); s.wire((1170, 710), (1220, 710)); s.label("POST", 1220, 710, "r"); s.tx(1070, 860, "Make-up gain", c="S")
    s.page("%d. Feedback loop, mixer and output" % (n + 1), "The echo returns through a 150 Hz high-pass, the REPEATS knob and a diode limiter, so the loop saturates softly instead of clipping the delay chip.")
    s.label("POST", 100, 260); s.two("C30", 100, 260, 170, 260); s.wire((170, 260), (300, 260)); s.two("R36", 230, 260, 230, 330); s.two("R37", 230, 330, 230, 400); s.label("VMID", 230, 400, "d"); s.buf(330, 250, "U7", "A"); s.wire((375, 250), (500, 250)); s.label("GY", 430, 250, "u")
    s.pot("RV10", 500, 285, 3, 1); s.comando(500, 285, "REPEATS"); s.label("VMID", 500, 320, "d"); s.wire((540, 285), (570, 285)); s.two("R38", 570, 285, 640, 285); s.two("R39", 640, 285, 710, 285); s.wire((710, 285), (1010, 285)); s.label("SATD", 740, 285, "u")
    for r, x in (("R40", 770), ("D6", 850)): s.two(r, x, 285, x, 355); s.label("VMID", x, 355, "d")
    s.two("D7", 945, 355, 945, 285); s.label("VMID", 945, 355, "d")
    s.op("U7", "B", 1040, 275); s.wire((1010, 265), (985, 265), (985, 200)); s.two("R42", 985, 200, 1090, 200); s.wire((1090, 200), (1090, 275), (1070, 275)); s.two("R41", 985, 200, 985, 130); s.label("VMID", 985, 130, "l"); s.wire((1090, 275), (1140, 275)); s.label("FB", 1140, 275, "r")
    s.label("POST", 120, 640); s.wire((120, 640), (170, 640)); s.pot("RV11", 170, 675, 3, 1); s.comando(170, 675, "ECHO LEVEL"); s.label("VMID", 170, 710, "d"); s.wire((210, 675), (250, 675), (250, 662), (330, 662))
    s.inv(460, 620, "U6", "B", [("R31", "DRY"), ("R32", None)], ["R33"], plus=None); s.label("ECOW", 290, 662, "d"); s.wire((430, 630), (415, 630), (415, 710)); s.label("VMID", 415, 710, "d")
    s.wire((505, 620), (550, 620)); s.two("R34", 550, 620, 620, 620); s.wire((620, 620), (650, 620)); s.two("C29", 650, 620, 720, 620); s.wire((720, 620), (840, 620)); s.terra("R35", 780, 620); s.label("JOUT", 840, 620, "r"); s.conn("J3", 1040, 620, "output, 1/4 in jack"); s.tx(690, 760, "Output mixer, 0 dBu", c="S")
