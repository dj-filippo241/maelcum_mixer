
// Attorno al motore: il brano in mono, ingresso, confronto, volume e protezione per le orecchie.
export class Banco {
  constructor(fs) {
    this.fs = fs; this.d = new Dispositivo(); this.x = null; this.pos = 0; this.play = false;
    this.v = { ingresso: 1, volume: 0.5, dentro: 1 }; this.g = { ingresso: 1, volume: 0.5, dentro: 1, play: 0 };
    this.k = 1 - Math.exp(-1 / (0.01 * fs)); this.prot = 1; this.pkIn = this.pkOut = 0; this.protMin = 1;
    this.i = new Float32Array(128); this.o = [[new Float32Array(128), new Float32Array(128)]];
  }
  msg(m) {
    if (m.t === "brano") { this.x = m.x; this.pos = 0; }
    else if (m.t === "play") this.play = m.v;
    else if (m.t === "vai") { if (this.x) this.pos = Math.min(this.x.length - 1, Math.max(0, Math.floor(m.v * this.x.length))); }
    else if (m.k in this.v) this.v[m.k] = m.v;
    else this.d.set(m.k, m.v);
  }
  rendi(out) {
    const n = out.length, { i, g, v, k } = this;
    for (let a = 0; a < n; a++) {
      g.play += ((this.play && this.x ? 1 : 0) - g.play) * k;
      g.ingresso += (v.ingresso - g.ingresso) * k;
      let s = 0;
      if (this.x && (this.play || g.play > 1e-3)) { s = this.x[this.pos]; if (++this.pos >= this.x.length) this.pos = 0; }
      i[a] = s * g.play * g.ingresso;
      this.pkIn = Math.max(this.pkIn, Math.abs(i[a]));
    }
    this.d.process(i, i, this.o, n);
    const y = this.o[0][0];
    for (let a = 0; a < n; a++) {
      g.dentro += (v.dentro - g.dentro) * k; g.volume += (v.volume - g.volume) * k;
      let s = y[a] * g.dentro + i[a] * (1 - g.dentro);
      this.pkOut = Math.max(this.pkOut, Math.abs(s));
      s *= g.volume;
      const p = Math.abs(s), w = p * this.prot > 0.89 ? 0.89 / p : 1;
      this.prot = w < this.prot ? w : this.prot + (1 - this.prot) * 0.00005;
      this.protMin = Math.min(this.protMin, this.prot);
      s *= this.prot; out[a] = Math.abs(s) < 4 ? s : 0;
    }
  }
  meter() {
    const m = { in: this.pkIn, out: this.pkOut, prot: this.protMin, bande: [...this.d.bande], pos: this.x ? this.pos / this.x.length : 0 };
    this.pkIn = this.pkOut = 0; this.protMin = 1; this.d.bande.fill(0); return m;
  }
}
if (typeof AudioWorkletProcessor !== "undefined") registerProcessor("preamp", class extends AudioWorkletProcessor {
  constructor() { super(); this.b = new Banco(sampleRate); this.c = 0; this.port.onmessage = (e) => this.b.msg(e.data); }
  process(_, o) {
    const c = o[0]; this.b.rendi(c[0]); for (let q = 1; q < c.length; q++) c[q].set(c[0]);
    if (++this.c >= 12) { this.c = 0; this.port.postMessage(this.b.meter()); }
    return true;
  }
});
