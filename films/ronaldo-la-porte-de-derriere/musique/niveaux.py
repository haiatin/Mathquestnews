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


COUP1, TITRE = 29.63, E(4) + .49      # dans m1.mp3, le grand coup de tambour tombe à 29,63 s : on raccourcit le début pour le poser sur le titre
poser(1, .02, .7, 0, L(4) - .1); poser(1, .7, 1.2, L(4) - .8, None, COUP1 - TITRE + L(4) - .8)
for m, fi, fo in ((2, .8, 1.0), (3, .8, 1.2), (4, .8, .9), (5, .8, 1.2)): poser(m, fi, fo)
poser(6, .9, 1.4, None, L(78) + .3); poser(4, .5, .1, L(78) - .7, END)                                # l'appel final : le thème le plus joyeux du film
titre = TITRE; ferme = W(26, "ferme") + .05
# niveau visé (dB) : présent aux respirations et aux grands moments, presque rien sous les phrases les plus dures
g = [(0, -17), (L(1), -19), (W(1, "Il s'app") - .2, -17.5), (E(1) + .2, -16), (L(2), -19), (W(2, "Le soir"), -21), (L(3), -19), (E(3) + .2, -17), (L(4), -18), (W(4, "Et cette"), -20), (E(4), -20), (titre, -11.5), (titre + 1.6, -13), (L(5), -18), (L(6), -20), (L(7), -19), (L(8), -20), (L(10), -20), (W(10, "Tout seul"), -23), (E(10) + .4, -18),
     (L(11), -19), (L(12), -20), (E(12), -17), (E(12) + .7, -14), (L(13), -18), (L(14), -20), (E(14) + .2, -17), (L(15), -22), (L(16), -21), (E(16) + .4, -17), (L(17), -21), (L(19), -22), (L(20), -19), (E(20) + .5, -15), (L(21), -20), (L(22), -19), (L(23) - .2, -25), (L(23) + .2, -30), (E(23) + .1, -38), (E(23) + 1.1, -36),
     (L(24) + .3, -19), (L(25), -19), (E(25) + .3, -16), (L(26), -19), (ferme - .1, -20), (ferme + .15, -40), (W(26, "Il perd"), -32), (W(26, "Edna") - .2, -26), (E(26) + .3, -18), (L(27), -18), (L(28), -20), (L(29), -18), (W(29, "Il sort"), -18), (E(29) + .2, -15), (L(30), -18), (L(31), -16.5), (E(31) + .3, -14), (L(32), -17), (L(33), -17), (E(33), -14), (E(33) + .6, -13),
     (L(34), -19), (L(35), -18), (W(35, "Cristiano"), -20), (E(35) + .4, -17), (L(36), -22), (L(37) - .6, -28), (L(37) - .1, -40), (W(37, "Il avait cinquante"), -32), (W(37, "Il avait fait"), -22), (L(38), -22), (W(38, "Demain"), -20), (E(38) + .3, -17), (L(39), -19), (E(39) + .2, -14), (L(40), -16), (L(41), -16), (L(42), -17), (E(42) + .3, -14.5), (L(43), -16), (E(43) + .2, -15), (L(44) + .2, -22),
     (E(44) + .4, -18), (L(45), -19), (L(46), -20), (W(46, "choc") - .1, -20), (W(46, "choc") + .1, -30), (L(47), -22), (L(48), -21), (E(48) + .4, -16), (L(49), -21), (L(50), -19), (L(51), -18), (W(51, "marque") - .15, -13), (W(51, "marque") + .5, -15), (E(51) + .4, -11.5), (E(51) + 1.0, -12.5), (L(52), -19), (E(52) + .4, -16), (L(53), -21), (L(54), -21), (E(54) + .4, -16), (L(55), -19), (E(55) + .5, -15),
     (L(56), -20), (E(56) + .4, -17), (L(57), -20), (E(57) + .4, -18), (L(58), -24), (W(58, "Il garde"), -25), (W(58, "Je leur"), -28), (E(58) + .5, -22), (L(59), -20), (L(60), -19), (L(61), -17.5), (E(61) + .2, -15), (L(62), -19), (L(63), -20), (W(63, "Il claque") - .1, -20), (W(63, "Il claque") + .2, -34), (W(63, "Puis il") + .2, -22), (L(64), -20), (W(64, "Le jour"), -18), (E(64) + .5, -17),
     (E(64) + 1.0, -28), (L(65), -26), (E(65) + .3, -19), (L(66), -21), (L(68), -21), (L(69), -20), (L(70), -21), (W(70, "Maintenant"), -20), (L(71), -24), (E(71) + .3, -26), (L(72), -24), (W(72, "Et il la") - .25, -13), (W(72, "Et il la") + .5, -15), (E(72), -13), (E(72) + .9, -12), (L(73), -19), (L(74), -18), (E(74) + .3, -16), (L(75), -19), (L(76), -20), (E(76) + .4, -17), (L(77), -21), (E(77), -16), (E(77) + .5, -13), (L(78) - .2, -15), (L(78) + .2, -17.5), (L(79), -18), (E(80), -18), (E(80) + .5, -13), (END, -12)]
assert all(a[0] < b[0] for a, b in zip(g, g[1:])), [(a, b) for a, b in zip(g, g[1:]) if a[0] >= b[0]]
power = uniform_filter1d((x ** 2).mean(1), int(3 * SR)); gain = np.clip(np.interp(t, *zip(*g)) - 10 * np.log10(power + 1e-9), -30, 8)
y = np.tanh(x * 10 ** (uniform_filter1d(gain, int(.22 * SR)) / 20)[:, None]) * np.clip((END - t) / 1.2, 0, 1)[:, None] * .97
wavfile.write(HERE / "audio/musique.wav", SR, y.astype(np.float32)); print(f"musique : {END:.1f} s")
