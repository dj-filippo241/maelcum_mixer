// Prova del motore di web/sirena/index.html (dec. 202). Uso: node web/tools/prova_sirena.mjs
import { readFileSync } from "node:fs";
const h = readFileSync(new URL("../sirena/index.html", import.meta.url), "utf8");
const src = h.match(/<script id="motore">([\s\S]*?)<\/script>/)[1];
const { Sirena, tEco } = new Function(src + ";return{Sirena,tEco}")();
const FS = 48000; let male = 0;
const ok = (n, c, d) => { console.log(c ? "ok  " : "MALE", n, d); if (!c) male++; };
const nuova = (o) => { const s = new Sirena(FS); for (const k in o) { s.msg({ k, v: o[k] }); if (k in s.s) s.s[k] = o[k]; } s.td = tEco(s.p.tempo, s.p.bbd) * FS; return s; };
const run = (s, t) => { const o = new Float64Array(Math.round(t * FS)); s.rendi(o); return o; };
const traccia = (s, t, passo = 48) => { const r = []; const o = new Float64Array(passo); for (let i = 0; i < t * FS / passo; i++) { s.rendi(o); r.push(s.f); } return r; };
const rms = (o) => Math.sqrt(o.reduce((a, x) => a + x * x, 0) / o.length);
{ const s = nuova({ pitch: 50, prof: 0, eco: 0, vol: 100, trig: 1 }); run(s, .1); const o = run(s, 1); let z = 0; for (let i = 1; i < o.length; i++) if (o[i - 1] <= 0 && o[i] > 0) z++; ok("pitch a profondità zero", Math.abs(z - Math.sqrt(60 * 3000)) < 3, z + " Hz"); }
for (const [n, w] of [["triangolo", 0], ["sega", 1], ["quadra", 2], ["seno", 3]]) { const s = nuova({ onda: w, prof: 50, pitch: 50 }); const r = traccia(s, 3); const rap = Math.log2(Math.max(...r.slice(5)) / Math.min(...r.slice(5))); ok("escursione " + n, Math.abs(rap - 2) < .1, rap.toFixed(2) + " ottave"); }
for (const inv of [0, 1]) { const s = nuova({ onda: 1, inv, vel: 20 }); const r = traccia(s, .5).slice(10, 200); const su = r.every((x, i) => !i || (inv ? x < r[i - 1] : x > r[i - 1])); ok("sega " + (inv ? "invertita scende" : "sale"), su, r[0].toFixed(0) + " -> " + r.at(-1).toFixed(0) + " Hz"); }
{ const s = nuova({ onda: 1, vel: 20 }); const a = traccia(s, .02).at(-1); run(s, 1.3); const b = s.f; s.msg({ k: "riparti", v: 1 }); const c = traccia(s, .02).at(-1); ok("riparti torna all'inizio", Math.abs(c - a) < 2 && b > a * 1.3, [a, b, c].map(x => x.toFixed(0)).join(" / ")); }
{ const s = nuova({ trig: 0 }); ok("spenta è muta", rms(run(s, .5)) < 1e-9, ""); }
for (const [bbd, max] of [[1, 410], [2, 819]]) { const s = nuova({ bbd, tempo: 100, rip: 0, eco: 100, vol: 100, prof: 0, trig: 1 }); run(s, .03); s.msg({ k: "trig", v: 0 }); const o = run(s, 1.5); let i = Math.round(.1 * FS); while (i < o.length && Math.abs(o[i]) < .02) i++; const t = (i / FS + .03) * 1000; ok("eco lunga " + bbd + " BBD", Math.abs(t - max) < 6, t.toFixed(0) + " ms"); }
for (const tempo of [0, 30, 60, 100]) { const s = nuova({ rip: 100, tempo, eco: 100, vol: 100, trig: 1 }); run(s, 1); s.msg({ k: "trig", v: 0 }); const a = run(s, 20), m = a.reduce((x, y) => Math.max(x, Math.abs(y)), 0), r = rms(a.slice(-FS)); ok("feedback al massimo, tempo " + tempo + ": dopo 20 s suona ancora, limitato", r > .01 && m <= 1, "livello " + r.toFixed(3) + ", picco " + m.toFixed(2)); }
{ const s = nuova({ rip: 60, trig: 1 }); run(s, 1); s.msg({ k: "trig", v: 0 }); run(s, 8); ok("feedback medio si spegne", rms(run(s, 1)) < 1e-3, ""); }
{ const s = nuova({}); const t = performance.now(); s.p.trig = 1; run(s, 10); const c = (performance.now() - t) / 100; ok("carico", c < 25, c.toFixed(1) + " % di un core"); }
process.exit(male ? 1 : 0);
