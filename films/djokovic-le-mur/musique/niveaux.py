#!/usr/bin/env python3
"""Assemble la musique et règle son volume sur la voix : musique/m1..m6.mp3 -> audio/musique.wav."""
import pathlib, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE / "musique"), str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts")]
from composer import MORCEAUX, doc  # noqa: E402
SR, L, E, W, END = 48000, doc.L, doc.E, doc.W, doc.duration; N = int(END * SR); t = np.arange(N) / SR; x = np.zeros((N, 2), np.float32)


def poser(m, fi, fo, debut=None, fin=None, saut=0.0):
    """Morceau m posé de debut à fin (par défaut sa place dans MORCEAUX) ; saut = seconde du fichier où l'on commence."""
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE / f"musique/m{m}.mp3"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    a, b, _ = MORCEAUX[m]; a, b = a if debut is None else debut, b if fin is None else fin; y = y[int(saut * SR):]; k = int(a * SR); n = min(len(y), N - k, int((b - a) * SR)); y = y[:n]; s = np.arange(n) / SR
    y *= (np.clip(s / max(fi, 1e-3), 0, 1) * np.clip((n / SR - s) / max(fo, 1e-3), 0, 1))[:, None]; x[k:k + n] += y


for m, fi, fo in ((1, .02, 1.2), (2, .8, 1.2), (3, .8, 1.0), (4, .8, .9), (5, .8, 1.3)): poser(m, fi, fo)
APPEL = L(83) - .65; poser(6, .9, 1.2, None, APPEL + .6); poser(3, .05, .1, APPEL, END, 53.0)      # l'appel final : le grand thème de 2011, à partir de son premier coup
noir = W(29, "raid") + .05
# niveau visé (dB) : présent aux respirations et aux grands moments, presque rien sous les phrases les plus dures
g = [(0, -18), (L(1), -22), (L(2) - .4, -19), (L(5), -18), (W(6, "C'était un mur"), -19), (E(6) + .2, -14), (L(7), -19), (L(10), -20), (L(13), -19), (L(14), -21), (L(16), -18), (L(17), -20), (L(19), -18), (L(20), -20), (L(22), -20), (E(22) + .5, -17), (L(23), -19),
     (L(24), -18), (L(25), -20), (L(27), -24), (L(28), -20), (L(29), -22), (noir - .1, -22), (noir + .15, -42), (L(30) - .3, -34), (L(30) + .6, -21), (L(31), -23), (E(31) + .5, -19), (L(32), -21), (L(33) - .2, -26), (E(33) + .5, -20), (L(34), -21), (L(36), -19), (E(36) + .4, -15),
     (L(37), -18), (L(38), -19), (L(40), -22), (L(41), -20), (L(42) - .3, -15), (L(42), -17), (E(42) + .2, -13.5), (L(43), -17), (L(44), -16.5), (E(44) + .6, -15), (L(45), -20), (L(46), -22), (L(47), -22), (L(48) - .9, -26), (L(48) - .1, -36), (E(48) + 1.0, -32), (L(49), -22),
     (L(51), -20), (L(52), -19), (W(52, "enfin") - .1, -14.5), (L(53), -17), (E(53) + .5, -13.5), (L(54), -20), (L(55), -19), (L(56), -19), (L(57) - .3, -21), (W(57, "Novak") - .1, -17), (L(58) - .4, -13), (L(58), -17), (L(59), -20), (L(60), -20), (L(61), -18), (E(61) + .4, -16),
     (L(62), -18), (E(62) + .5, -16), (L(63), -21), (L(64), -20), (L(66), -18), (L(67) - .4, -12), (L(67) + .3, -17.5), (W(67, "Il tombe"), -18), (E(67) + .3, -13), (L(68), -21), (W(68, "Cette fois"), -18), (E(68) + .6, -15), (L(69), -21), (L(70), -18), (L(71), -21), (L(72), -17),
     (L(73), -20), (L(74), -18), (E(74) + .5, -15), (L(75), -21), (L(77), -20), (L(79), -22), (E(79) + .1, -30), (E(79) + 1.2, -24), (L(80), -21), (L(81), -17), (L(82), -18), (W(82, "Il apprenait"), -16), (E(82), -14), (E(82) + .3, -10.5), (APPEL - .1, -12), (APPEL + .1, -12), (L(83), -17), (E(83), -17), (L(84), -18.5), (E(84) + .2, -16), (L(85), -18.5), (E(85), -15), (E(85) + .5, -11), (END - 1.2, -11.5), (END, -13)]
assert all(a[0] < b[0] for a, b in zip(g, g[1:])), [(a, b) for a, b in zip(g, g[1:]) if a[0] >= b[0]]
power = uniform_filter1d((x ** 2).mean(1), int(3 * SR)); gain = np.clip(np.interp(t, *zip(*g)) - 10 * np.log10(power + 1e-9), -30, 8)
y = np.tanh(x * 10 ** (uniform_filter1d(gain, int(.22 * SR)) / 20)[:, None]) * np.clip((END - t) / 1.2, 0, 1)[:, None] * .97
wavfile.write(HERE / "audio/musique.wav", SR, y.astype(np.float32)); print(f"musique : {END:.1f} s")
