#!/usr/bin/env python3
"""Pose l'accroche devant la narration : narration_v1.m4a + timing_v1.json + prises -> narration.m4a + timing.json.

Tout le reste du film est décalé d'un nombre entier d'images : les parties déjà rendues restent justes.
"""
import copy, json, pathlib, subprocess, sys
import numpy as np
from scipy.io import wavfile
HERE = pathlib.Path(__file__).resolve().parent; A = HERE / "audio"; SR = 48000
sys.path.insert(0, str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts"))
from align_pauses import match, pauses  # noqa: E402
from creer_ouverture import ACCROCHE  # noqa: E402
PRISE = {101: "b", 102: "a", 103: "b", 104: "a"}


def lit(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()


def coupe(x):
    """Sans les silences du début et de la fin."""
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); k = np.where(e > e.max() * 0.02)[0]
    return x[max(0, k[0] - 240):k[-1] + 1200]


def niveau(x):
    e = np.sqrt(np.convolve(x ** 2, np.ones(4800) / 4800, "same")[::480]); return float(np.sqrt((e[e > e.max() * .2] ** 2).mean()))


old = json.loads((A / "timing_v1.json").read_text()); S = {s["id"]: s for s in old["segments"]}; N = lit(A / "narration_v1.m4a")
cible = np.mean([niveau(N[int(S[i]["start"] * SR):int(S[i]["end"] * SR)]) for i in (1, 2, 3, 4, 5)])
C = {}
for k in ACCROCHE:
    c = coupe(lit(A / f"takes/accroche_{k}_{PRISE[k]}.mp3")); C[k] = c * cible / niveau(c)
D = {k: len(c) / SR for k, c in C.items()}; img = lambda t: round(t * 30) / 30
t = {101: 0.10}; t[102] = t[101] + D[101] + 0.45; t[103] = t[102] + D[102] + 0.55
d1 = img(t[103] + D[103] + 1.15 - S[1]["start"]); t[104] = S[5]["end"] + d1 + 0.42; d2 = img(t[104] + D[104] + 1.35 - S[6]["start"])
total = old["total_duration"] + d2; y = np.zeros(int(round(total * SR)) + SR, np.float32)


def pose(x, t0):
    f = min(480, len(x) // 4); x = x.copy(); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); k = int(round(t0 * SR)); y[k:k + len(x)] += x


for k in C: pose(C[k], t[k])
fin5 = S[5]["end"] + 0.35; deb6 = S[6]["start"] - 0.25
pose(N[:int(fin5 * SR)], d1); pose(N[int(deb6 * SR):], deb6 + d2)
y = y[:int(round(total * SR))]; wavfile.write(A / "narration.wav", SR, y)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(A / "narration.wav"), "-c:a", "aac", "-b:a", "192k", str(A / "narration.m4a")], check=True); (A / "narration.wav").unlink()


def decale(s, d):
    s = copy.deepcopy(s); s["start"] = round(s["start"] + d, 4); s["end"] = round(s["end"] + d, 4); s["knots"] = [[f, round(a + d, 4), round(b + d, 4)] for f, a, b in s["knots"]]; return s


x = y[::3]; env = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(320) / 320, "same")[::160]) + 1e-6); ref = np.percentile(env, 90)
def neuve(k):
    vo, cap = ACCROCHE[k]; s = dict(id=k, scene="T00", caption=cap or vo, vo=vo, start=round(t[k], 4), end=round(t[k] + D[k], 4), duration=round(D[k], 4)); s["knots"] = match(s, pauses(env, ref, s["start"], s["end"])); return s
seg = [neuve(101), neuve(102), neuve(103)] + [decale(S[i], d1) for i in range(1, 6)] + [neuve(104)] + [decale(s, d2) for s in old["segments"] if s["id"] > 5]
(A / "timing.json").write_text(json.dumps({**old, "total_duration": round(total, 4), "lead_in": 0.1, "decalage": round(d2, 6), "segments": seg}, indent=1, ensure_ascii=False))
print(f"accroche : {t[103] + D[103]:.1f} s · décalage {d1:.3f} puis {d2:.3f} s ({d2 * 30:.2f} images) · film {total:.2f} s")
for s in seg[:10]: print(s["id"], s["start"], s["end"], s["vo"][:60], s["knots"])
