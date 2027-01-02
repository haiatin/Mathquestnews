#!/usr/bin/env python3
"""La voix des trois verticales : une prise V1..V3 chacune -> phrases placées une à une dans courts/<n>/audio/ (mêmes outils que le film)."""
import json, pathlib, shutil, subprocess, sys
from texte import APPEL, COURTS, dit
H = pathlib.Path(__file__).resolve().parent; S = H.parents[1] / ".claude/skills/cinematic-film/scripts"
SILENCE = {101: .4, 105: .5, 106: .5, 107: .45, 109: .5, 110: .45, 111: .6, 201: .45, 204: .5, 205: .5, 206: .7, 207: .5, 208: .6, 210: .6, 301: .45, 302: .5, 304: .5, 306: .5, 308: .5, 309: .4, 310: .6, 311: .5}      # après certaines phrases (s)



def caler(seg, ps):
    """Même coût que match() d'align_pauses, mais calculé de proche en proche : l'original essaie toutes les combinaisons, et ne finit pas sur une phrase longue avec beaucoup de pauses."""
    from align_pauses import letters
    vo, t0, t1 = seg["vo"], seg["start"], seg["end"]; total = letters(vo); G = [(letters(vo[:i]), vo[i - 1] in ",.;:!?") for i, c in enumerate(vo) if c == " " and letters(vo[:i])]
    FORT = [vo[i - 1] in ".;!?" and vo[i + 1:i + 2] not in "»:?!" for i, c in enumerate(vo) if c == " " and letters(vo[:i])]; oublis = lambda a, b: .3 * sum(FORT[a:b])      # une fin de phrase s'entend presque toujours
    rate = total / (t1 - t0 - sum(b - a for a, b in ps)); etats = {(-1, 0, t0): (0., [])}      # (dernier espace utilisé, lettres dites, instant) -> coût, repères
    for a, b in ps:
        suite = {k: (c + .12 + 1.6 * max(0, b - a - .12), r) for k, (c, r) in etats.items()}      # pause ignorée
        for (g0, l, t), (c, r) in etats.items():
            for g in range(g0 + 1, len(G)):
                n, ponctue = G[g]; k = (g, n, b); cout = c + abs((a - t) - (n - l) / rate) + (0. if ponctue else .45) + oublis(g0 + 1, g)
                if cout < suite.get(k, (1e9,))[0]: suite[k] = (cout, r + [[round(n / total, 5), a, b]])
        etats = suite
    return min((c + abs((t1 - t) - (total - l) / rate) + oublis(g + 1, len(G)), r) for (g, l, t), (c, r) in etats.items())[1]


for n, (_, lignes) in enumerate(COURTS, 1):
    D = H / f"courts/{n}"; (D / "audio/takes").mkdir(parents=True, exist_ok=True); shutil.copy(H / f"audio/takes/V{n}.wav", D / "audio/takes/T01.wav"); shutil.copy(H.parents[1] / "chaine/voix/appel.wav", D / "audio/takes/T02.wav")      # l'appel : la même phrase dans toutes les verticales
    L = [{"id": 100 * n + k, "text": t, "spoken": dit(t), "hero": "", "typed": "", **({"gap_after": SILENCE[100 * n + k]} if 100 * n + k in SILENCE else {})} for k, t in enumerate(lignes, 1)]; L[-1]["gap_after"] = .4
    (D / "script.json").write_text(json.dumps({"title": f"verticale {n}", "takes": [{"take": "T01", "lines": L}, {"take": "T02", "lines": [{"id": 100 * n + len(lignes) + 1, "text": APPEL, "spoken": APPEL, "hero": "", "typed": ""}]}]}, ensure_ascii=False, indent=1))
    for o, *a in (("split_takes.py", "--gap", ".2"), ("build_narration.py", "--lead", ".12", "--tail", "1.5")):
        r = subprocess.run([sys.executable, str(S / o), "--project", str(D), *a], capture_output=True, text=True); print("\n".join((r.stdout + r.stderr).strip().splitlines()[-4:]))
    sys.path.insert(0, str(S)); import align_pauses; align_pauses.match = caler; sys.argv = ["align_pauses.py", "--project", str(D)]; align_pauses.main()
