"""Aggiunge la serigrafia di comune.scritte a una scheda gia' sbrogliata, senza toccare pezzi ne' piste; poi DRC.
Uso: <python di KiCad> preamp/pcb/solo_scritte.py alim led   (una volta sola: se le scritte ci sono, si ferma)"""
import importlib.util, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import pcbnew
from comune import scritte
male = 0
for n in sys.argv[1:]:
    s = importlib.util.spec_from_file_location("sch_" + n, "%s/%s/%s.py" % (H, n, n)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); d = m.d
    pcb = os.path.join(H, n, n + ".kicad_pcb"); b = pcbnew.LoadBoard(pcb)
    if any(getattr(x, "GetText", str)().startswith("AEROL ") for x in b.GetDrawings()): print(n, "scritte gia' presenti"); continue
    pro = open(pcb[:-3] + "pro").read(); scritte(d, b); b.Save(pcb); open(pcb[:-3] + "pro", "w").write(pro)     # Save riscrive il .kicad_pro: si rimette com'era
    drc = {"%s/%s/%s" % k: v for k, v in d.drc(pcb).items()}; err = [k for k in drc if "/error/" in k]; male += len(err)
    rp = os.path.join(H, n, "out", "riepilogo.json"); r = json.load(open(rp)); r["drc"] = drc; r["esito"] = "NON PASSA" if err else "PASSA"; r["errori"] = err
    json.dump(r, open(rp, "w"), indent=1, ensure_ascii=False); print(n, r["esito"], drc)
sys.exit(male > 0)
