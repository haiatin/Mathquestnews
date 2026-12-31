#!/usr/bin/env python3
"""Assemble la musique et règle son volume sur la voix : musique/m1..m4.mp3 + explosion.mp3 -> audio/musique.wav."""
import pathlib, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts")); sys.path.insert(0, str(HERE / "musique"))
from composer import MORCEAUX, doc  # noqa: E402
SR, L, E, END = 48000, doc.L, doc.E, doc.duration


def load(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE / "musique" / name), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(raw.stdout, np.float32).reshape(-1, 2)


N = int(END * SR); t = np.arange(N) / SR; x = np.zeros((N, 2), np.float32)


def poser(y, t0, fi, fo, dur=None):
    y = y[:int((dur or 1e9) * SR)].copy(); k = int(t0 * SR); n = min(len(y), N - k); y = y[:n]; s = np.arange(n) / SR
    y *= (np.clip(s / max(fi, 1e-3), 0, 1) * np.clip((n / SR - s) / max(fo, 1e-3), 0, 1))[:, None]; x[k:k + n] += y


hit = L(50) - 0.05
d1, d2 = L(1) - 0.3, L(6) - 22.03                       # décalages dus à l'accroche (avant et après « deux mots »)
m1, m2 = load("m1.mp3"), load("m2.mp3"); c = int(21.0 * SR); fin2 = int((hit - L(36) + 0.2) * SR); acc = L(103) - 0.18
poser(m2[fin2 - int(acc * SR):fin2], 0, 0.02, 0.05)      # l'accroche monte avec la même musique que le penalty, puis silence
poser(m1, d1, 0.4, 1.2, 21.0 + d2 - d1 + 0.6); poser(m1[c:], 21.0 + d2 - 0.6, 1.2, 1.5); poser(m2, L(36) - 0.2, 0.6, 0.12, hit - L(36) + 0.2)
poser(load("explosion.mp3"), hit, 0.0, 2.0, 7.0); poser(load("m3.mp3"), hit + 5.0, 2.0, 2.0, L(56) - hit - 4.0); poser(load("m4.mp3"), L(56) - 0.5, 1.2, 1.0)
# niveau visé (dB) : présent aux respirations et aux grands moments, discret sous les phrases les plus intimes
g = [(0, -17), (L(102), -18), (L(103) - .3, -15.5), (L(1) - .1, -20), (L(3), -18), (L(4), -20), (E(5), -18), (L(104), -19), (E(104) + .4, -17), (L(6) + .5, -20), (L(15), -23), (L(17), -20), (L(22), -19), (L(27), -18), (L(28), -21), (L(34), -20), (L(35) - .3, -24), (L(36), -21), (L(38), -18), (L(39), -21), (L(43), -20),
     (L(47), -19), (L(49), -18), (hit - .3, -16), (hit, -13.5), (E(50), -13.5), (E(50) + .4, -10.5), (L(51) - .3, -11), (L(51) + .5, -19), (L(56), -20), (L(58), -22), (L(61), -24), (L(62), -22), (L(63), -20), (L(65), -21), (L(68), -19), (L(70), -20), (E(71), -16), (E(71) + 1, -13), (END, -13)]
power = uniform_filter1d((x ** 2).mean(1), int(3 * SR))
gain = np.clip(np.interp(t, *zip(*g)) - 10 * np.log10(power + 1e-9), -14, 8)
gain = uniform_filter1d(gain, int(0.25 * SR)) + np.interp(t, [hit + .25, hit + .55, E(50) - .1, E(50) + .4], [0, -4, -4, 0])      # la voix passe au-dessus de l'explosion
y = np.tanh(x * 10 ** (gain / 20)[:, None]) * np.clip((END - t) / 1.6, 0, 1)[:, None] * 0.97
wavfile.write(HERE / "audio" / "musique.wav", SR, y.astype(np.float32))
print(f"musique : {END:.1f} s, victoire à {hit:.2f} s")
