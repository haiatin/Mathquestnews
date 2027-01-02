"""Moins d'effets artificiels : garde les mouvements qui comptent, adoucit les autres (sfx_cues.json)."""
import json, pathlib
F = pathlib.Path(__file__).resolve().parents[1] / "sfx_cues.json"; J = json.loads(F.read_text()); C = J if isinstance(J, list) else J["cues"]
D = {s["id"]: s for s in json.loads((F.parent / "audio/timing.json").read_text())["segments"]}
INTIME = [(D[i]["start"] - a, D[i]["end"] + b) for i, a, b in ((10, .5, .5), (16, .5, .5), (23, .8, 1.3), (26, .2, 1.0), (37, 1.2, .8), (38, .8, .5), (44, .5, .5), (55, .8, .5), (58, .8, .5), (65, 1.5, .5), (71, .8, .5), (77, .5, 3), (78, .3, 9))]      # pas de « souffle » ici
G = {"whoosh": .24, "impact": .5, "pop": .55, "ticks": .7, "stamp": .8, "pencil": 0}; out, last = [], -9
for c in sorted(C, key=lambda c: c["t"] if isinstance(c, dict) else c[1]):
    k, t = (c["kind"] if "kind" in c else c["type"], c["t"]) if isinstance(c, dict) else c[:2]
    if G.get(k, 1) == 0 or (k == "whoosh" and (t - last < 5.5 or any(a < t < b for a, b in INTIME))): continue
    if k == "whoosh": last = t
    if isinstance(c, dict): v = "gain" if "gain" in c else "vol"; c[v] = round(c.get(v, 1) * G.get(k, 1), 3)
    else: c[2] = round(c[2] * G.get(k, 1), 3)
    out.append(c)
F.write_text(json.dumps(out if isinstance(J, list) else {**J, "cues": out}, indent=0)); print(len(C), "effets ->", len(out))
