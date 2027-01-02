"""Musique et ambiances des trois verticales : fond(n, phrases, durée, mot) -> piste stéréo."""
import pathlib, subprocess, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; MESSI = HERE.parent / "messi-le-doigt-vers-le-ciel"; SR = 48000
CHOIX = dict(aube=2, balle_mur=2, rebond=1, rallye=1, sirene=1, boum=1, avion=1, anniversaire=1, gare=1, telephone=1, interrupteur=1, public=1, surprise=2, ovation=1, chant=1, oh=1, montagne=1, poser=1, atelier=2)
MES = dict(grave=1, montee=1, coeur=2, vent=1, nuit=2)


def lire(f, a=0., d=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.4f}", *(["-t", f"{d:.4f}"] if d else []), "-i", str(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def fond(n, Q, fin, mot):
    N = int(fin * SR); A = np.zeros((N, 2), np.float32); L = lambda i: Q[i]["start"]; E = lambda i: Q[i]["end"]; W = lambda i, m: mot(Q[i], m)

    def pose(nom, a, b, db, saut=0., fi=.3, fo=.6, f=None):
        f = f or (HERE / f"audio/sons/{nom}_{CHOIX[nom]}.mp3" if nom in CHOIX else MESSI / f"audio/sons/{nom}_{MES[nom]}.mp3"); x = lire(f, max(0, saut), max(.05, b - a)); s = np.arange(len(x)) / SR
        e = np.sqrt((x ** 2).mean(1)[:len(x) // 2400 * 2400].reshape(-1, 2400).mean(1)); g = 10 ** (db / 20) / np.sqrt((e[e > e.max() * .15] ** 2).mean())
        x *= (g * np.clip(s / fi, 0, 1) * np.clip((len(x) / SR - s) / fo, 0, 1))[:, None]; k = max(0, int(a * SR)); x = x[:N - k]; A[k:k + len(x)] += x

    def coup(nom, debut, t, db, dur=.45):
        x = lire(HERE / f"audio/sons/{nom}_{CHOIX[nom]}.mp3", debut - .012, dur); s = np.arange(len(x)) / SR; x *= (10 ** (db / 20) / np.abs(x).max() * np.clip(s / .003, 0, 1) * np.clip((dur - s) / (dur * .6), 0, 1))[:, None]; k = max(0, int((t - .012) * SR)); x = x[:N - k]; A[k:k + len(x)] += x
    m = lambda k, a, b, saut, db, fi=.4, fo=.4: pose(None, a, b, db, saut, fi, fo, HERE / f"musique/m{k}.mp3")
    balle = lambda t, db=-14: (coup("balle_mur", 3.29, t, db), coup("balle_mur", 5.52, t + .22, db - 2))
    a = L(max(Q)) - .25; m(3, a, fin, 53.0, -18, .05, .7); balle(a + .3, -15)      # l'appel final : le grand thème de 2011, et un coup de raquette
    if n == 1:
        r = W(107, "Un raid") + .75; m(2, 0, r, 37, -20, .02, .06); m(3, L(108) - .4, L(109), 18.1, -20, .5, .5); m(3, L(109) - .3, L(112) - .1, 53.9, -19, .3, 1.0); m(6, L(112) - .5, a + .3, 59.6, -20, .7, .6)
        pose("boum", 0, 4, -15, 0, .01, 1.5); pose("aube", 0, L(102), -24, 0, .5, .8); pose("sirene", L(102) - .2, L(103) + 1.5, -24, .8, .6, 1.0); pose("avion", L(103) - .4, W(103, "Le jour") + .2, -22, 0, .4, .5); pose("rallye", W(103, "Le jour") - .1, L(104) + .1, -22, 4, .2, .5); pose("nuit", L(106) - .3, L(107) - .1, -26, 0, .5, .5)
        pose("anniversaire", L(107) + .4, r, -20, 0, .3, .04); coup("interrupteur", .79, r, -12); pose("sirene", r + .1, L(108) + .2, -20, 1, .3, .8); pose("gare", L(108) - .1, L(109) + .2, -23, 1, .4, .8); pose("ovation", L(109) + .4, L(111) + .2, -21, 1, .3, 1.5); pose("balle_mur", L(112) - .3, W(112, "Son histoire"), -20, 1, .2, .8); pose("vent", W(112, "En deux") - .3, fin, -25, 0, .6, .8); balle(fin - .95, -13)
    if n == 2:
        v = W(209, "Yéléna est"); m(1, 0, L(208) - .1, 25.5, -20, .03, .6); m(4, L(208) - .4, v - .1, 0, -20, .6, .25); m(4, L(210) - .3, a + .2, 33, -19, .8, .6)
        pose("grave", 0, 2.5, -20, 0, .01, 1.2); pose("montagne", L(202) - .3, L(204) - .1, -22, 0, .5, .6); pose("rallye", L(202) + .3, L(203) - .2, -25, 0, .5, .6); pose("montagne", L(205) - .3, L(207), -25, 6, .5, .8); pose("sirene", W(207, "Même") - .3, L(208) - .1, -26, 1.5, .4, .5); coup("telephone", .05, L(208) - .25, -23, 1.4)
        for w in ("une raquette", "une serviette", "de l'eau", "une banane", "un t-shirt", "un bandeau", "une casquette"): coup("poser", .12, W(204, w), -17, .4)
        pose("ovation", L(209) - .2, W(209, "Au vestiaire"), -25, 1, .4, 1.0); coup("interrupteur", .79, v - .12, -13); pose("ovation", W(210, "Mais trois") + .5, W(210, "Et en deux") + .3, -23, 1, .4, 1.2); pose("ovation", W(210, "l'or") - .2, L(211) + .4, -19, 1, .1, 2.0)
    if n == 3:
        h = L(310) - .1; m(5, 0, L(305) - .1, 0, -19, .02, .4); m(2, L(305) - .3, L(306), 37, -21, .4, .5); m(3, L(306) - .3, L(308) - .1, 0, -20, .5, .3); m(5, L(308) - .3, h, 8, -19, .3, .05); m(3, h, L(312) + .2, 54, -18, .01, 1.2); m(6, L(312) - .3, a + .3, 66, -20, .8, .6)
        pose("grave", 0, 2.5, -20, 0, .01, 1.2); pose("public", 0, L(303) + .2, -23, 1, .1, .5); pose("coeur", .4, L(302), -21, 0, .4, .5); pose("chant", L(303) - .2, W(304, "Quand") + .1, -17, 0, .15, .6); pose("chant", W(304, "moi") - .1, L(305), -22, 3, .3, .5); pose("boum", L(305) - .1, L(305) + 3.5, -20, 0, .01, 1.2); coup("poser", .12, W(306, "posé") + .1, -15, .4); pose("atelier", L(307) - .1, L(308) - .2, -23, 1.5, .3, .4)
        pose("coeur", L(308) - .4, W(309, "Sauvée"), -19, 0, .3, .05); [(balle(W(k, "Sauvée"), -10), pose("surprise", W(k, "Sauvée") + .1, W(k, "Sauvée") + d, -17, 0, .03, .5)) for k, d in ((308, .8), (309, 1.6))]; pose("ovation", h, L(312), -17, .9, .05, 2.5); balle(fin - .95, -13)
    return np.tanh(A)
