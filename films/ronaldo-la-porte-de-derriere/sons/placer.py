#!/usr/bin/env python3
"""Pose les vrais sons sur l'image, mot par mot -> audio/fond.wav (musique + ambiances, baissées sous la voix) et audio/effets.wav (effets)."""
import pathlib, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
HERE = pathlib.Path(__file__).resolve().parents[1]; MESSI = HERE.parent / "messi-le-doigt-vers-le-ciel"; MUR = HERE.parent / "djokovic-le-mur"
sys.path.insert(0, str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts"))
from engine import Doc  # noqa: E402
doc = Doc(HERE); L, E, W, SR, END = doc.L, doc.E, doc.W, 48000, doc.duration; N = int(END * SR)
CHOIX = dict(ruelle=1, coups=2, porte_ouvre=2, porte_ferme=1, portes_loin=2, claque=1, papier=2, menage=2, village=2, enfants_foot=2, aeroport_jour=1, avion_cabine=1, dribble=2, moniteur=2, moniteur_calme=2, laser=2, stade=1, but=2, oh=1, papillons=1, aile=1,
             choc=1, vieille_tele=2, moscou=1, vitrine=2, foule_80000=1, radio=2, ballons=1, chaine=1, hall=1, etreinte=1)
MES = dict(grave=1, montee=1, coeur=2, vent=1, nuit=2, mer=1, sifflet_final=1)                      # sons déjà créés pour Messi
DJO = dict(interrupteur=1, montagne=1, gare=1, telephone=1, souffle_court=2, ovation=1)             # et pour Djokovic
cache = {}


def lit(n):
    if n not in cache:
        f = HERE / f"audio/sons/{n}_{CHOIX[n]}.mp3" if n in CHOIX else MESSI / f"audio/sons/{n}_{MES[n]}.mp3" if n in MES else MUR / f"audio/sons/{n}_{DJO[n]}.mp3"
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
        e = np.sqrt((x[:len(x) // 2400 * 2400] ** 2).mean(1).reshape(-1, 2400).mean(1)); cache[n] = x / np.sqrt((e[e > e.max() * .15] ** 2).mean())      # niveau 1 = son bien présent
    return cache[n]


def pose(piste, n, a, b, db, fi=.4, fo=.6, saut=0.0):
    """n joué de a à b (en boucle fondue s'il est trop court), au niveau db ; saut = début dans le fichier."""
    x = lit(n)[int(saut * SR):]; d = int((b - a) * SR); y = np.zeros((d, 2), np.float32); k = 0; r = int(1.2 * SR); assert d > 0, (n, a, b)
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


def coup(n, debut, t, db, dur=.45):
    """Un seul choc pris dans un fichier (debut = instant du choc), posé à l'instant t, crête à db."""
    i = int((debut - .012) * SR); z = lit(n)[i:i + int(dur * SR)].copy(); z /= np.abs(z).max(); s = np.arange(len(z)) / SR
    z *= (np.clip(s / .003, 0, 1) * np.clip((dur - s) / (dur * .6), 0, 1))[:, None]; k = int((t - .012) * SR); X[k:k + len(z)] += z[:N - k] * 10 ** (db / 20)


A, X = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32); ferme = W(28, "ferme") + .05
frapper = lambda t, db=-12: [coup("coups", d, t + d - .48, db, .22 if d < .9 else .5) for d in (.48, .70, .94)]
claquer = lambda t, db=-13, dur=1.1: coup("porte_ferme", .56, t, db, dur)
# --- les portes de la façade : elles se ferment (choc), puis s'ouvrent (petit grincement)
for a, b, da, db_ in ((6, 7, .25, .25), (14, 15, .25, .25), (22, 23, .3, .25), (35, 36, .2, .2), (41, 42, .55, .2), (46, 47, .25, .2), (54, 55, .2, .2), (59, 60, .2, .2), (66, 68, .25, .35)):
    claquer(E(a) + da + .47, -8 if a == 6 else -12 if a == 66 else -15); coup("porte_ouvre", 1.2, L(b) - db_ + .05, -24, .7)
pose(X, "grave", E(6) + .72, E(6) + 4.0, -9, .01, 1.2)
# --- la porte du restaurant
pose(A, "ruelle", 0, L(4) - .3, -19, .1, .8); frapper(W(1, "frappent") + .05, -9)
pose(A, "foule_80000", L(4) - .3, L(5) - .2, -25, .4, .8); pose(A, "ruelle", L(5) - .4, L(6) - .3, -21, .4, .5); pose(X, "porte_ouvre", W(5, "Ni les femmes") - .4, W(5, "Ni les femmes") + 1.6, -25, .05, .5); pose(A, "hall", L(6) - .3, E(6) + .7, -19, .4, .1)
# --- l'île
pose(A, "mer", L(7) - .5, L(8) + .3, -22, .6, .8); pose(A, "menage", L(8) - .3, W(8, "Son père"), -22, .3, .5); pose(A, "montagne", W(8, "Son père") - .3, L(9), -23, .4, .5); pose(A, "village", L(9) - .3, L(10) - .1, -23, .4, .5, 1.5)
pose(A, "enfants_foot", L(10) + 2.5, L(12) - .1, -24, .8, .6); pose(A, "village", L(11) - .2, L(13) + .2, -22, .6, .8); pose(A, "enfants_foot", L(12) - .3, W(12, "Son père") + .4, -22, .3, .8, 4); pose(A, "vent", W(12, "Son père"), L(13), -25, .6, .6); pose(A, "village", L(13) - .3, E(14) + .7, -21, .5, .2, 5)
# --- le départ
pose(A, "mer", L(15) - .3, L(17) - .2, -24, .5, .8); pose(A, "aeroport_jour", L(17) - .5, W(18, "Il emporte"), -20, .6, .6); pose(A, "avion_cabine", W(18, "Il emporte") - .3, L(19) - .2, -19, .3, .6)
pose(A, "nuit", L(19) - .5, L(21) - .2, -27, .6, .6); pose(A, "vent", L(21) - .3, L(22), -26, .5, .6); pose(A, "nuit", L(22) - .5, E(22) + .8, -22, .5, .2); pose(A, "dribble", L(22) + .2, E(22) + .8, -17, .2, .2, 2.2)
# --- la faim
pose(A, "ruelle", L(23) - .3, L(26) + .2, -19, .5, .8, 3); frapper(E(25) + .22, -7); pose(X, "porte_ouvre", L(26) - .2, L(26) + 2.6, -17, .05, .5); pose(A, "ruelle", L(26), L(28), -25, .5, .6, 8)
pose(X, "papier", W(26, "Elles donnent") - .1, W(26, "Elles donnent") + 2.6, -21, .1, .5); claquer(ferme, -7, 1.3); pose(A, "vent", ferme + .2, L(29) - .5, -22, .5, .8)
# --- le cœur
pose(A, "moniteur", L(29) - .5, L(30) - .2, -23, .3, .5); pose(A, "coeur", L(29) - .4, L(31) + .2, -21, .4, .5); pose(A, "moniteur", L(31) - .4, W(31, "au laser") + .1, -25, .3, .1, 2); pose(X, "laser", W(31, "au laser") - .05, W(31, "au laser") + 1.2, -17, .02, .4); pose(A, "moniteur_calme", W(31, "au laser") + .9, L(32) - .2, -25, .2, .5)
pose(A, "stade", L(32) - .4, L(34) + .1, -19, .5, .9, 1.0); pose(A, "but", W(33, "trois à") - .2, L(34) + .4, -20, .2, 1.0); pose(X, "chaine", L(35) - .2, L(35) + 1.6, -22, .1, .3)
for m in ("vingt", "sept"): coup("porte_ferme", .56, W(35, m) - .08, -19, .3)
# --- la chaise vide
pose(A, "montagne", L(36) - .2, L(37) - .2, -22, .5, .5); pose(A, "vieille_tele", W(36, "Devant") - .3, L(37) - .2, -28, .5, .4); pose(A, "stade", L(37) - .3, W(37, "perd"), -19, .3, .3, 2); pose(A, "oh", W(37, "perd") - .1, W(37, "perd") + 3.5, -15, .05, 1.2); pose(A, "stade", W(37, "Cristiano"), L(38) - .2, -26, .8, 1.0, 10)
pose(A, "moscou", L(38) - .2, L(39) - .1, -21, .6, .3); pose(A, "vent", L(39) - .3, L(40) - .3, -21, .6, .8); pose(A, "moscou", L(40) - .4, L(41) - .2, -23, .6, .5, 3); pose(A, "stade", L(41) - .4, E(41) + 1.0, -17, .3, .2, 1.0)
# --- tout gagner
pose(X, "vitrine", L(42) - .5, L(42) + 2.3, -19, .05, .4); pose(A, "but", L(43) - .2, L(44) - .2, -19, .2, 1.2); pose(A, "foule_80000", W(44, "quatre-vingt") - .3, L(45) + .2, -15, .5, 1.0); pose(A, "ovation", L(45) - .2, L(46) - .1, -19, .2, .7, 1.0); pose(A, "vent", L(46) - .3, E(46) + .7, -20, .3, .2)
# --- le papillon
pose(A, "stade", L(47) - .2, W(48, "choc") - .02, -19, .4, .02, .8); coup("choc", .05, W(48, "choc") - .03, -7, .5); pose(A, "oh", W(48, "choc") + .1, W(48, "choc") + 4.0, -16, .05, 1.0); pose(A, "stade", W(48, "Il essaie"), L(49), -26, .8, .6, 8)
pose(A, "papillons", L(49) - .3, L(51) - .5, -18, .5, .8); pose(X, "aile", W(50, "Un pap") + .1, W(50, "Un pap") + 2.8, -20, .1, .4, .8); pose(A, "ovation", L(51) - .3, L(52) + .2, -23, .5, 1.0, 2); pose(A, "stade", L(52) - .3, W(53, "marque"), -21, .5, .1, 2); pose(A, "coeur", W(52, "Ronaldo") - .3, W(53, "marque") - .15, -20, .5, .05)
pose(X, "montee", W(53, "marque") - 3.6, W(53, "marque") - .1, -24, .1, .05); pose(A, "but", W(53, "marque") - .05, L(54) - .1, -9.5, .03, 1.4); pose(A, "mer", L(54) - .4, W(54, "Celui"), -23, .5, .5); pose(A, "avion_cabine", W(54, "Celui") - .2, E(54) + .6, -21, .3, .2)
# --- la vidéo
pose(A, "vieille_tele", L(55) + .2, L(58) - .3, -24, .5, .6); pose(A, "montagne", L(56) - .3, L(57) + .2, -23, .4, .8); pose(A, "nuit", L(58) - .5, L(59) - .2, -28, .5, .5); pose(A, "radio", L(59) - .3, E(59) + .5, -22, .4, .2)
# --- « fini »
pose(A, "vent", L(60) - .2, L(61) - .5, -25, .6, .6); pose(A, "mer", L(61) - .4, W(61, "Beaucoup"), -25, .4, .5); pose(X, "ballons", L(62) + .1, L(62) + 3.6, -21, .1, .5); pose(A, "foule_80000", L(63) - .1, L(64) - .1, -18, .2, .8); pose(A, "stade", L(64) - .2, W(64, "élimine"), -22, .1, .2, 4); pose(A, "oh", W(64, "élimine") - .1, L(65) - .2, -15, .05, .9)
pose(A, "stade", L(65) - .2, W(65, "Il claque") - .05, -25, .3, .03, 12); pose(X, "claque", W(65, "Il claque") + .15, W(65, "Il claque") + 2.2, -4, .005, .8); pose(X, "chaine", W(66, "Le jour") - .4, W(66, "Le jour") + 1.4, -23, .1, .3); pose(A, "vent", L(66) - .3, L(67), -27, .6, .5)
# --- il reste une porte
pose(A, "ruelle", L(67) - .3, E(67) + .5, -20, .4, .3); pose(A, "hall", L(68) - .2, L(71) - .1, -19, .6, .5); pose(A, "hall", L(71) - .2, L(72) - .2, -21, .3, .4, 6); pas = W(71, "À chaque fois, on") - .1
for k in range(3): claquer(pas + .52 * k + .1, -14 - 2 * k, .4)
pose(A, "ruelle", L(72) - .3, W(72, "Maintenant"), -20, .2, .3, 5); pose(A, "hall", W(72, "Maintenant") - .2, L(73) + .2, -20, .2, .5, 2); pose(A, "coeur", L(73) - .3, W(74, "Et il la") - .35, -18, .4, .05); pose(A, "hall", L(74) - .3, W(74, "Et il la") + .2, -25, .3, .5, 9)
pose(X, "etreinte", W(74, "Et il la") - .2, W(74, "Et il la") + 2.4, -19, .05, .5); pose(A, "hall", L(75) - .6, L(76) - .2, -22, .8, .5, 3); pose(X, "ballons", L(76) + .1, L(76) + 3.3, -22, .1, .5)
# --- la façade : les portes se ferment une à une
pose(A, "vent", L(77) - .4, END - .2, -22, .8, 1.5); d0, d1 = L(78) - .55, W(78, "celles") - .1; g = np.random.default_rng(3)
for i in range(0, 64, 2): u = i / 63; claquer(d0 + (d1 - d0) * u ** .82 + .38 + float(g.uniform(-.02, .02)), -27 + 6 * u + float(g.uniform(-2, 2)), .5)
claquer(d1 + .4, -15, 1.4); pose(X, "porte_ouvre", W(79, "a ouvert") - .5, W(79, "a ouvert") + 2.6, -16, .05, .6); pose(X, "grave", E(79) + .2, END, -15, .01, 1.0)

# --- les ambiances s'effacent quand la voix parle, et reviennent dans les silences
v = np.zeros(N, np.float32)
for s in doc.timing["segments"]: v[max(0, int((s["start"] - .15) * SR)):int((s["end"] + .05) * SR)] = 1
A *= 10 ** (-5.0 * uniform_filter1d(v, int(.35 * SR)) / 20)[:, None]
lire = lambda f: (lambda r, d: (d.astype(np.float32) / (np.iinfo(d.dtype).max if d.dtype.kind == "i" else 1)))(*wavfile.read(HERE / "audio" / f))
mus, sfx = lire("musique.wav"), lire("sfx.wav"); mus = mus if mus.ndim == 2 else np.stack([mus] * 2, 1); sfx = sfx if sfx.ndim == 2 else np.stack([sfx] * 2, 1)
M, F = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32); M[:len(mus[:N])] = mus[:N]; F[:len(sfx[:N])] = sfx[:N]
wavfile.write(HERE / "audio/fond.wav", SR, np.tanh(M + A)); wavfile.write(HERE / "audio/effets.wav", SR, np.tanh(F * .8 + X * 2.2))
print("ambiances %.1f dB, effets %.1f dB, musique %.1f dB" % tuple(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9) for v in (A, X, M)))
