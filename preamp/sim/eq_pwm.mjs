// Cella EQ con POSITION a resistenze commutate: calcolo esatto a regime contro la curva ideale.
// Uso: node preamp/sim/eq_pwm.mjs [fpwm kHz]
const FPWM = (+process.argv[2] || 250) * 1e3, DMAX = 0.95, T = 1 / FPWM;
const BANDE = [["SUB", 20, 120, 15], ["KICK", 80, 400, 15], ["MID", 250, 1500, 15], ["HIGH", 800, 5000, 12], ["SUPER", 3000, 20000, 9]];
const C = (r, i = 0) => [r, i], som = (a, b) => [a[0] + b[0], a[1] + b[1]], mul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]];
const div = (a, b) => { const n = b[0] ** 2 + b[1] ** 2; return [(a[0] * b[0] + a[1] * b[1]) / n, (a[1] * b[0] - a[0] * b[1]) / n]; };
export function cella(f0, fhi, k, b, f) {
  const D = DMAX * f0 / fhi, w0 = 2 * Math.PI * fhi / DMAX, w = 2 * Math.PI * f, n = 400, h = T / n;
  // passi piccoli (T/400) con Runge-Kutta; i bordi dell'impulso cadono dentro un passo e pesano per la loro frazione
  const on = Array.from({ length: n }, (_, i) => Math.max(0, Math.min((i + 1) / n, .5 + D / 2) - Math.max(i / n, .5 - D / 2)) * n);
  const giro = (x1, x2, u) => { let y = C(0), q = 0; const ys = [];
    for (let i = 0; i < n; i++) { const g = w0 * on[i] * h, e = u ? C(Math.cos(w * (i + .5) * h), Math.sin(w * (i + .5) * h)) : C(0);
      const d = (a, c) => [[0, 1].map((r) => g * (e[r] - k * a[r] - c[r])), [0, 1].map((r) => g * a[r])];
      const [p1, p2] = d(x1, x2), m1 = som(x1, p1.map((v) => v / 2)), m2 = som(x2, p2.map((v) => v / 2)), [q1, q2] = d(m1, m2);
      const out = som(e, m1.map((v) => v * b * k)), z = mul(out, C(Math.cos(w * (i + .5) * h), -Math.sin(w * (i + .5) * h))); ys.push(z); y = som(y, z);
      x1 = som(x1, q1); x2 = som(x2, q2); }
    y = y.map((v) => v / n); for (const z of ys) q += ((z[0] - y[0]) ** 2 + (z[1] - y[1]) ** 2) / n; return [x1, x2, y, Math.sqrt(q)]; };
  const [a1, a2] = giro(C(1), C(0), 0), [b1, b2] = giro(C(0), C(1), 0), [c1, c2] = giro(C(0), C(0), 1), E = C(Math.cos(w * T), Math.sin(w * T)), neg = (v) => v.map((t) => -t);
  const A = som(E, neg(a1)), B = neg(b1), G = neg(a2), H = som(E, neg(b2)), det = som(mul(A, H), neg(mul(B, G)));
  const x1 = div(som(mul(c1, H), neg(mul(B, c2))), det), x2 = div(som(mul(A, c2), neg(mul(G, c1))), det), r = giro(x1, x2, 1);
  return [20 * Math.log10(Math.hypot(...r[2])), 20 * Math.log10(r[3] + 1e-12)];
}
const ideale = (f0, k, b, f) => { const x = f / f0, d = C(1 - x * x, k * x); return 20 * Math.log10(Math.hypot(...div(C(1 - x * x, k * x * (1 + b)), d))); };
const F = Array.from({ length: 49 }, (_, i) => 20 * 10 ** (i / 16));
console.log(`commutazione ${FPWM / 1e3} kHz: scarto massimo dalla curva ideale (20 Hz - 20 kHz) e residuo rispetto al segnale`);
for (const [n, lo, hi, g] of BANDE) for (const [t, f0] of [["giu'", lo], ["meta'", Math.sqrt(lo * hi)], ["su", hi]]) {
  let s = 0, r = -200; for (const k of [1 / 3, .9, 1 / .3]) for (const db of [g, -20]) { const b = 10 ** (db / 20) - 1; for (const f of [...F, f0]) { if (f > 20000) continue; const [a, p] = cella(f0, hi, k, b, f); s = Math.max(s, Math.abs(a - ideale(f0, k, b, f))); r = Math.max(r, p); } }
  console.log(`  ${n.padEnd(6)} ${t.padEnd(6)} ${String(Math.round(f0)).padStart(6)} Hz   ${s.toFixed(3)} dB   ${r.toFixed(0)} dB`);
}
