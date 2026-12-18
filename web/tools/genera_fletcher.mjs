// Scrive web/fletcher/index.html: la FLETCHER da sola, suonata con la tastiera, in un file unico.
// Il motore si copia da web/strumenti.js (classe Lickshot): non si ritocca a mano.
// Uso: node web/tools/genera_fletcher.mjs   poi si ripubblica la pagina.
import { readFileSync, writeFileSync } from "node:fs";
const qui = new URL("..", import.meta.url);
const s = readFileSync(new URL("strumenti.js", qui), "utf8");
const a = s.indexOf("// LICKSHOT (dec. 179-189)"), b = s.indexOf("export const STRUMENTI");
if (a < 0 || b < a) throw new Error("blocco LICKSHOT non trovato in strumenti.js");
const motore = s.slice(a, b).replace("export class", "class").trim() + `

// la macchina al jack: accensione, e volt portati nella scala della scheda audio (3,33 V = fondo scala)
class Banco {
  constructor(fs) { this.fs = fs; this.l = new Lickshot(fs); this.on = 1; this.g = 1; this.k = 1 - Math.exp(-1 / (0.005 * fs)); }
  msg({ k, v }) { if (k === "acceso") this.on = v ? 1 : 0; else this.l.set(k, v); }
  led() { const x = this.on ? this.l.led : 0; this.l.led = 0; return x; }
  rendi(out) {
    if (!this.on && this.g < 1e-4) { // spenta: l'eco si svuota
      if (!this.vuota) { const p = this.l.p; this.l = new Lickshot(this.fs); this.l.p = p; this.vuota = true; }
      out.fill(0); return;
    }
    this.vuota = false;
    this.l.process(out, out.length);
    for (let i = 0; i < out.length; i++) { this.g += (this.on - this.g) * this.k; out[i] = Math.max(-1, Math.min(1, out[i] * 0.3 * this.g)); }
  }
}`;
const m = readFileSync(new URL("fletcher/modello.html", qui), "utf8");
writeFileSync(new URL("fletcher/index.html", qui), m.replace("/*MOTORE*/", () => motore));
console.log("web/fletcher/index.html scritto");
