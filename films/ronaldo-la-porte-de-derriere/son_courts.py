"""Musique et ambiances des trois verticales : fond(n, phrases, durée, mot) -> piste stéréo."""
import pathlib, subprocess, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; MESSI = HERE.parent / "messi-le-doigt-vers-le-ciel"; SR = 48000
CHOIX = dict(ruelle=1, coups=2, porte_ouvre=2, porte_ferme=1, papier=2, village=2, enfants_foot=2, avion_cabine=1, stade=1, but=2, oh=1, papillons=1, aile=1, choc=1, vieille_tele=2, moscou=1, foule_80000=1, radio=2, hall=1, etreinte=1)
MES = dict(grave=1, montee=1, coeur=2, vent=1, nuit=2, mer=1)
DJO = dict(montagne=1, ovation=1)


def lire(f, a=0., d=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.4f}", *(["-t", f"{d:.4f}"] if d else []), "-i", str(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def fond(n, Q, fin, mot):
    N = int(fin * SR); A = np.zeros((N, 2), np.float32); L = lambda i: Q[i]["start"]; E = lambda i: Q[i]["end"]; W = lambda i, m: mot(Q[i], m)

    def pose(nom, a, b, db, saut=0., fi=.3, fo=.6, f=None):
        f = f or (HERE / f"audio/sons/{nom}_{CHOIX[nom]}.mp3" if nom in CHOIX else MESSI / f"audio/sons/{nom}_{MES[nom]}.mp3" if nom in MES else HERE.parent / f"djokovic-le-mur/audio/sons/{nom}_{DJO[nom]}.mp3"); x = lire(f, max(0, saut), max(.05, b - a)); s = np.arange(len(x)) / SR
        e = np.sqrt((x ** 2).mean(1)[:len(x) // 2400 * 2400].reshape(-1, 2400).mean(1)); g = 10 ** (db / 20) / np.sqrt((e[e > e.max() * .15] ** 2).mean())
        x *= (g * np.clip(s / fi, 0, 1) * np.clip((len(x) / SR - s) / fo, 0, 1))[:, None]; k = max(0, int(a * SR)); x = x[:N - k]; A[k:k + len(x)] += x

    def coup(nom, debut, t, db, dur=.45):
        x = lire(HERE / f"audio/sons/{nom}_{CHOIX[nom]}.mp3", debut - .012, dur); s = np.arange(len(x)) / SR; x *= (10 ** (db / 20) / np.abs(x).max() * np.clip(s / .003, 0, 1) * np.clip((dur - s) / (dur * .6), 0, 1))[:, None]; k = max(0, int((t - .012) * SR)); x = x[:N - k]; A[k:k + len(x)] += x
    m = lambda k, a, b, saut, db, fi=.4, fo=.4: pose(None, a, b, db, saut, fi, fo, HERE / f"musique/m{k}.mp3")
    frapper = lambda t, db=-8: [coup("coups", d, t + d - .48, db, .22 if d < .9 else .5) for d in (.48, .70, .94)]
    clac = lambda t, db=-11, dur=1.1: coup("porte_ferme", .56, t, db, dur)      # (morceau, de, à, début dans le morceau, niveau)
    a = L(max(Q)) - .25; m(4, a, fin, 60.5 if n == 3 else 0, -18, .05 if n == 3 else .3, .7); frapper(a + .35, -13)      # l'appel final : le thème le plus joyeux, et trois coups à la porte
    if n == 1:
        f0, e = W(105, "ferme"), W(111, "Et il la"); m(1, 0, L(104) - .2, 3, -20, .03, .6); m(2, L(104) - .3, f0, 52, -19, .4, .04); m(5, L(106) - .2, L(109), 6, -19, .6, .6); m(6, L(109) - .4, e - .1, 12, -19, .6, .15); m(6, e - .12, a + .3, 32.6, -18, .03, .6)
        pose("ruelle", 0, L(104), -20, 1, .05, .8); frapper(W(101, "frappent") + .1); pose("mer", W(103, "Il vient") - .2, W(103, "et il n'a") + .4, -26, 0, .4, .5); pose("porte_ouvre", L(104) - .1, L(104) + 2.6, -17, 0, .05, .5); pose("papier", W(104, "Elles donnent") - .1, W(104, "Elles donnent") + 2.6, -20, 0, .1, .5); clac(f0 + .08, -7); pose("vent", f0 + .2, L(106), -23, 0, .4, .5)
        pose("foule_80000", L(106) - .2, L(107) + .3, -20, 0, .2, 1.0); pose("vieille_tele", L(107), L(108), -28, 0, .4, .4); pose("radio", L(108) - .2, L(109), -23, 0, .3, .4); pose("hall", L(109) - .3, e + .3, -21, 1, .4, .6); [clac(W(110, "À chaque fois, on") + .5 * k, -14 - 2 * k, .4) for k in range(3)]; pose("etreinte", e - .1, e + 2.4, -19, 0, .05, .5)
        pose("ruelle", L(112) - .2, W(112, "Des années"), -22, 4, .3, .4); pose("hall", W(112, "Des années"), W(112, "Et vous"), -23, 5, .3, .5); pose("porte_ouvre", W(112, "Et vous"), W(112, "Et vous") + 2.6, -18, 0, .05, .5)
    if n == 2:
        m(1, 0, L(204) + .2, 55, -20, .03, .6); m(3, L(204) - .3, L(206) - .1, 36, -20, .6, .5); m(3, L(206) + .6, L(208) - .1, 60, -20, .6, .4); m(4, L(208) - .2, W(208, "Son père") + .1, 3, -19, .2, .3); m(5, L(209) - .4, a + .3, 0, -19, .5, .6)
        pose("grave", 0, 2.5, -20, 0, .01, 1.2); pose("village", 0, L(202), -23, 5, .1, .6); pose("mer", L(202) - .2, W(202, "Cristiano"), -23, 0, .4, .5); pose("enfants_foot", W(202, "Cristiano") - .1, L(204), -24, 1, .4, .8); pose("vent", W(204, "Mais il a") - .2, L(205), -24, 0, .5, .5); pose("montagne", L(205) - .2, L(206) - .1, -23, 0, .4, .4); pose("vieille_tele", L(205), L(206), -29, 0, .4, .4)
        clac(L(206) - .12, -9); pose("vent", L(206), L(207) - .1, -22, 2, .4, .5); pose("moscou", L(207) - .3, W(207, "Et il joue"), -23, 0, .4, .4); pose("stade", W(207, "Et il joue") - .2, L(208) - .1, -20, 1, .2, .5); pose("foule_80000", L(208) - .2, W(208, "Son père"), -19, 0, .2, .4); pose("vent", W(208, "Son père"), L(209), -23, 4, .3, .5); pose("vieille_tele", L(209) - .1, L(211), -25, 0, .3, .5); pose("montagne", L(210) - .2, W(210, "Et il fond"), -24, 3, .3, .5)
    if n == 3:
        b = W(310, "But"); m(4, 0, L(303) - .1, 25, -19, .03, .5); m(4, L(303) - .3, W(305, "un choc"), 2, -20, .5, .05); m(4, L(306) - .3, L(307), 33, -21, .5, .5); m(4, L(307) - .3, b - .1, 44.5, -19, .5, .1); m(4, b - .12, L(312), 60.6 - .1, -17, .02, .9); m(4, L(312) - .4, a + .3, 27, -20, .8, .6)
        pose("grave", 0, 2.5, -21, 0, .01, 1.2); pose("papillons", 0, L(303), -19, 1, .05, .6); pose("aile", W(301, "se pose") - .2, W(301, "se pose") + 2.2, -18, .8, .1, .4); pose("stade", L(303) - .3, W(305, "un choc"), -22, 1, .5, .03); pose("oh", W(304, "perdu"), W(304, "perdu") + 3, -21, 0, .1, 1.0); coup("choc", .05, W(305, "un choc"), -6, .5); pose("oh", W(305, "un choc") + .1, L(306), -18, 0, .05, 1.0)
        pose("ovation", L(306) - .1, L(307), -25, 2, .5, .8); pose("stade", L(307) - .3, b, -23, 2, .5, .05); pose("coeur", L(308) - .2, b - .1, -19, 0, .4, .05); pose("montee", b - 3.4, b - .1, -23, 0, .1, .05); pose("but", b, L(312) - .1, -12, 0, .02, 2.0); pose("papillons", L(312) - .3, fin, -26, 0, .6, .8)
    return np.tanh(A)
