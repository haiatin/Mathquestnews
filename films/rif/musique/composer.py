#!/usr/bin/env python3
"""Musique originale du film, entièrement synthétisée (aucun échantillon, aucun droit de tiers).

  python3 films/rif/musique/composer.py        # lit audio/timing.json, écrit audio/musique.wav

Ré mineur, tempo 88 : bourdon de cordes graves, corde pincée, tambour sur cadre et basse. Les sections
suivent les lignes de la narration, le tambour se tait pour les morts et pour la reddition.
"""
import json
import pathlib

import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 48000
HERE = pathlib.Path(__file__).resolve().parents[1]
T = json.loads((HERE / "audio" / "timing.json").read_text())
SEG, DUR = T["segments"], T["total_duration"]
L = lambda i: SEG[i - 1]["start"]
E = lambda i: SEG[i - 1]["end"]
N = int(DUR * SR) + 1
rng = np.random.default_rng(1921)
dry, wet = np.zeros((N, 2)), np.zeros((N, 2))
NOTE = {n: k for k, n in enumerate("C C# D Eb E F F# G G# A Bb B".split())}
hz = lambda n: 440.0 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)


def put(x, t, gain=1.0, pan=0.0, send=0.3):
    i = int(t * SR)
    if i < 0 or i >= N:
        return
    x = x[: N - i] * gain
    st = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1)
    dry[i:i + len(x)] += st; wet[i:i + len(x)] += st * send


def strings(notes, t0, t1, gain, att=1.5, rel=1.8, bright=900, swell=0.0):
    """Section de cordes : cinq voix désaccordées par note, partiels en 1/k, vibrato lent."""
    n = int((t1 - t0 + rel) * SR); t = np.arange(n) / SR
    env = np.clip(t / att, 0, 1) ** 1.4 * np.clip((t1 - t0 + rel - t) / rel, 0, 1) ** 1.6
    env *= 1 + swell * np.clip(t / (t1 - t0), 0, 1) ** 2
    for name in notes:
        f = hz(name)
        for v in range(5):
            det = 2 ** ((v - 2) * 4.5 / 1200)
            ph = 2 * np.pi * f * det * t + 0.35 * np.sin(2 * np.pi * (4.1 + 0.25 * v) * t + v) * f / 220 + rng.uniform(0, 6)
            x = np.zeros(n)
            for k in range(1, int(min(28, 4500 / f)) + 1):
                x += np.sin(k * ph + k * v) / k / (1 + (k * f / bright) ** 2)
            put(x * env, t0, gain * 0.055, (v - 2) * 0.35, 0.55)


def pluck(name, t, gain=1.0, pan=0.0, ring=0.9965):
    """Corde pincée grave (Karplus-Strong), attaque adoucie."""
    f = hz(name); p = round(SR / f - 0.5); n = int(3.6 * SR)
    ex = np.zeros(n); ex[:p] = rng.uniform(-1, 1, p)
    ex = lfilter([0.35], [1, -0.65], ex)
    a = np.zeros(p + 2); a[0] = 1; a[p] = -ring / 2; a[p + 1] = -ring / 2
    x = lfilter([1.0], a, ex); x = sosfilt(butter(2, [70, 3800], "band", fs=SR, output="sos"), x)
    body = sosfilt(butter(2, [170, 420], "band", fs=SR, output="sos"), x)
    x = x + 0.8 * body; x /= np.abs(x).max() + 1e-9
    put(x * np.clip((n - np.arange(n)) / (0.8 * SR), 0, 1), t, gain, pan, 0.45)


def drum(t, kind="dum", gain=1.0):
    """Tambour sur cadre : peau qui chute en hauteur, et le grésillement du timbre."""
    n = int(0.9 * SR); s = np.arange(n) / SR
    f0, drop, dec = (74, 30, 6.5) if kind == "dum" else (205, 45, 20)
    ph = 2 * np.pi * np.cumsum(f0 + drop * np.exp(-s * 38)) / SR
    skin = (np.sin(ph) + 0.4 * np.sin(1.59 * ph) * np.exp(-s * 9) + 0.22 * np.sin(2.3 * ph) * np.exp(-s * 16)) * np.exp(-s * dec)
    buzz = sosfilt(butter(2, [900, 4200], "band", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-s * (17 if kind == "dum" else 26))
    x = skin + (0.10 if kind == "dum" else 0.34) * buzz
    x[:48] *= np.linspace(0, 1, 48)
    put(x, t, gain * (1.0 if kind == "dum" else 0.45), 0.0 if kind == "dum" else 0.18, 0.28)


def sub(t, gain=1.0):
    n = int(1.6 * SR); s = np.arange(n) / SR
    put(np.sin(2 * np.pi * np.cumsum(41 + 22 * np.exp(-s * 22)) / SR) * np.exp(-s * 3.2) * np.clip(s / 0.004, 0, 1), t, gain, 0, 0.1)


BEAT = 60 / 88


def groove(t0, t1, g0, g1, dense=False):
    """dum . tak . | dum dum tak . : s'arrête net à t1."""
    bar = [(0, "dum", 1), (1, "tak", .7), (2, "dum", .55), (2.5, "dum", .8), (3, "tak", 1)]
    if dense:
        bar += [(0.5, "tak", .35), (1.5, "tak", .4), (3.5, "tak", .55)]
    b = 0
    while t0 + b * 4 * BEAT < t1:
        for k, kind, v in bar:
            t = t0 + (b * 4 + k) * BEAT
            if t < t1 - 0.05:
                drum(t + rng.normal(0, 0.004), kind, v * (g0 + (g1 - g0) * (t - t0) / (t1 - t0)) * rng.uniform(.9, 1.05))
        b += 1


def ostinato(t0, t1, notes, gain):
    """Cordes graves en croches courtes."""
    k, t = 0, t0
    while t < t1 - 0.1:
        n = int(0.42 * SR); s = np.arange(n) / SR; f = hz(notes[k % len(notes)])
        x = sum(np.sin(2 * np.pi * f * h * s) / h / (1 + (h * f / 620) ** 2) for h in range(1, 16))
        put(x * np.clip(s / 0.012, 0, 1) * np.exp(-s * 8.5), t, gain * (1.0 if k % 4 == 0 else 0.68), -0.2, 0.3)
        k += 1; t += BEAT / 2


def phrase(t, notes, gain, step=BEAT):
    for k, name in enumerate(notes):
        if name:
            pluck(name, t + k * step, gain * (1 if k == 0 else .85), 0.22)


title = E(4) + 0.35
# 1-4  ouverture : bourdon, coeur grave, puis l'accord du titre
strings(["D2", "A2"], 0, title - 0.2, 0.75, att=3.0, rel=0.8, bright=520, swell=0.7)
strings(["Eb3"], L(3), title - 0.1, 0.36, att=1.5, rel=0.5, bright=700, swell=0.8)
phrase(1.72, ["D3", None, "A2", None, "F3"], 0.42)
for k in range(8):
    sub(L(2) + k * 2 * BEAT * 0.75, 0.42)
strings(["D2", "A2", "D3", "F3", "A3"], title, L(5) + 0.6, 1.05, att=0.12, rel=2.2, bright=1300); sub(title, 0.9)
phrase(title + 0.25, ["D4", "C4", "A3"], 0.42, 0.42)
# 5-8  Melilla : clair, puis la prison
strings(["D2", "F2", "A2"], L(5) + 0.4, L(7) - 0.2, 0.55, att=1.6, rel=1.4, bright=700)
for t, n in ((L(5) + 0.9, "A3"), (L(5) + 2.3, "F3"), (L(6), "D3"), (L(6) + 1.9, "G3"), (L(6) + 3.2, "F3")):
    pluck(n, t, 0.34, 0.2)
strings(["C2", "Eb3", "G2"], L(7) - 0.1, L(8) - 0.1, 0.72, att=0.6, rel=0.9, bright=650, swell=0.5)
strings(["Bb1", "F2", "D3"], L(8), L(9) - 0.5, 0.62, att=0.7, rel=1.0, bright=800)
phrase(L(8) + 0.5, ["D3", "F3", "G3", "A3"], 0.36)
# 9-12  l'avance puis Anoual : le tambour entre et enfle
groove(L(9), E(12) - 0.15, 0.42, 0.85); ostinato(L(9), E(12) - 0.2, ["D2", "D2", "Eb2", "D2", "D2", "F2", "Eb2", "D2"], 0.36)
strings(["D2", "A2"], L(9), L(11) - 0.1, 0.55, att=1.2, rel=0.8, bright=700)
strings(["D2", "A2", "Eb3"], L(11), E(12), 0.68, att=0.8, rel=0.5, bright=900, swell=0.8); sub(E(12) - 0.1, 0.85)
# 13-14  Monte Arruit : plus de tambour, une note tenue
strings(["D2"], L(13) - 0.1, E(14) + 0.6, 0.62, att=1.2, rel=0.7, bright=380)
strings(["D4", "Eb4"], L(13) + 0.6, E(14), 0.17, att=2.2, rel=1.0, bright=1500)
# 15  la République : l'accord s'ouvre
strings(["Bb1", "F2", "Bb2", "D3"], L(15) - 0.15, L(15) + 2.4, 0.62, att=0.5, rel=0.5, bright=1000, swell=0.6)
strings(["F2", "C3", "F3", "A3", "C4"], L(15) + 2.5, L(16) - 0.05, 0.62, att=0.35, rel=0.35, bright=1500)
groove(L(15), L(16) - 0.2, 0.36, 0.55); phrase(L(15) + 2.6, ["F3", "A3", "C4", "D4"], 0.42, BEAT / 2 * 1.4)
# 16  le gaz : dissonance froide, sans rythme
strings(["C#2", "D2"], L(16) - 0.05, L(17) - 0.15, 0.7, att=0.25, rel=0.4, bright=520)
strings(["G#3", "A3", "Eb4"], L(16) + 0.4, L(17) - 0.2, 0.2, att=1.3, rel=0.5, bright=1600, swell=0.6)
# 17-19  la guerre à deux : tambour serré
groove(L(17), E(19) - 0.2, 0.48, 0.8, dense=True)
ostinato(L(17), L(18), ["D2", "D2", "F2", "D2", "G2", "F2", "Eb2", "D2"], 0.42)
ostinato(L(18), L(19), ["Bb1", "Bb1", "D2", "Bb1", "F2", "D2", "C2", "Bb1"], 0.44)
ostinato(L(19), E(19) - 0.2, ["D2", "Eb2", "D2", "F2", "Eb2", "D2", "C2", "D2"], 0.48)
strings(["D2", "A2", "F3"], L(17), L(18), 0.58, att=0.6, rel=0.6, bright=900)
strings(["Bb1", "F2", "D3"], L(18), L(19), 0.64, att=0.4, rel=0.6, bright=950, swell=0.4)
strings(["D2", "A2", "Eb3", "A3"], L(19), E(19), 0.66, att=0.4, rel=0.5, bright=1050, swell=0.6); sub(E(19) - 0.1, 0.8)
# 20-22  reddition, exil, fin : la corde seule
strings(["D2", "A2"], L(20), L(21) - 0.1, 0.5, att=1.4, rel=1.2, bright=480)
phrase(L(20) + 0.4, ["A3", None, "F3", None, "D3"], 0.44, 0.62)
strings(["Bb1", "F2", "D3"], L(21), L(22) - 0.1, 0.52, att=1.0, rel=1.0, bright=650); phrase(L(21) + 0.3, ["D3", None, "F3", "G3"], 0.36, 0.68)
strings(["G2", "D3", "Bb2"], L(22), L(23) - 0.1, 0.55, att=0.7, rel=0.8, bright=700); phrase(L(22) + 0.4, ["G3", "F3", "D3"], 0.34, 0.62)
# 23  le nom qui résonne : la phrase du titre revient, quinte ouverte
strings(["D2", "A2", "D3"], L(23), DUR - 1.7, 0.85, att=1.4, rel=1.6, bright=1000, swell=0.5)
strings(["F3", "A3", "D4"], L(23) + 1.2, DUR - 1.9, 0.5, att=1.6, rel=1.8, bright=1400)
for k in range(3):
    drum(L(23) + 0.9 + k * 4 * BEAT * 0.75, "dum", 0.6)
phrase(E(23) + 0.15, ["D4", "C4", "A3", None, "D3"], 0.5, 0.5)

# réverbération : bruit filtré qui décroît, une salle de 2,4 s
n = int(2.6 * SR); s = np.arange(n) / SR
for ch in range(2):
    ir = sosfilt(butter(2, [160, 5200], "band", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-s * 6.9 / 2.4) * np.clip(s / 0.02, 0, 1)
    wet[:, ch] = fftconvolve(wet[:, ch], ir / np.sqrt((ir ** 2).sum()), "full")[:N]
mix = sosfilt(butter(2, 28, "high", fs=SR, output="sos"), dry + 0.8 * wet, axis=0)
mix = np.tanh(mix / np.percentile(np.abs(mix), 99.8) * 0.75)
fade = int(1.8 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.5
from scipy.io import wavfile
wavfile.write(HERE / "audio" / "musique.wav", SR, (mix / np.abs(mix).max() * 0.89 * 32767).astype(np.int16))
print(f"musique.wav {DUR:.1f}s")
