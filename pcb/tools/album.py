"""Album delle PCB: render 3D di KiCad (sopra e sotto) di tutte le schede correnti in un PDF.

Lancio (Python di KiCad, serve pcbnew per le misure):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 pcb/tools/album.py

Uscita: pcb/album-pcb.pdf. Le immagini intermedie stanno in pcb/album/ (fuori da git).
Le schede in archivio/ restano fuori. Il PDF e' scritto a mano (JPEG incorporati), senza pacchetti.
"""
import os
import subprocess
import sys

import pcbnew

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PCB = os.path.join(RADICE, "pcb")
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
CACHE = os.path.join(PCB, "album")
USCITA = os.path.join(PCB, "album-pcb.pdf")

# Ordine dei moduli: fase 1, poi fase 2, sistema, fuori dal mixer.
MODULI = [
    ("canale", "Canale CDJ/line"),
    ("fx-send", "FX SEND"),
    ("fx-ret", "Ritorni FX"),
    ("mic", "MIC"),
    ("mono", "MONO"),
    ("master", "Master"),
    ("cue", "CUE"),
    ("five-way", "5-way"),
    ("filtro", "Filtro"),
    ("psu-in", "PSU-IN"),
    ("box", "Box del PSU (esterno)"),
    ("backplane", "Backplane"),
    ("lickshot", "FLETCHER (lickshot, rack 1U)"),
]
LATO_LUNGO = 2400  # pixel del lato lungo dell'immagine


def schede():
    elenco = []
    for cartella, titolo in MODULI:
        base = os.path.join(PCB, cartella)
        trovate = []
        for r, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d != "archivio" and not d.endswith("-backups")]
            for f in files:
                if f.endswith(".kicad_pcb"):
                    trovate.append(os.path.join(r, f))
        # prima le schede di segnale, poi le schede comandi
        trovate.sort(key=lambda p: ("comandi" in p, p))
        for p in trovate:
            elenco.append((titolo, p))
    return elenco


def misure(percorso):
    b = pcbnew.LoadBoard(percorso)
    bb = b.GetBoardEdgesBoundingBox()
    w = pcbnew.ToMM(bb.GetWidth())
    h = pcbnew.ToMM(bb.GetHeight())
    n = len(b.GetFootprints())
    strati = b.GetCopperLayerCount()
    return w, h, n, strati


def render(percorso, lato, w_mm, h_mm):
    nome = os.path.splitext(os.path.basename(percorso))[0]
    out = os.path.join(CACHE, "%s-%s.jpg" % (nome, lato))
    if w_mm >= h_mm:
        wp, hp = LATO_LUNGO, int(LATO_LUNGO * h_mm / w_mm * 1.06) + 60
    else:
        hp, wp = LATO_LUNGO, int(LATO_LUNGO * w_mm / h_mm * 1.06) + 60
    # kicad-cli inquadra il lato lungo della scheda sull'altezza dell'immagine:
    # una scheda larga va ingrandita del rapporto fra i lati.
    zoom = 0.97 * min(wp / hp, w_mm / h_mm) if w_mm > h_mm else 1.0
    if (not os.path.exists(out)) or os.path.getmtime(out) < os.path.getmtime(percorso):
        subprocess.run([CLI, "pcb", "render", "-o", out, "-w", str(wp), "-h", str(hp),
                        "--side", lato, "--zoom", "%.3f" % zoom, "--quality", "high", "--background", "opaque", percorso],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return (out,) + dimensioni_jpeg(out)


def dimensioni_jpeg(percorso):
    """Larghezza e altezza vere dal marcatore SOF: kicad-cli arrotonda quelle chieste."""
    with open(percorso, "rb") as f:
        d = f.read()
    i = 2
    while i < len(d):
        m = d[i + 1]
        lung = int.from_bytes(d[i + 2:i + 4], "big")
        if m in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(d[i + 7:i + 9], "big"), int.from_bytes(d[i + 5:i + 7], "big")
        i += 2 + lung
    raise ValueError("SOF non trovato in " + percorso)


# ---------- PDF scritto a mano ----------

def testo_pdf(s):
    s = s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    return s.encode("cp1252")


class Pdf:
    def __init__(self):
        self.oggetti = []  # bytes di ogni oggetto, indice+1 = numero

    def aggiungi(self, corpo):
        self.oggetti.append(corpo)
        return len(self.oggetti)

    def riserva(self):
        self.oggetti.append(None)
        return len(self.oggetti)

    def imposta(self, n, corpo):
        self.oggetti[n - 1] = corpo

    def scrivi(self, percorso, radice):
        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offs = []
        for i, corpo in enumerate(self.oggetti, 1):
            offs.append(len(out))
            out += b"%d 0 obj\n" % i + corpo + b"\nendobj\n"
        xref = len(out)
        out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(self.oggetti) + 1)
        for o in offs:
            out += b"%010d 00000 n \n" % o
        out += b"trailer\n<< /Size %d /Root %d 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
            len(self.oggetti) + 1, radice, xref)
        with open(percorso, "wb") as f:
            f.write(out)


def stream(dizionario, dati):
    return b"<< " + dizionario + b" /Length %d >>\nstream\n" % len(dati) + dati + b"\nendstream"


def main():
    os.makedirs(CACHE, exist_ok=True)
    elenco = schede()
    PW, PH = 1190.55, 841.89  # A3 orizzontale
    M = 36
    pdf = Pdf()
    font = pdf.aggiungi(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    fontb = pdf.aggiungi(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
    pagine_id = pdf.riserva()
    pagine = []

    def pagina(contenuto, immagini):
        risorse = b"<< /Font << /F1 %d 0 R /F2 %d 0 R >>" % (font, fontb)
        if immagini:
            risorse += b" /XObject << " + b" ".join(b"/%s %d 0 R" % (k.encode(), v) for k, v in immagini) + b" >>"
        risorse += b" >>"
        c = pdf.aggiungi(stream(b"", contenuto))
        p = pdf.aggiungi(b"<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.2f %.2f] /Resources %s /Contents %d 0 R >>"
                         % (pagine_id, PW, PH, risorse, c))
        pagine.append(p)

    def riga(x, y, s, size=11, bold=False):
        return b"BT /%s %d Tf %.1f %.1f Td (" % (b"F2" if bold else b"F1", size, x, y) + testo_pdf(s) + b") Tj ET\n"

    # dati e render
    voci = []
    for i, (modulo, p) in enumerate(elenco, 1):
        w, h, n, strati = misure(p)
        rel = os.path.relpath(p, RADICE)
        print("[%d/%d] %s  %.1f x %.1f mm" % (i, len(elenco), rel, w, h), flush=True)
        imgs = [render(p, lato, w, h) for lato in ("top", "bottom")]
        voci.append((modulo, rel, w, h, n, strati, imgs))

    # copertina con l'indice
    c = riga(M, PH - M - 30, "maelcum_mixer - album delle PCB", 28, True)
    c += riga(M, PH - M - 56, "%d schede correnti, render 3D di KiCad 10 (faccia sopra e faccia sotto). "
              "La scheda N sta a pagina N+1. Generato da pcb/tools/album.py." % len(voci), 12)
    y = PH - M - 100
    col = 0
    for k, (modulo, rel, w, h, n, strati, _) in enumerate(voci, 1):
        x = M + col * (PW - 2 * M) / 2
        c += riga(x, y, "%2d.  %s" % (k, os.path.basename(rel).replace(".kicad_pcb", "")), 11, True)
        c += riga(x + 190, y, "%s  -  %.0f x %.0f mm, %d strati, %d componenti" % (modulo, w, h, strati, n), 10)
        y -= 18
        if y < M + 20 and col == 0:
            col, y = 1, PH - M - 100
    pagina(c, [])

    # una pagina per scheda
    for k, (modulo, rel, w, h, n, strati, imgs) in enumerate(voci, 1):
        immagini = []
        for j, (f, wp, hp) in enumerate(imgs):
            with open(f, "rb") as fh:
                dati = fh.read()
            immagini.append(("I%d" % j, pdf.aggiungi(stream(
                b"/Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceRGB "
                b"/BitsPerComponent 8 /Filter /DCTDecode" % (wp, hp), dati))))
        c = riga(M, PH - M - 22, "%d.  %s" % (k, os.path.basename(rel).replace(".kicad_pcb", "")), 22, True)
        c += riga(M, PH - M - 42, "%s  -  %.1f x %.1f mm, %d strati di rame, %d componenti  -  %s"
                  % (modulo, w, h, strati, n, rel), 11)
        top = PH - M - 60
        aw, ah = PW - 2 * M, top - M - 18
        wp, hp = imgs[0][1], imgs[0][2]
        # affiancate se la scheda e' alta, una sopra l'altra se e' larga
        s_aff = min((aw - 20) / 2 / wp, ah / hp)
        s_col = min(aw / wp, (ah - 30) / 2 / hp)
        if s_aff >= s_col:
            s = s_aff
            pos = [(M, top - hp * s), (M + wp * s + 20, top - hp * s)]
        else:
            s = s_col
            pos = [(M, top - hp * s - 14), (M, top - 2 * hp * s - 44)]
        for j, (x, y0) in enumerate(pos):
            c += b"q %.2f 0 0 %.2f %.2f %.2f cm /I%d Do Q\n" % (wp * s, hp * s, x, y0, j)
            c += riga(x, y0 - 14 if s_aff >= s_col else y0 + hp * s + 4,
                      "faccia sopra (F)" if j == 0 else "faccia sotto (B), vista da sotto", 10, True)
        pagina(c, immagini)

    pdf.imposta(pagine_id, b"<< /Type /Pages /Kids [" + b" ".join(b"%d 0 R" % p for p in pagine)
                + b"] /Count %d >>" % len(pagine))
    radice = pdf.aggiungi(b"<< /Type /Catalog /Pages %d 0 R >>" % pagine_id)
    pdf.scrivi(USCITA, radice)
    print("Scritto %s: %d pagine" % (os.path.relpath(USCITA, RADICE), len(pagine)))


if __name__ == "__main__":
    sys.exit(main())
