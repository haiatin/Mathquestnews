#!/usr/bin/env python3
"""Pose les vrais sons sur l'image, mot par mot -> audio/fond.wav (musique + ambiances, baissées sous la voix) et audio/effets.wav (effets)."""
import pathlib, subprocess, sys
import numpy as np
from scipy.io import wavfile
HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts"))
from engine import Doc  # noqa: E402
doc = Doc(HERE); L, E, W, SR = doc.L, doc.E, doc.W, 48000; N = int(doc.duration * SR); hit = L(50) - 0.05
CHOIX = dict(classe=1, coeur=2, deception=1, explosion=2, fete=2, flashs=2, frappe=2, grave=1, jongle=1, match=2, mer=2, montee=1, nuit=2, quartier=1, sifflet=1, sifflet_final=2, souffle=1, stylo=2, tension=1, vent=1)
cache = {}


def lit(n):
    if n not in cache:
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE / f"audio/sons/{n}_{CHOIX[n]}.mp3"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
        e = np.sqrt((x[:len(x) // 2400 * 2400] ** 2).mean(1).reshape(-1, 2400).mean(1)); cache[n] = x / np.sqrt((e[e > e.max() * .15] ** 2).mean())      # niveau 1 = son bien présent
    return cache[n]


def pose(piste, n, a, b, db, fi=.4, fo=.6, saut=0.0):
    """n joué de a à b (en boucle fondue s'il est trop court), au niveau db ; saut = début dans le fichier."""
    x = lit(n)[int(saut * SR):]; d = int((b - a) * SR); y = np.zeros((d, 2), np.float32); k = 0; r = int(1.2 * SR)
    fin = len(x) if len(x) >= d else int(len(x) * .82)          # la fin des sons s'éteint : on boucle avant
    while k < d:
        z = x[:min(fin, d - k)].copy()
        if fin < len(x) or k:
            f = min(r, len(z) // 2)
            if k: z[:f] *= np.sqrt(np.linspace(0, 1, f))[:, None]
            if k + len(z) < d: z[-f:] *= np.sqrt(np.linspace(1, 0, f))[:, None]
        y[k:k + len(z)] += z; k += len(z) - (r if k + len(z) < d else 0)
    s = np.arange(d) / SR; y *= (np.clip(s / max(fi, 1e-3), 0, 1) * np.clip((d / SR - s) / max(fo, 1e-3), 0, 1))[:, None]
    i = max(0, int(a * SR)); y = y[max(0, -int(a * SR)):][:N - i]; piste[i:i + len(y)] += y * 10 ** (db / 20)


A, X = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32); q = L(103)
# --- l'accroche : stade, coeur, montée… puis le silence, et la question
pose(A, "tension", 0, q - .2, -20, .02, .08, 2.6); pose(A, "coeur", .4, q - .15, -19, .3, .05); pose(X, "montee", q - 3.75, q - .1, -19, .1, .04); pose(X, "grave", 0, 3.6, -17, 0, 1.5); pose(X, "grave", E(103) + .02, E(103) + 3.4, -17, 0, 1.6)
# --- Celia, l'enfance
pose(A, "vent", L(3) - .4, L(4) - .2, -27, 1.0, .8); pose(A, "quartier", L(4) - .6, L(6) - .4, -21, .8, .8); pose(A, "classe", L(8) - .3, L(9) - .2, -24); pose(A, "quartier", L(9) - .4, W(15, "elle meurt") - .7, -23, .6, .5, 6)
pose(A, "vent", W(15, "elle meurt") - .8, L(17) - .6, -20, 1.2, 1.2); pose(A, "jongle", L(17) - .5, L(18) - .2, -19, .3, .7); pose(A, "nuit", L(19) - .3, L(20) - .2, -26); pose(A, "mer", W(20, "père") - .7, L(21) - .2, -19, .5, .6); pose(X, "stylo", L(21) + .9, L(21) + 4.4, -31, .2, .5)
# --- Barcelone
pose(A, "match", L(22) - .3, L(28) - .5, -22, .8, 1.6); pose(A, "explosion", W(23, "Premier but") - .15, L(24) + .8, -19, .05, 1.2); pose(A, "explosion", W(26, "buts") - .1, L(27) - .1, -21, .3, 1.2, 1)
# --- l'Argentine, les finales perdues
pose(X, "sifflet", W(29, "Carton") - .45, W(29, "Carton") + .35, -25, .01, .3); pose(A, "deception", W(31, "marque") + .1, L(32) + .6, -20, .1, 1.5); pose(A, "deception", W(33, "Perdue") - .1, L(34) - .1, -21, .1, 1.2); pose(A, "tension", L(34) - .1, W(34, "rate") + .1, -23, .5, .1, 3)
pose(A, "deception", W(34, "rate") + .05, L(35) - .1, -17, .03, 1.2); pose(X, "grave", W(35, "fini") - .05, W(35, "fini") + 3.5, -20, 0, 1.5); pose(A, "fete", W(36, "il revient") - .1, L(37) - .1, -23, .3, 1.2)
pose(A, "match", L(37) - .2, L(38), -24); pose(X, "sifflet_final", L(38) - .25, L(38) + 3.2, -28, .02, .6); pose(A, "fete", W(38, "tombe"), L(39) - .3, -20, .5, 1.0)
pose(A, "flashs", L(40) - .3, L(41) - .7, -26, .5, .8); pose(A, "match", L(42) - .4, L(43) - .6, -26, .5, 1.0)
# --- le Qatar : le penalty du début, enfin tiré
pose(A, "match", L(43) - .3, L(47) - .5, -24, .8, .6); pose(A, "deception", W(44, "défaite") - .1, L(45) + .6, -20, .1, 1.4); pose(A, "tension", L(47) - .6, hit - .25, -19, .8, .08); pose(A, "coeur", L(48) - .5, hit - .2, -15, 1.0, .05)
pose(X, "montee", hit - 3.85, hit - .22, -19, .1, .04); pose(X, "frappe", hit - .1, hit + .85, -11, .005, .2, 1.0); pose(A, "explosion", hit + .42, hit + 9.5, -11.5, .04, 3.0); pose(A, "fete", hit + 3.5, L(51) + 1.4, -17, 2.0, 1.6)
# --- Miami
pose(A, "tension", L(53) - .2, W(53, "But") - .1, -24, .4, .05, 3); pose(A, "explosion", W(53, "But") - .05, L(54) + 1.2, -15, .03, 1.8); pose(A, "fete", L(54) + .6, L(55) - .2, -22, .8, 1.0)
# --- 2026, la lettre, le père, les adieux
pose(A, "match", L(56) - .3, L(58) - .1, -24, .8, .6); pose(A, "deception", W(58, "gagne") - .1, L(59) + .6, -20, .1, 1.5); pose(X, "stylo", L(60) + .4, L(60) + 3.8, -30, .2, .5); pose(A, "mer", L(61) - .5, L(62) - .5, -20, .8, 1.0)
pose(X, "stylo", W(62, "Je me") - .1, W(62, "Je me") + 3.6, -33, .1, .5); pose(A, "fete", L(63) - .4, L(64) - .1, -22, .8, 1.2); pose(A, "coeur", L(64), L(65) - .8, -23, .6, .6)
# --- aujourd'hui
pose(A, "nuit", L(65) - .4, L(67) - .1, -23, .8, .6); pose(A, "quartier", L(67) - .3, L(68) - .3, -20, .6, .8); pose(A, "nuit", L(71) - .7, doc.duration, -21, .8, 1.5); pose(X, "grave", E(71) + .5, doc.duration, -15, 0, 1.0)

# --- les ambiances s'effacent quand la voix parle, et reviennent dans les silences
from scipy.ndimage import uniform_filter1d  # noqa: E402
v = np.zeros(N, np.float32)
for s in doc.timing["segments"]: v[max(0, int((s["start"] - .15) * SR)):int((s["end"] + .05) * SR)] = 1
A *= 10 ** (-5.0 * uniform_filter1d(v, int(.35 * SR)) / 20)[:, None]
lire = lambda f: (lambda r, d: (d.astype(np.float32) / (np.iinfo(d.dtype).max if d.dtype.kind == "i" else 1)))(*wavfile.read(HERE / "audio" / f))
mus, sfx = lire("musique.wav"), lire("sfx.wav"); mus = mus if mus.ndim == 2 else np.stack([mus] * 2, 1); sfx = sfx if sfx.ndim == 2 else np.stack([sfx] * 2, 1)
M, F = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32); M[:len(mus[:N])] = mus[:N]; F[:len(sfx[:N])] = sfx[:N]
wavfile.write(HERE / "audio/fond.wav", SR, np.tanh(M + A)); wavfile.write(HERE / "audio/effets.wav", SR, np.tanh(F * .8 + X * 2.2))
print("ambiances %.1f dB, effets %.1f dB, musique %.1f dB" % tuple(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9) for v in (A, X, M)))
