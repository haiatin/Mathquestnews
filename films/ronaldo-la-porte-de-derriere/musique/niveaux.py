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


def poser(m, fi, fo):
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE / f"musique/m{m}.mp3"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    a, b, _ = MORCEAUX[m]; k = int(a * SR); n = min(len(y), N - k, int((b - a) * SR)); y = y[:n]; s = np.arange(n) / SR
    y *= (np.clip(s / max(fi, 1e-3), 0, 1) * np.clip((n / SR - s) / max(fo, 1e-3), 0, 1))[:, None]; x[k:k + n] += y


for m, fi, fo in ((1, .02, 1.2), (2, .8, 1.0), (3, .8, 1.2), (4, .8, .9), (5, .8, 1.2), (6, .9, .3)): poser(m, fi, fo)
titre = E(6) + .5; ferme = W(28, "ferme") + .05
# niveau visé (dB) : présent aux respirations et aux grands moments, presque rien sous les phrases les plus dures
g = [(0, -17), (L(1), -21), (L(2), -20), (L(3), -20), (L(4), -18), (L(5), -19), (L(6), -18), (W(6, "Et maintenant"), -20), (E(6), -20), (titre, -11.5), (titre + 1.6, -13), (L(7), -18), (L(8), -20), (L(9), -19), (L(10), -20), (L(12), -20), (W(12, "Tout seul"), -23), (E(12) + .4, -18),
     (L(13), -19), (L(14), -20), (E(14), -17), (E(14) + .7, -14), (L(15), -18), (L(16), -20), (E(16) + .2, -17), (L(17), -22), (L(18), -21), (E(18) + .4, -17), (L(19), -21), (L(21), -22), (L(22), -19), (E(22) + .5, -15), (L(23), -20), (L(24), -19), (L(25) - .2, -25), (L(25) + .2, -30), (E(25) + .1, -38), (E(25) + 1.1, -36),
     (L(26) + .3, -19), (L(27), -19), (E(27) + .3, -16), (L(28), -19), (ferme - .1, -20), (ferme + .15, -40), (W(28, "Il perd"), -32), (W(28, "Edna") - .2, -26), (E(28) + .3, -18), (L(29), -18), (L(30), -20), (L(31), -18), (W(31, "Il sort"), -18), (E(31) + .2, -15), (L(32), -18), (L(33), -16.5), (E(33) + .3, -14), (L(34), -17), (L(35), -17), (E(35), -14), (E(35) + .6, -13),
     (L(36), -19), (L(37), -18), (W(37, "Cristiano"), -20), (E(37) + .4, -17), (L(38), -22), (L(39) - .6, -28), (L(39) - .1, -40), (W(39, "Il avait cinquante"), -32), (W(39, "Il avait fait"), -22), (L(40), -22), (W(40, "Demain"), -20), (E(40) + .3, -17), (L(41), -19), (E(41) + .2, -14), (L(42), -16), (L(43), -16), (L(44), -17), (E(44) + .3, -14.5), (L(45), -16), (E(45) + .2, -15), (L(46) + .2, -22),
     (E(46) + .4, -18), (L(47), -19), (L(48), -20), (W(48, "choc") - .1, -20), (W(48, "choc") + .1, -30), (L(49), -22), (L(50), -21), (E(50) + .4, -16), (L(51), -21), (L(52), -19), (L(53), -18), (W(53, "marque") - .15, -13), (W(53, "marque") + .5, -15), (E(53) + .4, -11.5), (E(53) + 1.0, -12.5), (L(54), -19), (E(54) + .4, -16), (L(55), -21), (L(56), -21), (E(56) + .4, -16), (L(57), -19), (E(57) + .5, -15),
     (L(58), -20), (E(58) + .4, -17), (L(59), -20), (E(59) + .4, -18), (L(60), -24), (W(60, "Il garde"), -25), (W(60, "Je leur"), -28), (E(60) + .5, -22), (L(61), -20), (L(62), -19), (L(63), -17.5), (E(63) + .2, -15), (L(64), -19), (L(65), -20), (W(65, "Il claque") - .1, -20), (W(65, "Il claque") + .2, -34), (W(65, "Puis il") + .2, -22), (L(66), -20), (W(66, "Le jour"), -18), (E(66) + .5, -17),
     (E(66) + 1.0, -28), (L(67), -26), (E(67) + .3, -19), (L(68), -21), (L(70), -21), (L(71), -20), (L(72), -21), (W(72, "Maintenant"), -20), (L(73), -24), (E(73) + .3, -26), (L(74), -24), (W(74, "Et il la") - .25, -13), (W(74, "Et il la") + .5, -15), (E(74), -13), (E(74) + .9, -12), (L(75), -19), (L(76), -18), (E(76) + .3, -16), (L(77), -19), (L(78), -20), (E(78) + .4, -17), (L(79), -21), (E(79), -15), (E(79) + .5, -11), (END, -11)]
assert all(a[0] < b[0] for a, b in zip(g, g[1:])), [(a, b) for a, b in zip(g, g[1:]) if a[0] >= b[0]]
power = uniform_filter1d((x ** 2).mean(1), int(3 * SR)); gain = np.clip(np.interp(t, *zip(*g)) - 10 * np.log10(power + 1e-9), -30, 8)
y = np.tanh(x * 10 ** (uniform_filter1d(gain, int(.22 * SR)) / 20)[:, None]) * np.clip((END - t) / 1.2, 0, 1)[:, None] * .97
wavfile.write(HERE / "audio/musique.wav", SR, y.astype(np.float32)); print(f"musique : {END:.1f} s")
