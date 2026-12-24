// Scrive preamp/prova/index.html: il preamp mono da provare con un brano, in un file unico.
// Il motore e' il lato L del 5-way del banco (web/dsp/mc-5way-s-l.js), copiato senza ritoccarlo a mano:
// cambiano solo i quattro tagli, da fissi a manopole. GROWL MEDI sta su FISSI +3 (scelta del 18/12/2026).
// Uso: node preamp/prova/genera.mjs && node preamp/prova/prova.mjs
import { readFileSync, writeFileSync } from "node:fs";

export const TAGLI = [[40, 120, 60], [120, 500, 250], [500, 2700, 1200], [2700, 10000, 8000]]; // min, max, partenza (Hz)
const inizio = TAGLI.map(([a, b, f]) => (100 * Math.log(f / a)) / Math.log(b / a));

// GAIN: la curva della CELLA EQ disegnata (preamp/pcb/cella-eq/valori.py), scelta di Filippo del 24/12/2026: si ascolta quello che si avra' in mano.
// Pot lineare 10k fra massa e DQ, cursore su RG, trimmer CENTRO a x; ritorna il guadagno della banda a risonanza. t = corsa 0..1
const RG = [1330, 1330, 1330, 1870, 2670], K = 1e4 * 30.1 / 40.2;
const guadagno = (t, rg, x) => { const a = 1e4 * t * (1 - t), r = 4700 + 1e4 * x * (1 - x); return Math.abs(1 + K * ((t + a * x / r) / (1 + a * (1 / rg + 1 / r)) / rg - 1 / 7500)); };
export const CELLA = RG.map((rg) => { let lo = 0, hi = 1; const f = (x) => { const a = 2500, r = 4700 + 1e4 * x * (1 - x); return (0.5 + a * x / r) / (1 + a * (1 / rg + 1 / r)) / rg - 1 / 7500; };
  for (let k = 0; k < 60; k++) { const m = (lo + hi) / 2; if (f(m) < 0) lo = m; else hi = m; } return [rg, lo]; });
const GUADAGNO = `const K_CELLA = ${K};\nconst guadagnoCella = ${guadagno.toString().replace(/\bK\b/g, "K_CELLA")};\n`;

export function motore(curvaScheda = true) {
  let s = readFileSync(new URL("../../web/dsp/mc-5way-s-l.js", import.meta.url), "utf8");
  const cambia = (da, a) => {
    if (s.split(da).length !== 2) throw new Error(`atteso una volta sola nel motore: ${da}`);
    s = s.replace(da, () => a);
  };
  TAGLI.forEach(([a, b, f], i) => {
    const k = i + 1;
    cambia(`gx${i} = tan(pi * ${f.toFixed(1)} / sr4);`, `gx${i} = tan(pi * ${a} * pow(${b / a}, s_t_${k} / 100) / sr4);`);
    cambia(i ? `s_t_${i} = t_${i} + t10 * (s_t_${i} - t_${i});` : "s_nastro = nastro + t10 * (s_nastro - nastro);",
      (i ? `s_t_${i} = t_${i} + t10 * (s_t_${i} - t_${i});` : "s_nastro = nastro + t10 * (s_nastro - nastro);") +
      `\n\t\t\ts_t_${k} = t_${k} + t10 * (s_t_${k} - t_${k});`);
  });
  cambia('"gmed":{"def":0,', `${inizio.map((v, i) => `"t_${i + 1}":{"def":${v},"min":0,"max":100}`).join(",")},"gmed":{"def":2,`);
  cambia('"s_nastro":0}', `"s_nastro":0,${inizio.map((v, i) => `"s_t_${i + 1}":${v}`).join(",")}}`);
  cambia("nastro, gmed } = this.P", "nastro, gmed, t_1, t_2, t_3, t_4 } = this.P");
  cambia("s_growl, s_nastro } = this.H", "s_growl, s_nastro, s_t_1, s_t_2, s_t_3, s_t_4 } = this.H");
  cambia("s_growl, s_nastro });", "s_growl, s_nastro, s_t_1, s_t_2, s_t_3, s_t_4 });");
  // livello delle bande PRIMA dei kill, per i LED: si legge a ogni campione, nel primo dei quattro passi
  ["v0", "v1", "v2", "v3", "p4"].forEach((v, i) => {
    const da = `zv = ${v};`, n = s.indexOf(da);
    if (n < 0) throw new Error("banda non trovata nel motore: " + v);
    s = s.slice(0, n) + `${da} if (abs(zv) > this.bande[${i}]) this.bande[${i}] = abs(zv);` + s.slice(n + da.length);
  });
  if (curvaScheda) {
    let i = 0; s = s.replace(/gl = \(th >= 0\.5\).*?;/g, () => { const [rg, x] = CELLA[i++]; return `gl = guadagnoCella(th, ${rg}, ${x});`; });
    if (i !== 5) throw new Error("curva del GAIN trovata " + i + " volte nel motore, attese 5");
    s = GUADAGNO + s;
  }
  cambia("\tprocess(iL, iR, uscite, n) {", "\tbande = [0, 0, 0, 0, 0];\n\tprocess(iL, iR, uscite, n) {");
  return s + readFileSync(new URL("lettore.js", import.meta.url), "utf8");
}

// il frontale e' quello di preamp/pannello/pannello.svg, senza fori e quote: se cambia il pannello, si rilancia questo file
export function pannello() {
  const s = readFileSync(new URL("../pannello/pannello.svg", import.meta.url), "utf8");
  const g = ["FONDO", "FORI_RACK", "COMANDI", "SCRITTE"].map((n) => {
    const r = new RegExp(`<g id="${n}">\\n[\\s\\S]*?\\n</g>\\n(?=<g id="|</svg>)`).exec(s);
    if (!r) throw new Error("livello mancante nel pannello: " + n);
    return r[0];
  });
  return `<svg id="pannello" viewBox="0 0 482.6 132.5" role="group" aria-label="Pannello del preamp">\n${g.join("")}<g id="VALORI"></g></svg>`;
}

// il riddim di prova e' quello del banco (web/app.js)
function riddim() {
  const s = readFileSync(new URL("../../web/app.js", import.meta.url), "utf8");
  const r = /\n(function riddim\(fs\) \{[\s\S]*?\n\})\n/.exec(s);
  if (!r) throw new Error("riddim non trovato in web/app.js");
  return r[1];
}

if (process.argv[1] === new URL(import.meta.url).pathname) {
  const m = readFileSync(new URL("modello.html", import.meta.url), "utf8");
  writeFileSync(new URL("index.html", import.meta.url),
    m.replace("/*MOTORE*/", () => motore()).replace("<!--PANNELLO-->", () => pannello()).replace("/*RIDDIM*/", () => riddim()).replace("/*TAGLI*/", () => JSON.stringify(TAGLI)).replace("/*GUADAGNO*/", () => GUADAGNO + "const CELLA=" + JSON.stringify(CELLA) + ";"));
  console.log("preamp/prova/index.html scritto");
}
