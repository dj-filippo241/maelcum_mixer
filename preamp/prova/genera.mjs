// Scrive preamp/prova/index.html: il preamp mono da provare con un brano, in un file unico.
// Il motore e' il lato L del 5-way del banco (web/dsp/mc-5way-s-l.js), copiato senza ritoccarlo a mano:
// cambiano solo i quattro tagli, da fissi a manopole. GROWL MEDI sta su FISSI +3 (scelta del 18/12/2026).
// Uso: node preamp/prova/genera.mjs && node preamp/prova/prova.mjs
import { readFileSync, writeFileSync } from "node:fs";

export const TAGLI = [[40, 120, 60], [120, 500, 250], [500, 2700, 1200], [2700, 10000, 8000]]; // min, max, partenza (Hz)
const inizio = TAGLI.map(([a, b, f]) => (100 * Math.log(f / a)) / Math.log(b / a));

export function motore() {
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
  return s + readFileSync(new URL("lettore.js", import.meta.url), "utf8");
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
    m.replace("/*MOTORE*/", () => motore()).replace("/*RIDDIM*/", () => riddim()).replace("/*TAGLI*/", () => JSON.stringify(TAGLI)));
  console.log("preamp/prova/index.html scritto");
}
