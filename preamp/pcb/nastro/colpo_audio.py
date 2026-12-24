"""Musica sintetica di prova per il colpo della NASTRO: rullante e accordo in levare da soli, poi con cassa e basso.
python3 colpo_audio.py sorgente <file.wav>            scrive la sorgente (mono, 48 kHz, 24 bit, meta' ampiezza: x4,5 = 3,2 V di picco, +9 dBu)
python3 colpo_audio.py finale <da.wav> <a.wav> <dB>   guadagno uguale per tutti i file del confronto"""
import math, random, sys, wave
FS = 48000
def leggi(f):
    w = wave.open(f); n, c = w.getsampwidth(), w.getnchannels(); b = w.readframes(w.getnframes())
    return [int.from_bytes(b[i:i + n], "little", signed=True) / (1 << (8 * n - 1)) for i in range(0, len(b), n * c)]
def scrivi(f, x):
    w = wave.open(f, "wb"); w.setnchannels(1); w.setsampwidth(3); w.setframerate(FS)
    w.writeframes(b"".join(int(max(-1, min(1, v)) * 8388607).to_bytes(3, "little", signed=True) for v in x)); w.close()
def sorgente():
    random.seed(7); x = [0.0] * int(7.0 * FS); b = 60 / 140
    def metti(t, dur, g):
        i0 = int(t * FS)
        for i in range(int(dur * FS)):
            if i0 + i < len(x): x[i0 + i] += g(i / FS)
    def rullante(t):
        s = [0.0]
        def g(u):
            s[0] += .5 * (random.uniform(-1, 1) - s[0]); return .5 * math.exp(-u / .06) * math.sin(6.2832 * 200 * u) + .45 * math.exp(-u / .08) * s[0]
        metti(t, .4, g)
    def accordo(t): metti(t, .16, lambda u: min(1, u / .002) * min(1, (.16 - u) / .01) * .16 * sum(math.sin(6.2832 * f * u) + .4 * math.sin(6.2832 * 2 * f * u) for f in (440, 523.25, 659.25)))
    def cassa(t): metti(t, .35, lambda u: .6 * math.exp(-u / .12) * math.sin(6.2832 * (50 * u + 3 * (1 - math.exp(-u / .03)))))
    def basso(t, d, f): metti(t, d, lambda u: min(1, u / .01) * min(1, (d - u) / .02) * .25 * (math.sin(6.2832 * f * u) + .25 * math.sin(6.2832 * 2 * f * u)))
    for i in range(3): rullante(.3 + 2 * i * b); accordo(.3 + (2 * i + 1) * b)
    t0 = .3 + 6 * b
    for i in range(8):
        accordo(t0 + (i + .5) * b)
        if i % 4 == 2: rullante(t0 + i * b); cassa(t0 + i * b)
        basso(t0 + i * b, b * .9, (55, 55, 65.4, 49)[i % 4])
    return x
if __name__ == "__main__":
    if sys.argv[1] == "sorgente":
        x = sorgente(); p = max(map(abs, x)); print("picco", p); scrivi(sys.argv[2], [.5 * v for v in x])
    else: g = 10 ** (float(sys.argv[4]) / 20); x = [v * g for v in leggi(sys.argv[2])]; print("picco", max(map(abs, x))); scrivi(sys.argv[3], x)
