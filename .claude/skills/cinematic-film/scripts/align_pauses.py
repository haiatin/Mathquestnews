#!/usr/bin/env python3
"""Pin word times to the pauses that are really in the recording.

  python3 align_pauses.py --project my-film            # after build_narration.py; adds "knots" to audio/timing.json

The engine times a word by its letter share of the line, which spreads pauses evenly and can be half a
second out. This finds the silences inside each line, matches them to the word gaps that explain them
best (punctuation first) and stores knots [letters before / letters, pause start, pause end]. Doc.W and
the captions then interpolate between knots. Run it again after every build_narration.py.
"""
import argparse
import itertools
import json
import pathlib
import subprocess

import numpy as np

SR = 16000


def letters(s):
    return sum(ch.isalpha() for ch in s)


def pauses(env, ref, t0, t1, drop=27, shortest=0.10):
    a, b = int(t0 * 100), int(t1 * 100)
    quiet = list(env[a:b] < ref - drop) + [False]
    out, st = [], None
    for k, v in enumerate(quiet):
        if v and st is None:
            st = k
        if not v and st is not None:
            out.append([(a + st) / 100, (a + k) / 100]); st = None
    merged = []
    for p in out:                                       # a breath splits one pause in two
        if merged and p[0] - merged[-1][1] <= 0.03:
            merged[-1][1] = p[1]
        else:
            merged.append(p)
    return [p for p in merged if p[1] - p[0] >= shortest and p[0] > t0 + 0.12 and p[1] < t1 - 0.12]


def match(seg, ps):
    vo, t0, t1 = seg["vo"], seg["start"], seg["end"]
    gaps = [(letters(vo[:i]), vo[i - 1] in ",.;:!?") for i, ch in enumerate(vo) if ch == " " and letters(vo[:i])]
    total = letters(vo)
    best = (1e9, ())
    for n in range(min(len(ps), len(gaps)) + 1):
        for pi in itertools.combinations(range(len(ps)), n):
            used = [ps[k] for k in pi]
            rate = total / (t1 - t0 - sum(b - a for a, b in used))
            skipped = sum(0.12 + 1.6 * max(0, b - a - 0.12) for k, (a, b) in enumerate(ps) if k not in pi)
            for gi in itertools.combinations(range(len(gaps)), n):
                cost, prev_l, prev_t = skipped, 0, t0
                for (a, b), g in zip(used, (gaps[k] for k in gi)):
                    cost += abs((a - prev_t) - (g[0] - prev_l) / rate) + (0.0 if g[1] else 0.22)
                    prev_l, prev_t = g[0], b
                cost += abs((t1 - prev_t) - (total - prev_l) / rate)
                if cost < best[0]:
                    best = (cost, [(gaps[k][0] / total, *p) for k, p in zip(gi, used)])
    return [[round(f, 5), a, b] for f, a, b in best[1]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    proj = pathlib.Path(ap.parse_args().project)
    path = proj / "audio" / "timing.json"
    T = json.loads(path.read_text())
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(proj / "audio" / "narration.m4a"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    env = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(320) / 320, "same")[::SR // 100]) + 1e-6)
    ref = np.percentile(env, 90)
    for i, seg in enumerate(T["segments"], 1):
        seg["knots"] = match(seg, pauses(env, ref, seg["start"], seg["end"]))
        out, n = "", letters(seg["vo"])
        cuts = {round(f * n) for f, _, _ in seg["knots"]}
        for w in seg["vo"].split():
            out += w + (" || " if letters(out + w) in cuts else " ")
        print(f"{i:3d} {out}")
    path.write_text(json.dumps(T, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
