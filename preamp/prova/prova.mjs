// Prova in node del motore della pagina: uguale al banco coi tagli di oggi, somma piatta, kill, manopole in corsa, peso.
import { readFileSync, writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { motore, pannello, TAGLI, CELLA } from "./genera.mjs";
globalThis.sampleRate = 48000;
const f = join(mkdtempSync(join(tmpdir(), "preamp-")), "motore.mjs");
writeFileSync(f, motore());
const { Dispositivo: Nuovo, Banco } = await import(pathToFileURL(f));
const fv = f.replace("motore", "vecchio"); writeFileSync(fv, motore(false)); const { Dispositivo: Banda } = await import(pathToFileURL(fv));
const { Dispositivo: Oggi } = await import("../../web/dsp/mc-5way-s-l.js");
const FS = 48000, B = 128;
let errori = 0;
const esito = (ok, t) => { if (!ok) errori++; console.log((ok ? "OK     " : "ERRORE ") + t); };
const corri = (d, x, ogni) => {
  const y = new Float32Array(x.length), o = [[new Float32Array(B), new Float32Array(B)]];
  for (let k = 0; k + B <= x.length; k += B) { ogni?.(d, k / FS); const i = x.subarray(k, k + B); d.process(i, i, o, B); y.set(o[0][0], k); }
  return y;
};
const rumore = (n, a) => { let s = 1; return Float32Array.from({ length: n }, () => { s = (s * 16807) % 2147483647; return a * (2 * s / 2147483647 - 1); }); };
const x = rumore(FS * 2 - (FS * 2) % B, 0.3);

{ const a = new Oggi(), b = new Banda(); a.set("gmed", 2);
  for (const d of [a, b]) { d.set("growl", 40); d.set("nastro", 40); d.set("g_2", 70); }
  const p = corri(a, x), q = corri(b, x); let m = 0; for (let k = 0; k < p.length; k++) m = Math.max(m, Math.abs(p[k] - q[k]));
  esito(m < 1e-5, `coi tagli e il GAIN di oggi suona come il banco: scarto massimo ${m.toExponential(1)}`); }

// GAIN: il suono segue la tabella della CELLA EQ (preamp/pcb/cella-eq/NOTE.md). Nota alla frequenza di POSITION, WIDTH a meta', le altre bande allo scatto
{ const NOTE = [[-55.6, -7.9, -4.8, -2.9, -1.5, 0, 1.6, 3.4, 5.8, 9.2, 15], null, null, [-55.6, -7.9, -4.5, -2.7, -1.3, 0, 1.4, 2.9, 4.9, 7.6, 12.1], [-55.6, -7.6, -4.1, -2.3, -1.1, 0, 1.1, 2.2, 3.7, 5.7, 9]];
  NOTE[1] = NOTE[2] = NOTE[0]; const FC = [[20, 6], [80, 5], [250, 6], [800, 6.25], [3000, 20 / 3]].map(([a, b]) => a * Math.sqrt(b)); let m = 0;
  const suona = (i, v) => { const d = new Nuovo(), n = Math.ceil(FS * 1.2 / B) * B, da = n >> 1; d.set("g_" + (i + 1), v);
    const y = corri(d, Float32Array.from({ length: n }, (_, k) => 0.05 * Math.sin(2 * Math.PI * FC[i] * k / FS))); let c = 0, s = 0;
    for (let k = da; k < n; k++) { c += y[k] * Math.cos(2 * Math.PI * FC[i] * k / FS); s += y[k] * Math.sin(2 * Math.PI * FC[i] * k / FS); } return 20 * Math.log10(2 * Math.hypot(c, s) / (n - da) / 0.05); };
  for (let i = 0; i < 5; i++) { const z = suona(i, 50); for (const j of [1, 3, 7, 10]) m = Math.max(m, Math.abs(suona(i, 10 * j) - z - NOTE[i][j])); }
  esito(m < 0.35, `GAIN come la scheda: scarto massimo ${m.toFixed(2)} dB a 10, 30, 70 e 100 % sulle cinque bande`); }

const t = (i, hz) => 100 * Math.log(hz / TAGLI[i][0]) / Math.log(TAGLI[i][1] / TAGLI[i][0]);
const livello = (hz, tagli, kill) => {
  const d = new Nuovo(); tagli.forEach((v, i) => d.set("t_" + (i + 1), t(i, v))); if (kill) d.set(kill, 1);
  const n = Math.ceil(FS * 1.2 / B) * B, y = corri(d, Float32Array.from({ length: n }, (_, k) => 0.2 * Math.sin(2 * Math.PI * hz * k / FS)));
  let c = 0, s = 0, da = n >> 1; for (let k = da; k < n; k++) { c += y[k] * Math.cos(2 * Math.PI * hz * k / FS); s += y[k] * Math.sin(2 * Math.PI * hz * k / FS); }
  return 20 * Math.log10(2 * Math.hypot(c, s) / (n - da) / 0.2);
};
const CASI = { "oggi": [60, 250, 1200, 8000], "tutti in basso": [40, 120, 500, 2700], "tutti in alto": [120, 500, 2700, 10000],
  "1 e 2 uniti": [120, 120, 1200, 8000], "2 e 3 uniti": [60, 500, 500, 8000], "3 e 4 uniti": [60, 250, 2700, 2700] };
for (const [n, c] of Object.entries(CASI)) {
  const v = [30, 60, 120, 250, 500, 1200, 2700, 8000, 14000].map((h) => livello(h, c));
  esito(Math.max(...v.map(Math.abs)) < 0.1, `somma piatta, ${n}: ${Math.min(...v).toFixed(3)} / ${Math.max(...v).toFixed(3)} dB`);
}
const k1 = livello(122, [60, 250, 1200, 8000], "k_kick"), k2 = livello(126, [40, 400, 1200, 8000], "k_kick");
esito(Math.abs(k1 + 19.5) < 0.5 && Math.abs(k2 + 34.1) < 0.8, `kill KICK al centro: ${k1.toFixed(1)} dB con 60/250, ${k2.toFixed(1)} dB con 40/400 (calcolo: -19,5 e -34,1)`);

{ const d = new Nuovo(); d.set("growl", 50); d.set("nastro", 50);
  const y = corri(d, x, (e, s) => { for (let i = 1; i < 5; i++) e.set("t_" + i, 50 + 50 * Math.sin(s * (9 + 4 * i))); });
  const p = y.reduce((a, b) => Math.max(a, Math.abs(b)), 0);
  esito(y.every(Number.isFinite) && p > 0.1 && p < 4, `tagli mossi in fretta con GROWL e NASTRO a meta': picco ${p.toFixed(2)}, nessun valore rotto`); }

{ const b = new Banco(FS), o = new Float32Array(B), sec = 10;
  b.msg({ t: "brano", x }); b.msg({ t: "play", v: true }); b.msg({ k: "growl", v: 50 }); b.msg({ k: "nastro", v: 50 }); b.msg({ k: "volume", v: 4 });
  let p = 0; const t0 = performance.now();
  for (let k = 0; k < sec * FS / B; k++) { b.rendi(o); for (const s of o) p = Math.max(p, Math.abs(s)); }
  const c = (performance.now() - t0) / sec / 10;
  esito(p <= 0.9, `protezione: picco in uscita ${p.toFixed(2)}`); esito(c < 60, `peso: ${c.toFixed(0)} % di un core con GROWL e NASTRO a meta'`); }
// 40 Hz col taglio a 60: LR4 = -1,57 dB per calcolo
{ const a = [[40, 0], [120, 1], [600, 2], [3000, 3], [14000, 4]].map(([hz, i]) => {
    const d = new Nuovo(); d.set(["k_sub", "k_kick", "k_mid", "k_high", "k_super"][i], 1);
    const x = Float32Array.from({ length: B * 400 }, (_, k) => 0.2 * Math.sin(2 * Math.PI * hz * k / FS)), o = [[new Float32Array(B), new Float32Array(B)]];
    for (let k = 0; k < 400; k++) { if (k === 300) d.bande.fill(0); const y = x.subarray(k * B, k * B + B); d.process(y, y, o, B); }
    return [d.bande.indexOf(Math.max(...d.bande)) === i, 20 * Math.log10(d.bande[i] / 0.2)]; });
  esito(a.every(([g, v]) => g && Math.abs(v) < 1.7), `LED: ogni nota accende la sua banda anche col kill inserito; livelli ${a.map((v) => v[1].toFixed(1)).join(" ")} dB`); }
{ const s = pannello(), m = readFileSync(new URL("modello.html", import.meta.url), "utf8");
  const ids = ["INGRESSO", "GROWL", "NASTRO", "TAGLIO_SUB_KICK", "TAGLIO_KICK_MID", "TAGLIO_MID_HIGH", "TAGLIO_HIGH_SUPER",
    ...["SUB", "KICK", "MID", "HIGH", "SUPER"].flatMap((b) => ["GAIN_", "POSITION_", "WIDTH_", "KILL_", "LED_"].map((c) => c + b)), ...Array.from({ length: 10 }, (_, i) => "METER_" + (i + 1))];
  const manca = ids.filter((i) => !s.includes(`id="${i}"`));
  esito(!manca.length && m.includes("<!--PANNELLO-->"), `pannello: ${ids.length} pezzi con un nome${manca.length ? ", mancano " + manca : ""}`); }
// la pagina scritta e' quella del pannello di oggi: stessi nomi, stesse posizioni, stesse scritte, stesso motore
{ const svg = readFileSync(new URL("../pannello/pannello.svg", import.meta.url), "utf8"), html = readFileSync(new URL("index.html", import.meta.url), "utf8");
  const pos = (s) => [...s.slice(s.indexOf('<g id="COMANDI">') + 16, s.indexOf('<g id="SCRITTE">')).matchAll(/<(?:g|circle) id="(\w+)"(?:>\s*<circle)? cx="([\d.]+)" cy="([\d.]+)"/g)].map((m) => m.slice(1).join(" "));
  const scr = (s) => [...s.matchAll(/<text x="[^>]*>[^<]*<\/text>/g)].map((m) => m[0]).filter((t) => t.includes("Helvetica Neue"));
  const a = pos(svg), b = pos(html), c = scr(svg);
  esito(a.length === 42 && a.join() === b.join(), `index.html: ${b.length} comandi con nome e posizione uguali a pannello.svg`);
  esito(c.length > 40 && c.every((t) => html.includes(t)), `index.html: ${c.length} scritte uguali a pannello.svg`);
  esito(html.includes(motore()), "index.html: motore aggiornato (altrimenti: node preamp/prova/genera.mjs)"); }
console.log(errori ? `NON PASSA (${errori})` : "PASSA"); process.exit(errori ? 1 : 0);
