#!/usr/bin/env python3
"""Pose les vrais sons sur l'image, mot par mot -> audio/fond.wav (musique + ambiances, baissées sous la voix) et audio/effets.wav (effets)."""
import pathlib, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
HERE = pathlib.Path(__file__).resolve().parents[1]; MESSI = HERE.parent / "messi-le-doigt-vers-le-ciel"
sys.path.insert(0, str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts"))
from engine import Doc  # noqa: E402
doc = Doc(HERE); L, E, W, SR, END = doc.L, doc.E, doc.W, 48000, doc.duration; N = int(END * SR)
CHOIX = dict(aube=2, balle_mur=2, rebond=1, rallye=1, piscine=1, sirene=1, boum=1, avion=1, anniversaire=1, gare=1, telephone=1, interrupteur=1, tele=2, public=1, surprise=2, ovation=1, chant=1, oh=1, montagne=1, tampon=2, poser=1, atelier=2, souffle_court=2, aeroport=2)
MES = dict(grave=1, montee=1, coeur=2, vent=1, nuit=2, stylo=2)       # sons déjà créés pour Messi
cache = {}


def lit(n):
    if n not in cache:
        f = HERE / f"audio/sons/{n}_{CHOIX[n]}.mp3" if n in CHOIX else MESSI / f"audio/sons/{n}_{MES[n]}.mp3"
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


raquette = lambda t, db=-14: coup("balle_mur", 3.29, t, db)
beton = lambda t, db=-16: coup("balle_mur", 5.52, t, db)
sol = lambda t, db=-23: coup("rebond", .65, t, db, .35)
A, X = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32); noir = W(29, "raid") + .05
# --- le matin après la bombe
pose(X, "boum", -.05, 4.2, -13, 0, 1.5); pose(A, "aube", 0, L(5) - .5, -21, 1.0, 1.0); pose(A, "ovation", L(5) - .4, L(6) - .4, -21, .3, .8, 1.0); pose(A, "balle_mur", L(6) - .25, L(7) - .3, -17, .1, .8, 1.0)
# --- la montagne
pose(A, "vent", L(7) - .7, L(8) + .2, -27, .8, .8); pose(A, "montagne", L(8) - .3, L(10) - .1, -21, .8, .6); pose(A, "balle_mur", W(9, "Et un mur") - .15, L(10) - .3, -20, .05, .5, 1.0); pose(A, "rallye", L(10) - .4, L(13) - .3, -22, .4, .7)
for m in ("raquette", "serviette", "de l'eau", "banane", "t-shirt", "bandeau", "casquette"): coup("poser", .12, W(13, m) - .06, -19, .4)
pose(A, "montagne", L(14) - .4, L(17) - .5, -24, .6, .8)
# --- la coupe en papier
pose(A, "tele", L(17) - .5, L(18) - .3, -21, .5, .5); pose(A, "atelier", L(18) - .3, L(19) - .2, -21, .2, .4, 1.5); pose(A, "ovation", W(19, "champion") - .3, L(20) - .1, -25, .8, .9, 1.0); pose(A, "rallye", L(20) - .3, L(21) - .3, -23, .4, .5, 6)
pose(A, "piscine", L(21) - .4, L(23) - .7, -19, .4, 1.0)
# --- la guerre
pose(A, "sirene", L(23) - .8, L(24) + .1, -22, .8, .5, .8); pose(X, "boum", W(24, "explosion") - .1, W(24, "explosion") + 4.0, -14, .01, 1.5); pose(A, "sirene", L(24) + 1.5, L(25) + 1.5, -25, .8, 1.0, 1.5); pose(A, "souffle_court", L(25) - .1, W(25, "Au-dessus") + .2, -23, .4, .4)
pose(A, "avion", W(25, "Au-dessus") - 1.5, L(26) - .1, -14, .6, .8); pose(A, "aube", L(26) - .4, L(27) - .2, -23, .5, .6, 5); pose(A, "nuit", L(27) - .3, L(28) - .3, -25, .5, .5); pose(A, "rallye", L(28) - .4, L(29) - .2, -20, .2, .4, 4)
pose(A, "anniversaire", L(29) - .2, noir + .03, -17, .3, .03); coup("interrupteur", .79, noir, -13); pose(A, "sirene", noir + .1, L(30) + .2, -19, .4, .8, 1.0); pose(X, "boum", noir + .9, noir + 4.2, -19, .02, 1.5)
pose(A, "vent", L(30) - .5, L(32) - .4, -21, .8, 1.0); coup("balle_mur", 3.29, W(31, "On y") - .1, -25); coup("balle_mur", 5.52, W(31, "On y") + .55, -27); coup("balle_mur", 3.29, E(31) + .55, -29); coup("balle_mur", 5.52, E(31) + 1.0, -31)
# --- dix marks, Munich, le départ
pose(A, "nuit", L(32) - .5, L(34) - .2, -25, .8, .6); coup("poser", .12, W(32, "pose") + .15, -17, .4); pose(X, "stylo", L(34) + .1, L(34) + 3.4, -31, .2, .5); coup("telephone", .05, L(35) - .35, -27, 1.4)
pose(A, "gare", L(36) - .4, L(37) - .3, -19, .5, 1.0, 1.0)
# --- le champion qui s'écroule
pose(A, "ovation", W(37, "Open") - .2, L(38) + .3, -20, .4, 1.0, 1.0); pose(A, "public", L(38) - .2, L(39) + .2, -25, .5, .6); pose(A, "souffle_court", W(38, "Et son propre") - .2, L(40) - .1, -19, .5, .5); pose(A, "coeur", L(39) - .3, L(40) - .3, -19, .5, .3)
pose(A, "tele", L(40) - .4, L(41) - .1, -23, .4, .5); pose(A, "ovation", L(42) - .3, L(43) - .1, -19, .3, .8, 1.0); pose(A, "surprise", W(43, "Wimbledonne") - .1, W(43, "et il mange") + .2, -19, .1, 1.0); pose(A, "vent", W(43, "Il s'agenouille"), L(44), -26, .8, .5); pose(A, "atelier", L(44) - .2, L(45) - .4, -26, .4, .6, 3)
# --- le dernier appel
coup("telephone", .05, L(46) - .75, -22, 1.6); pose(A, "nuit", L(46) - .2, L(47) - .2, -25, .5, .5); pose(A, "ovation", L(47) - .3, W(47, "Au vestiaire"), -25, .4, 1.0, 1.0); coup("interrupteur", .79, L(48) - .45, -15); pose(A, "souffle_court", L(49) - .5, L(50) - .4, -27, .6, .6)
pose(A, "public", L(50) - .4, W(50, "neuf") + .2, -24, .4, .5); pose(A, "oh", W(50, "neuf") - .1, L(51) - .1, -20, .1, 1.0); pose(A, "ovation", W(51, "Wimbledonne") - .2, W(51, "Ce titre"), -22, .3, 1.2, 1.0); pose(A, "public", L(52) - .3, W(52, "Roland") + .2, -24, .4, .4)
pose(A, "ovation", W(52, "enfin") - .12, L(53) + .3, -14, .05, .6, 1.0); pose(A, "ovation", L(53) - .3, L(54) - .5, -18, .5, 2.0, 3.0); pose(X, "stylo", W(53, "il dessine") - .1, W(53, "il dessine") + 1.6, -27, .1, .4)
# --- seul contre le stade
pose(A, "public", L(54) - .4, L(55) + .4, -22, .7, .6); pose(A, "coeur", L(55) - .3, W(56, "la deuxième"), -17, .5, .05); pose(A, "surprise", W(56, "la première") + .1, W(56, "la deuxième") - .02, -17, .03, .1); pose(A, "surprise", W(56, "la deuxième") + .1, L(57) + .3, -13, .03, 1.0)
for m in ("la première", "la deuxième"): raquette(W(56, m), -12)
pose(A, "chant", L(57) - .3, W(57, "Lui dira") + .4, -15, .2, .8); pose(A, "chant", W(57, "crient") - .2, L(58) - .3, -21, .4, .4, 2.0); pose(A, "ovation", L(58) - .4, L(59) - .1, -15, .2, 2.0, 1.0)
pose(A, "aeroport", L(59) - .3, L(60) - .1, -22, .5, .6); coup("tampon", .23, W(59, "annule") + .17, -13, 1.0); pose(A, "avion", L(60) - .6, W(60, "Un an") + .3, -20, .8, 1.2); pose(A, "ovation", W(60, "Et il") - .05, L(62) - .6, -17, .1, 3.0, 1.0)
pose(A, "public", L(62) - .5, L(63) - .3, -22, .6, .9, 2)
# --- la terre de Paris
pose(A, "nuit", L(64) - .4, L(65) - .3, -26, .5, .5); pose(A, "public", L(65) - .4, L(67) - .3, -23, .6, .3, 4); pose(A, "coeur", L(65) + .2, L(67) - .45, -17, 1.0, .05); pose(X, "montee", L(67) - 3.9, L(67) - .35, -21, .1, .05)
pose(A, "ovation", L(67) - .35, L(67) + 1.3, -12, .04, 1.1, .9); pose(A, "ovation", L(67) + .2, E(67) + .4, -20, 1.0, .5, 1.5); pose(A, "ovation", E(67) - .1, L(68) + .3, -14, .3, 1.0, 2.0); coup("interrupteur", .79, L(68) - .3, -20); pose(A, "nuit", L(68) - .3, W(68, "Cette fois"), -25, .5, .6); pose(A, "ovation", W(68, "Cette fois") - .3, L(69) - .7, -22, .8, 1.2, 2.0)
# --- 2026
pose(A, "nuit", L(69) - .6, L(70) - .2, -23, .5, .4); pose(A, "public", L(70) - .3, W(70, "Sinneur"), -23, .3, .3, 2); pose(A, "ovation", W(70, "Sinneur") - .1, L(71) - .2, -18, .15, 2.0, 1.0); pose(A, "oh", W(71, "perd") - .1, W(71, "À New") + .2, -21, .1, .8); pose(A, "oh", W(71, "premier") - .1, L(72) - .2, -23, .1, .8)
pose(A, "ovation", W(72, "gagne") - .1, L(73) - .1, -18, .15, 1.5, 1.0); pose(A, "rallye", L(73) - .1, L(74) - .4, -23, .4, .8, 8); pose(A, "public", L(74) - .4, L(75) - .7, -25, .5, 1.2, 2)
# --- le retour au mur
pose(A, "montagne", L(75) - .8, L(79) - .2, -20, .8, .8); pose(A, "vent", L(76) - .4, L(81) - .3, -25, 1.0, .8); pose(A, "balle_mur", W(75, "Vous vous") - .1, L(76) - .3, -25, .3, .6, 1.0)
c = E(79) + .35 - 85 / 30                                       # début du clip : tous les chocs sont calés sur l'image
for t, f in ((.55, beton), (1.33, sol), (2.83, raquette), (3.05, beton), (3.67, sol), (4.33, raquette), (4.67, beton)): f(c + t, *([-9] if t == 2.83 else [-11] if t == 3.05 else []))
pose(A, "balle_mur", W(80, "Comme") + .1, L(81) - .2, -22, .3, .3, 1.0)
pose(X, "boum", W(81, "Les bombes") - .02, W(81, "les sifflets"), -18, .01, .8); coup("poser", .12, W(81, "les dettes"), -17, .4); pose(A, "oh", W(81, "les sifflets") - .1, W(81, "Toute") + .3, -17, .05, .5)
r = E(81) - .2; raquette(r, -9); beton(r + .22, -11); sol(r + .84, -20)
# --- le mur
F = L(83) - .5; pose(A, "vent", L(82) - .4, F, -23, .6, 1.0); pose(A, "balle_mur", W(82, "Il apprenait") - .3, E(82) + .2, -22, .4, .6, 1.0); pose(X, "grave", W(82, "Il apprenait") + 1.75, F, -15, 0, .8)
# --- à vous : la balle revient, puis on l'entend encore au loin
r = W(83, "balle") + .12; raquette(r, -8); beton(r + .22, -11); sol(r + .84, -20); pose(A, "montagne", F - .3, END, -26, .6, 1.2); pose(A, "balle_mur", E(83) + .4, END - 1.9, -29, .5, 1.5, 1.0); raquette(END - 1.75, -15); beton(END - 1.2, -13)

# --- les ambiances s'effacent quand la voix parle, et reviennent dans les silences
v = np.zeros(N, np.float32)
for s in doc.timing["segments"]: v[max(0, int((s["start"] - .15) * SR)):int((s["end"] + .05) * SR)] = 1
A *= 10 ** (-5.0 * uniform_filter1d(v, int(.35 * SR)) / 20)[:, None]
lire = lambda f: (lambda r, d: (d.astype(np.float32) / (np.iinfo(d.dtype).max if d.dtype.kind == "i" else 1)))(*wavfile.read(HERE / "audio" / f))
mus, sfx = lire("musique.wav"), lire("sfx.wav"); mus = mus if mus.ndim == 2 else np.stack([mus] * 2, 1); sfx = sfx if sfx.ndim == 2 else np.stack([sfx] * 2, 1)
M, F = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32); M[:len(mus[:N])] = mus[:N]; F[:len(sfx[:N])] = sfx[:N]
wavfile.write(HERE / "audio/fond.wav", SR, np.tanh(M + A)); wavfile.write(HERE / "audio/effets.wav", SR, np.tanh(F * .8 + X * 2.2))
print("ambiances %.1f dB, effets %.1f dB, musique %.1f dB" % tuple(20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9) for v in (A, X, M)))
