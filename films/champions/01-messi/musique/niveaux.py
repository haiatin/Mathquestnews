#!/usr/bin/env python3
"""Courbe de volume de la musique, calée sur la voix : musique/musique.mp3 -> audio/musique.wav.

Présente dès l'accroche, douce sous le récit, elle monte sur la serviette et explose sur « Lionel Messi ».
"""
import pathlib
import subprocess
import sys

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d

HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[2] / ".claude/skills/cinematic-film/scripts"))
from engine import Doc  # noqa: E402

SR = 48000
doc = Doc(HERE)
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE / "musique" / "musique.mp3"), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
t = np.arange(len(x)) / SR
hit, q = doc.W(15, "Lionel"), doc.L(16)
goal = [(0, -18), (doc.L(4), -19), (doc.L(8), -18), (doc.L(12), -17), (doc.L(14), -15), (hit - 0.3, -15), (hit - 0.05, -8), (q - 0.5, -8), (q + 0.4, -14),
        (doc.E(16), -13), (doc.duration, -12)]                     # niveau visé (dB), entre ces points
target = np.interp(t, *zip(*goal))
power = uniform_filter1d((x ** 2).mean(1), int(3.0 * SR))
gain = np.clip(target - 10 * np.log10(power + 1e-9), -12, 12)
y = np.tanh(x * 10 ** (uniform_filter1d(gain, int(0.25 * SR)) / 20)[:, None])
fade = np.clip((doc.duration - t) / 1.4, 0, 1)
wavfile.write(HERE / "audio" / "musique.wav", SR, (y * fade[:, None] * 0.97).astype(np.float32))
print("musique : explosion à %.2f s, fin à %.2f s" % (hit, doc.duration))
