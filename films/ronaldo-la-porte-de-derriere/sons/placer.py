#!/usr/bin/env python3
"""Pose les vrais sons sur l'image, mot par mot -> audio/fond.wav (musique + ambiances, baissées sous la voix) et audio/effets.wav (effets)."""
import pathlib, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
HERE = pathlib.Path(__file__).resolve().parents[1]; MESSI = HERE.parent / "messi-le-doigt-vers-le-ciel"; MUR = HERE.parent / "djokovic-le-mur"
sys.path[:0] = [str(HERE), str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts")]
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


A, X = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32); ferme = W(26, "ferme") + .05
frapper = lambda t, db=-12: [coup("coups", d, t + d - .48, db, .22 if d < .9 else .5) for d in (.48, .70, .94)]
claquer = lambda t, db=-13, dur=1.1: coup("porte_ferme", .56, t, db, dur)
# --- les portes de la façade : elles se ferment (choc), puis s'ouvrent (petit grincement)
import scene  # noqa: E402
film = scene.build_film(doc); passages = sorted(film.passages)
for i, (a, b) in enumerate(passages):
    claquer(a, -8 if i == 0 else -12 if b is None else -15)
    if b: coup("porte_ouvre", 1.2, b + .05, -24, .7)
pose(X, "grave", passages[0][0] - .05, passages[0][0] + 3.2, -9, .01, 1.2)
# --- l'ouverture : le stade, puis la ruelle, les femmes, l'aéroport
pose(A, "foule_80000", 0, E(1) + .5, -19, .05, .7); pose(A, "ruelle", L(2) - .4, L(4) - .3, -19, .2, .5); frapper(W(2, "derrière") + .40, -9)
pose(X, "porte_ouvre", L(3) - .35, L(3) + 1.7, -21, .05, .5); pose(X, "papier", W(3, "Il ne les") - .1, E(3) + .5, -23, .1, .4); pose(A, "hall", L(4) - .4, passages[0][0], -19, .4, .1)
# --- l'île
pose(A, "mer", L(5) - .5, L(6) + .3, -22, .6, .8); pose(A, "menage", L(6) - .3, W(6, "Son père"), -22, .3, .5); pose(A, "montagne", W(6, "Son père") - .3, L(7), -23, .4, .5); pose(A, "village", L(7) - .3, L(8) - .1, -23, .4, .5, 1.5)
pose(A, "enfants_foot", L(8) + 2.5, L(10) - .1, -24, .8, .6); pose(A, "village", L(9) - .2, L(11) + .2, -22, .6, .8); pose(A, "enfants_foot", L(10) - .3, W(10, "Son père") + .4, -22, .3, .8, 4); pose(A, "vent", W(10, "Son père"), L(11), -25, .6, .6); pose(A, "village", L(11) - .3, E(12) + .7, -21, .5, .2, 5)
# --- le départ
pose(A, "mer", L(13) - .3, L(15) - .2, -24, .5, .8); pose(A, "aeroport_jour", L(15) - .5, W(16, "Il emporte"), -20, .6, .6); pose(A, "avion_cabine", W(16, "Il emporte") - .3, L(17) - .2, -19, .3, .6)
pose(A, "nuit", L(17) - .5, L(19) - .2, -27, .6, .6); pose(A, "vent", L(19) - .3, L(20), -26, .5, .6); pose(A, "nuit", L(20) - .5, E(20) + .8, -22, .5, .2); pose(A, "dribble", L(20) + .2, E(20) + .8, -17, .2, .2, 2.2)
# --- la faim
pose(A, "ruelle", L(21) - .3, L(24) + .2, -19, .5, .8, 3); frapper(E(23) + .22, -7); pose(X, "porte_ouvre", L(24) - .2, L(24) + 2.6, -17, .05, .5); pose(A, "ruelle", L(24), L(26), -25, .5, .6, 8)
pose(X, "papier", W(24, "Elles donnent") - .1, W(24, "Elles donnent") + 2.6, -21, .1, .5); claquer(ferme, -7, 1.3); pose(A, "vent", ferme + .2, L(27) - .5, -22, .5, .8)
# --- le cœur
pose(A, "moniteur", L(27) - .5, L(28) - .2, -23, .3, .5); pose(A, "coeur", L(27) - .4, L(29) + .2, -21, .4, .5); pose(A, "moniteur", L(29) - .4, W(29, "au laser") + .1, -25, .3, .1, 2); pose(X, "laser", W(29, "au laser") - .05, W(29, "au laser") + 1.2, -17, .02, .4); pose(A, "moniteur_calme", W(29, "au laser") + .9, L(30) - .2, -25, .2, .5)
pose(A, "stade", L(30) - .4, L(32) + .1, -19, .5, .9, 1.0); pose(A, "but", W(31, "trois à") - .2, L(32) + .4, -20, .2, 1.0); pose(X, "chaine", L(33) - .2, L(33) + 1.6, -22, .1, .3)
for m in ("vingt", "sept"): coup("porte_ferme", .56, W(33, m) - .08, -19, .3)
# --- la chaise vide
pose(A, "montagne", L(34) - .2, L(35) - .2, -22, .5, .5); pose(A, "vieille_tele", W(34, "Devant") - .3, L(35) - .2, -28, .5, .4); pose(A, "stade", L(35) - .3, W(35, "perd"), -19, .3, .3, 2); pose(A, "oh", W(35, "perd") - .1, W(35, "perd") + 3.5, -15, .05, 1.2); pose(A, "stade", W(35, "Cristiano"), L(36) - .2, -26, .8, 1.0, 10)
pose(A, "moscou", L(36) - .2, L(37) - .1, -21, .6, .3); pose(A, "vent", L(37) - .3, L(38) - .3, -21, .6, .8); pose(A, "moscou", L(38) - .4, L(39) - .2, -23, .6, .5, 3); pose(A, "stade", L(39) - .4, E(39) + 1.0, -17, .3, .2, 1.0)
# --- tout gagner
pose(A, "stade", L(40) - .8, W(40, "il gagne"), -18, .2, .3, 1.0); pose(X, "vitrine", W(40, "il gagne") - .2, W(40, "il gagne") + 2.3, -19, .05, .4); pose(A, "but", L(41) - .2, L(42) - .2, -19, .2, 1.2); pose(A, "foule_80000", W(42, "quatre-vingt") - .3, L(43) + .2, -15, .5, 1.0); pose(A, "ovation", L(43) - .2, L(44) - .1, -19, .2, .7, 1.0); pose(A, "vent", L(44) - .3, E(44) + .7, -20, .3, .2)
# --- le papillon
pose(A, "stade", L(45) - .2, W(46, "choc") - .02, -19, .4, .02, .8); coup("choc", .05, W(46, "choc") - .03, -7, .5); pose(A, "oh", W(46, "choc") + .1, W(46, "choc") + 4.0, -16, .05, 1.0); pose(A, "stade", W(46, "Il essaie"), L(47), -26, .8, .6, 8)
pose(A, "papillons", L(47) - .3, L(49) - .5, -18, .5, .8); pose(X, "aile", W(48, "Un pap") + .1, W(48, "Un pap") + 2.8, -20, .1, .4, .8); pose(A, "ovation", L(49) - .3, L(50) + .2, -23, .5, 1.0, 2); pose(A, "stade", L(50) - .3, W(51, "marque"), -21, .5, .1, 2); pose(A, "coeur", W(50, "Ronaldo") - .3, W(51, "marque") - .15, -20, .5, .05)
pose(X, "montee", W(51, "marque") - 3.6, W(51, "marque") - .1, -24, .1, .05); pose(A, "but", W(51, "marque") - .05, L(52) - .1, -9.5, .03, 1.4); pose(A, "mer", L(52) - .4, W(52, "Celui"), -23, .5, .5); pose(A, "avion_cabine", W(52, "Celui") - .2, E(52) + .6, -21, .3, .2)
# --- la vidéo
pose(A, "vieille_tele", L(53) + .2, L(56) - .3, -24, .5, .6); pose(A, "montagne", L(54) - .3, L(55) + .2, -23, .4, .8); pose(A, "nuit", L(56) - .5, L(57) - .2, -28, .5, .5); pose(A, "radio", L(57) - .3, E(57) + .5, -22, .4, .2)
# --- « fini »
pose(A, "vent", L(58) - .2, L(59) - .5, -25, .6, .6); pose(A, "mer", L(59) - .4, W(59, "Beaucoup"), -25, .4, .5); pose(X, "ballons", L(60) + .1, L(60) + 3.6, -21, .1, .5); pose(A, "foule_80000", L(61) - .1, L(62) - .1, -18, .2, .8); pose(A, "stade", L(62) - .2, W(62, "élimine"), -22, .1, .2, 4); pose(A, "oh", W(62, "élimine") - .1, L(63) - .2, -15, .05, .9)
pose(A, "stade", L(63) - .2, W(63, "Il claque") - .05, -25, .3, .03, 12); pose(X, "claque", W(63, "Il claque") + .15, W(63, "Il claque") + 2.2, -4, .005, .8); pose(X, "chaine", W(64, "Le jour") - .4, W(64, "Le jour") + 1.4, -23, .1, .3); pose(A, "vent", L(64) - .3, L(65), -27, .6, .5)
# --- il reste une porte
pose(A, "ruelle", L(65) - .3, E(65) + .5, -20, .4, .3); pose(A, "hall", W(66, "à l'aéroport") - .3, L(69) - .1, -19, .6, .5); pose(A, "hall", L(69) - .2, L(70) - .2, -21, .3, .4, 6); pas = W(69, "À chaque fois, on") - .1
for k in range(3): claquer(pas + .52 * k + .1, -14 - 2 * k, .4)
pose(A, "ruelle", L(70) - .3, W(70, "Maintenant"), -20, .2, .3, 5); pose(A, "hall", W(70, "Maintenant") - .2, L(71) + .2, -20, .2, .5, 2); pose(A, "coeur", L(71) - .3, W(72, "Et il la") - .35, -18, .4, .05); pose(A, "hall", L(72) - .3, W(72, "Et il la") + .2, -25, .3, .5, 9)
pose(X, "etreinte", W(72, "Et il la") - .2, W(72, "Et il la") + 2.4, -19, .05, .5); pose(A, "hall", L(73) - .6, L(74) - .2, -22, .8, .5, 3); pose(X, "ballons", L(74) + .1, L(74) + 3.3, -22, .1, .5)
# --- la façade : les portes se ferment une à une
pose(A, "foule_80000", L(75) - .3, E(75) + .5, -17, .1, .6); pose(A, "vent", E(75), L(78) + .5, -22, .5, 1.5); d0, d1 = L(76) - .35, W(76, "celles") + .1; g = np.random.default_rng(3)
for i in range(0, 71, 2): u = i / 70; claquer(d0 + (d1 - d0) * u ** .82 + .38 + float(g.uniform(-.02, .02)), -27 + 6 * u + float(g.uniform(-2, 2)), .5)
claquer(d1 + .4, -15, 1.4); pose(X, "porte_ouvre", W(77, "a ouvert") - .5, W(77, "a ouvert") + 2.6, -16, .05, .6); pose(X, "grave", E(77) + .2, E(77) + 3.2, -15, .01, 1.0)

# --- les ambiances s'effacent quand la voix parle, et reviennent dans les silences
v = np.zeros(N, np.float32)
for s in doc.timing["segments"]: v[max(0, int((s["start"] - .15) * SR)):int((s["end"] + .05) * SR)] = 1
A *= 10 ** (-5.0 * uniform_filter1d(v, int(.35 * SR)) / 20)[:, None]
lire = lambda f: (lambda r, d: (d.astype(np.float32) / (np.iinfo(d.dtype).max if d.dtype.kind == "i" else 1)))(*wavfile.read(HERE / "audio" / f))
mus, sfx = lire("musique.wav"), lire("sfx.wav"); mus = mus if mus.ndim == 2 else np.stack([mus] * 2, 1); sfx = sfx if sfx.ndim == 2 else np.stack([sfx] * 2, 1)
M, F = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32); M[:len(mus[:N])] = mus[:N]; F[:len(sfx[:N])] = sfx[:N]
wavfile.write(HERE / "audio/fond.wav", SR, np.tanh(M + A)); wavfile.write(HERE / "audio/effets.wav", SR, np.tanh(F * .8 + X * 2.2))
print("ambiances %.1f dB, effets %.1f dB, musique %.1f dB" % tuple(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9) for v in (A, X, M)))
