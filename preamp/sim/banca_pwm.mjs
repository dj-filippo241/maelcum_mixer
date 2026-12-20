// Banca a 5 vie mono a resistenze commutate: calcolo esatto (non mediato) del sistema che commuta.
// 22 integratori, un orologio solo, quattro cicli. In ogni tratto il sistema e' lineare: si usa l'esponenziale
// di matrice e si cerca il regime sinusoidale. Uscita: risposta in banda audio e residuo alla commutazione.
// Uso: node preamp/sim/banca_pwm.mjs <fpwm kHz> [centrato|dente]
export const CORSE = [[40, 120], [120, 500], [500, 2700], [2700, 10000]], DMAX = 0.95;
const N = 22, M = N + 1, R2 = Math.SQRT2;
export const CASI = { "oggi 60/250/1k2/8k": [60, 250, 1200, 8000], "tutti in basso": [40, 120, 500, 2700], "tutti in alto": [120, 500, 2700, 10000],
  "VENU 80/170/1k1/8k": [80, 170, 1100, 8000], "KICK largo": [40, 400, 1200, 8000], "2 e 3 uniti": [60, 500, 500, 8000], "3 e 4 uniti": [60, 250, 2700, 2700] };
// righe: derivata di ogni stato (senza il ciclo) e uscita, come combinazione di stati e ingresso u (indice N)
function rete(g) {
  const z = () => new Float64Array(M), e = (i) => { const v = z(); v[i] = 1; return v; }, c = (...t) => { const v = z(); for (const [k, a] of t) for (let i = 0; i < M; i++) v[i] += k * a[i]; return v; };
  const righe = [], taglio = []; let p = e(N), s = z(), n = 0;
  for (let i = 0; i < 4; i++) {
    const b = [0, 1, 2, 3].map((k) => e(n + k)), v = c([1, p], [-2 * R2, b[0]], [-4, b[1]], [-2 * R2, b[2]], [-1, b[3]]);
    righe.push(v, b[0], b[1], b[2]); taglio.push(i, i, i, i); n += 4;
    if (i) { const q = [e(n), e(n + 1)], w = c([1, s], [-R2, q[0]], [-1, q[1]]); righe.push(w, q[0]); taglio.push(i, i); n += 2; s = c([1, w], [-R2, q[0]], [1, q[1]]); }
    s = c([1, s], [g[i], b[3]]); p = v;
  }
  return { righe, taglio, y: c([1, s], [g[4], p]) };
}
const mul = (A, B) => { const C = new Float64Array(M * M); for (let i = 0; i < M; i++) for (let k = 0; k < M; k++) { const a = A[i * M + k]; if (a) for (let j = 0; j < M; j++) C[i * M + j] += a * B[k * M + j]; } return C; };
const I = () => { const A = new Float64Array(M * M); for (let i = 0; i < M; i++) A[i * M + i] = 1; return A; };
function expm(A, t) { // Taylor: le matrici per tratto hanno norma piccola
  let n = 0; for (let i = 0; i < M; i++) { let r = 0; for (let j = 0; j < M; j++) r += Math.abs(A[i * M + j]); n = Math.max(n, r); }
  const q = Math.max(0, Math.ceil(Math.log2(n * t / 0.25 + 1e-30))), h = t / 2 ** q; let E = I(), T = I();
  for (let k = 1; k < 10; k++) { T = mul(T, A); for (let i = 0; i < M * M; i++) { T[i] *= h / k; E[i] += T[i]; } }
  for (let k = 0; k < q; k++) E = mul(E, E); return E;
}
function risolvi(A, b) { // complesso, A: [re, im] N x N
  const n = b[0].length, [R, J] = A, [x, y] = b;
  for (let c = 0; c < n; c++) {
    let m = c; for (let r = c + 1; r < n; r++) if (Math.hypot(R[r][c], J[r][c]) > Math.hypot(R[m][c], J[m][c])) m = r;
    for (const v of [R, J, x, y]) [v[c], v[m]] = [v[m], v[c]];
    const d = R[c][c] ** 2 + J[c][c] ** 2;
    for (let r = 0; r < n; r++) if (r !== c) { const a = (R[r][c] * R[c][c] + J[r][c] * J[c][c]) / d, k = (J[r][c] * R[c][c] - R[r][c] * J[c][c]) / d; if (!a && !k) continue;
      for (let j = c; j < n; j++) { R[r][j] -= a * R[c][j] - k * J[c][j]; J[r][j] -= a * J[c][j] + k * R[c][j]; }
      x[r] -= a * x[c] - k * y[c]; y[r] -= a * y[c] + k * x[c]; }
  }
  for (let c = 0; c < n; c++) { const d = R[c][c] ** 2 + J[c][c] ** 2, a = (x[c] * R[c][c] + y[c] * J[c][c]) / d; y[c] = (y[c] * R[c][c] - x[c] * J[c][c]) / d; x[c] = a; }
}
// Ingresso tenuto costante dentro ogni passetto (T/passi): errore trascurabile in banda audio, corretto per sinc e ritardo
export function banca(tagli, fpwm, g = [1, 1, 1, 1, 1], modo = "centrato", passi = 24) {
  const { righe, taglio, y } = rete(g), T = 1 / fpwm, D = tagli.map((f, i) => DMAX * f / CORSE[i][1]);
  const bordi = new Set(); for (let k = 0; k <= passi; k++) bordi.add(k / passi);
  const fin = D.map((d) => modo === "centrato" ? [0.5 - d / 2, 0.5 + d / 2] : [0, d]); fin.flat().forEach((b) => bordi.add(b));
  const b = [...bordi].sort((a, c) => a - c).filter((v, i, a) => !i || v - a[i - 1] > 1e-9), memo = new Map(), tratti = [];
  for (let k = 0; k + 1 < b.length; k++) {
    const m = (b[k] + b[k + 1]) / 2, t = (b[k + 1] - b[k]) * T, on = fin.map(([a, c]) => +(m > a && m < c)), ch = on.join("") + t.toFixed(13);
    if (!memo.has(ch)) { const A = new Float64Array(M * M); righe.forEach((r, i) => { const q = taglio[i], w = 2 * Math.PI * CORSE[q][1] / DMAX * on[q]; for (let j = 0; j < M; j++) A[i * M + j] = w * r[j]; }); memo.set(ch, expm(A, t)); }
    tratti.push([memo.get(ch), b[k] * T, t]);
  }
  let P = I(); for (const [E] of tratti) { const X = mul(E, P); for (let j = 0; j < M; j++) X[N * M + j] = j === N ? 1 : 0; P = X; } // solo la parte stati
  return (f) => {
    const w = 2 * Math.PI * f; // forzante: somma dei contributi di ogni tratto
    const avanza = (xr, xi) => { let sr = 0, si = 0, e2 = 0; const out = [];
      for (const [E, t0, t] of tratti) { const c = Math.cos(w * (t0 + t / 2)), s = Math.sin(w * (t0 + t / 2)), k = 1; xr[N] = c * k; xi[N] = s * k;
        const a = new Float64Array(M), d = new Float64Array(M); for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { a[i] += E[i * M + j] * xr[j]; d[i] += E[i * M + j] * xi[j]; }
        let yr = 0, yi = 0; for (let j = 0; j < N; j++) { yr += y[j] * (xr[j] + a[j]) / 2; yi += y[j] * (xi[j] + d[j]) / 2; } yr += y[N] * c; yi += y[N] * s;
        const br = yr * c + yi * s, bi = yi * c - yr * s; sr += br * t; si += bi * t; out.push([br, bi, t]); xr = a; xi = d; }
      sr /= T; si /= T; for (const [r, i, t] of out) e2 += ((r - sr) ** 2 + (i - si) ** 2) * t / T; return { xr, xi, sr, si, rip: Math.sqrt(e2) }; };
    const f0 = avanza(new Float64Array(M), new Float64Array(M)), c = Math.cos(w * T), s = Math.sin(w * T);
    const R = [], J = []; for (let i = 0; i < N; i++) { R.push(new Float64Array(N)); J.push(new Float64Array(N)); for (let j = 0; j < N; j++) R[i][j] = (i === j ? c : 0) - P[i * M + j]; J[i][i] = s; }
    const x = [...f0.xr].slice(0, N), q = [...f0.xi].slice(0, N); risolvi([R, J], [x, q]);
    const r = avanza(Float64Array.from([...x, 0]), Float64Array.from([...q, 0])); return { db: 20 * Math.log10(Math.hypot(r.sr, r.si)), rip: 20 * Math.log10(r.rip + 1e-12) };
  };
}
const F = Array.from({ length: 41 }, (_, i) => 20 * 10 ** (3 * i / 40));
if (process.argv[1]?.endsWith("banca_pwm.mjs")) {
  const k = +process.argv[2] || 250, modo = process.argv[3] || "centrato";
  console.log(`commutazione ${k} kHz, impulso ${modo}`);
  for (const [n, t] of Object.entries(CASI)) {
    const h = banca(t, k * 1e3, undefined, modo), v = F.map(h), d = v.map((x) => x.db), kk = banca(t, k * 1e3, [1, 0, 1, 1, 1], modo)(Math.sqrt(t[0] * t[1])).db;
    console.log(`  ${n.padEnd(20)} somma ${Math.min(...d).toFixed(3)} / ${Math.max(...d).toFixed(3)} dB   residuo peggiore ${Math.max(...v.map((x) => x.rip)).toFixed(1)} dB   kill KICK al centro ${kk.toFixed(1)} dB`);
  }
}
