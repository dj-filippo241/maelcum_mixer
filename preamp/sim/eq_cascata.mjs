// Le cinque celle EQ a interruttori in fila, stesso orologio: il residuo di una entra nella successiva.
// Regime esatto a 10 stati contro il prodotto delle curve ideali.   Uso: node preamp/sim/eq_cascata.mjs
const FP = 250e3, T = 1 / FP, DMAX = .95, HI = [120, 400, 1500, 5000, 20000], LO = [20, 80, 250, 800, 3000], GM = [15, 15, 15, 12, 9], n = 300, h = T / n;
function cascata(f0, k, b, f) {
  const w = 2 * Math.PI * f, w0 = HI.map((x) => 2 * Math.PI * x / DMAX), D = f0.map((x, i) => DMAX * x / HI[i]);
  const on = D.map((d) => Array.from({ length: n }, (_, i) => Math.max(0, Math.min((i + 1) / n, .5 + d / 2) - Math.max(i / n, .5 - d / 2)) * n));
  const der = (x, e, i) => { const d = new Float64Array(20); let r = e[0], m = e[1]; // d: stati 4q..4q+3 = b1 re, im, b2 re, im
    for (let q = 0; q < 5; q++) { const g = w0[q] * on[q][i] * h, a = 4 * q; d[a] = g * (r - k[q] * x[a] - x[a + 2]); d[a + 1] = g * (m - k[q] * x[a + 1] - x[a + 3]); d[a + 2] = g * x[a]; d[a + 3] = g * x[a + 1]; r += b[q] * k[q] * x[a]; m += b[q] * k[q] * x[a + 1]; }
    return [d, r, m]; };
  const giro = (x, u) => { x = Float64Array.from(x); let yr = 0, yi = 0;
    for (let i = 0; i < n; i++) { const c = Math.cos(w * (i + .5) * h), s = Math.sin(w * (i + .5) * h), e = u ? [c, s] : [0, 0]; const [p] = der(x, e, i), [q, r, m] = der(x.map((v, j) => v + p[j] / 2), e, i); yr += (r * c + m * s) / n; yi += (m * c - r * s) / n; x = x.map((v, j) => v + q[j]); }
    return [x, yr, yi]; };
  // (E - P) x0 = x forzato; sistema reale 20 x 20
  const z = new Float64Array(20), M = Array.from({ length: 20 }, () => new Float64Array(21)), c = Math.cos(w * T), s = Math.sin(w * T), [fz] = giro(z, 1);
  for (let j = 0; j < 20; j++) { z.fill(0); z[j] = 1; const [x] = giro(z, 0); for (let i = 0; i < 20; i++) M[i][j] = -x[i]; }
  for (let i = 0; i < 20; i += 2) { M[i][i] += c; M[i + 1][i + 1] += c; M[i][i + 1] -= s; M[i + 1][i] += s; } for (let i = 0; i < 20; i++) M[i][20] = fz[i];
  for (let q = 0; q < 20; q++) { let m = q; for (let r = q; r < 20; r++) if (Math.abs(M[r][q]) > Math.abs(M[m][q])) m = r; [M[q], M[m]] = [M[m], M[q]]; for (let r = 0; r < 20; r++) if (r !== q) { const a = M[r][q] / M[q][q]; for (let j = q; j < 21; j++) M[r][j] -= a * M[q][j]; } }
  const [, yr, yi] = giro(M.map((r, i) => r[20] / r[i]), 1); let id = 0; for (let q = 0; q < 5; q++) { const x = f / f0[q]; id += 10 * Math.log10(((1 - x * x) ** 2 + (k[q] * x * (1 + b[q])) ** 2) / ((1 - x * x) ** 2 + (k[q] * x) ** 2)); }
  return 10 * Math.log10(yr * yr + yi * yi) - id;
}
const F = Array.from({ length: 41 }, (_, i) => 20 * 10 ** (3 * i / 40));
for (const [t, p] of [["giu'", 0], ["meta'", .5], ["su", 1]]) for (const [g, sg] of [["tutto spinto", 1], ["tutto a -20 dB", 0], ["piatto", -1]]) {
  const f0 = LO.map((a, i) => a * (HI[i] / a) ** p), b = GM.map((x) => sg < 0 ? 0 : 10 ** ((sg ? x : -20) / 20) - 1); let m = 0; for (const f of F) for (const k of [1 / 3, 1.1, 3.3]) m = Math.max(m, Math.abs(cascata(f0, Array(5).fill(k), b, f)));
  console.log(`  POSITION ${t.padEnd(6)} GAIN ${g.padEnd(15)} scarto massimo ${m.toFixed(3)} dB`); }
