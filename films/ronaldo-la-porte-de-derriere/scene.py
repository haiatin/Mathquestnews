"""LA PORTE DE DERRIÈRE : la vie de Cristiano Ronaldo, de la porte d'un restaurant de Lisbonne à la veille de son 1000e but. Horizontal 1920x1080.

Chaque scène est derrière une double porte d'une même façade. Entre les chapitres les portes se ferment et se rouvrent ; à la fin elles se ferment toutes, sauf une petite, jaune, en bas.
Tous les temps viennent de la voix : L(i) = début de la phrase i, E(i) = sa fin, W(i, "mot") = le mot prononcé.
"""
import json, pathlib
from decor import (CARTE, CASES, CREAM, GOLD, LOOK, OUVERT, PH, PW, RED, SEUIL, SOL, Battants, Bois, Calendrier, Cardio, Compteur, Dossard, Duo, Ecran, Facade, Halo, Image, Larme, Mille, Minutes, Nuee, Nuit, Poussiere,
                   Repere, Seuil, Suite, Tableau, Terrain, Tirage, Titre, Voile)
from engine import Film, GeoMap, Route, Stamp, XMarker

FICHE = pathlib.Path(__file__).parent / "reelles.json"
R = {r["id"]: r for r in json.loads(FICHE.read_text())} if FICHE.exists() else {}


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look=LOOK); film.fade_in, film.fade_out = 0.0, 1.0
    add, cue, plans, cles, lum, lieux, textes = film.add, film.cue, [], {}, {}, [], []

    def plan(t, at, z0, z1=None, dx0=0, dy0=0, dx1=None, dy1=None, go=0.6, libre=False):
        """À t la caméra quitte le plan précédent ; à t + go elle est en place, puis dérive doucement jusqu'au plan suivant."""
        x, y = CASES[at] if isinstance(at, str) else at; lieux.append((t, at))
        z1, dx1, dy1 = z1 or z0, dx0 if dx1 is None else dx1, dy0 if dy1 is None else dy1
        if isinstance(at, str) and not libre:                      # la caméra ne montre jamais le bord du panneau
            garde = lambda d, demi, vue: max(-max(0, demi - vue), min(max(0, demi - vue), d))
            dx0, dy0, dx1, dy1 = garde(dx0, PW / 2, 1955 / z0), garde(dy0, PH / 2, 1112 / z0), garde(dx1, PW / 2, 1955 / z1), garde(dy1, PH / 2, 1112 / z1)
        plans.append((t, go, (x + dx0, y + dy0, z0, 0), (x + dx1, y + dy1, z1, 0)))

    vers = lambda fx, fy: dict(dx1=(fx - .5) * PW, dy1=(fy - .5) * PH)      # finir le mouvement sur un point du panneau
    sur = lambda fx, fy: dict(dx0=(fx - .5) * PW, dy0=(fy - .5) * PH)       # le commencer dessus

    def titre(nom, txt, dx, dy, size, t, t_out=None, **k):
        x, y = CASES[nom]; o = add(Titre(txt, x + dx, y + dy, size, t, t_out, **k)); textes.append((nom, o)); return o

    def compte(nom, v, dx, dy, size, t, leg, t_out=None, dur=.8, rgb=GOLD, **k):
        x, y = CASES[nom]; o = add(Compteur(x + dx, y + dy, size, v, t, dur=dur, caption=leg, rgb=rgb, t_out=t_out, **k)); textes.append((nom, o)); return o

    def poudre(nom, n=26, or_=False):
        add(Poussiere(CASES[nom], sum(map(ord, nom)), n=n, or_=or_))

    def maquette(nom, cy=.5, voile=150):
        add(Image(nom, CASES[nom], cy, voile)); poudre(nom)

    def anime(nom, *plages, or_=False):
        """Un panneau qui bouge : (instant, source, première image, joue, fondu)."""
        add(Suite(CASES[nom], [(*q, *(0, True, 0)[len(q) - 2:]) for q in plages], voile=150)); poudre(nom, 54 if or_ else 26, or_)

    def photo(nom, cle, cy=.5, voile=150):
        """Vraie photo plein cadre (cle = son nom dans reelles.json)."""
        add(Image(cle, CASES[nom], cy, voile)); assert cle in R, cle

    def tirage(nom, cle, dx, dy, w, rot, t, annee, fs=70):
        """Vraie photo sur un tirage à bord blanc, posé sur du bois."""
        x, y = CASES[nom]; add(Bois(CASES[nom])); assert cle in R, cle; return add(Tirage(cle, x + dx, y + dy, w, rot, t, annee, "", fs))

    def halo(nom, fx, fy, r, t, t_out=None, **k):
        return add(Halo(CASES[nom], fx, fy, r, t, t_out, **k))

    def passage(a, b, t0, t1):
        """Changement de chapitre : les portes se ferment sur a, et s'ouvrent sur b à t1. Renvoie l'instant où la caméra entre."""
        tc = t1 - .22; lieux.append((t0 - .1, "portes")); cles.setdefault(a, [(-1, OUVERT)]).extend([(t0, OUVERT), (t0 + .5, 0), (tc + .1, 0), (tc + .101, OUVERT)]); cue("impact", t0 + .47, .75)
        cles.setdefault(b, [(-1, OUVERT)]).extend([(tc - .101, OUVERT), (tc - .1, 0), (t1, 0), (t1 + .75, OUVERT)])
        plan(t0 - .05, a, .88, .86, go=.5, libre=True); plan(tc, b, .86, .88, go=.02, libre=True); return t1 - .05

    # ---------------------------------------------------------------- les trois cartes
    def carte(nom):
        d = doc.map(nom); f = d["frame"]; K = max((PW + 150) / (f[2] - f[0]), (PH + 150) / (f[3] - f[1])); x, y = CASES[nom]
        return add(GeoMap(d, K, (x - (f[0] + f[2]) / 2 * K, y - (f[1] + f[3]) / 2 * K), look=CARTE, relief_tile=2600))

    add(Facade()); atl, eur, ori = carte("atlantique"), carte("europe"), carte("orient")
    rel = lambda nom, p: (p[0] - CASES[nom][0], p[1] - CASES[nom][1])      # décalage d'une ville dans son panneau
    fun, lis = atl.place("Funchal"), atl.place("Lisbonne"); (fx, fy), (lx, ly) = rel("atlantique", fun), rel("atlantique", lis)
    V = {n: eur.place(n) for n in ("Lisbonne", "Manchester", "Moscou", "Paris")}; O = {n: ori.place(n) for n in ("Lisbonne", "Manchester", "Riyad")}

    def ville(p, nom, t, side="right", size=1.7, t_out=None, haut=0):
        add((Repere if haut else XMarker)(*p, nom, t, t_out, side=side, size=size, label_size=92)).haut = haut

    # ================================================================ 1. La porte
    frappe = W(1, "frappent") - .45
    anime("porte", (-1, "frappe", 0, False), (frappe, "frappe"), (L(26) - .5, "ouvre", 0, False), (L(26) - .15, "ouvre"))
    plan(-1, "porte", 1.75, 1.10, **sur(.47, .64), **vers(.49, .58), go=.9); cue("impact", .02, .7)
    plan(L(2) - .3, "porte", 1.45, 1.62, **sur(.50, .62), **vers(.52, .64), go=.7)
    maquette("timide")
    plan(L(3) - .45, "timide", 1.0, 1.12, **vers(.56, .47), go=.55); halo("timide", .715, .48, .17, W(3, "reste") - .1, a=.62)
    titre("timide", "12 ANS", -900, -330, 340, W(3, "douze") - .1, t_out=L(5), rgb=GOLD, hit=.5)
    photo("face26", "portugal11", .25)
    plan(L(4) - .5, "face26", 1.0, 1.06, dx1=-40, dy1=-30, go=.5)
    compte("face26", 670_000_000, -1090, -260, 300, W(4, "six cent") - .15, "ABONNÉS", dur=1.0, cap=120, t_out=L(5) + .2)
    maquette("poignee")
    plan(L(5) - .5, "poignee", 1.04, 1.30, **vers(.60, .42), go=.6)
    maquette("ouverte")
    plan(W(5, "Ni les femmes") - .35, "ouverte", 1.75, 1.95, **sur(.47, .50), **vers(.47, .48), go=.6)
    maquette("barriere")
    plan(L(6) - .3, "barriere", 1.0, 1.10, dy1=40, go=.6)
    plan(W(6, "Et maintenant") - .25, "barriere", 1.55, 1.75, **sur(.49, .60), **vers(.49, .60), go=.8)
    titre("barriere", "LA PORTE", 0, -130, 640, E(6) + .78, L(7), rgb=GOLD, hit=.9); titre("barriere", "DE DERRIÈRE", 0, 440, 480, E(6) + 1.0, L(7), rgb=CREAM)
    tc = passage("barriere", "atlantique", E(6) + .25, L(7) - .25)

    # ================================================================ 2. L'île
    plan(tc, "atlantique", 1.0, 1.50, dx1=fx + 250, dy1=fy - 40, go=.85)
    ville(fun, "FUNCHAL", W(7, "Founchal") - .2, size=1.3); add(Titre("5 FÉVRIER 1985", fun[0] + 430, fun[1] - 530, 260, W(7, "cinq") - .1, L(8), rgb=GOLD, hit=.5))
    add(Titre("ÎLE DE MADÈRE", fun[0] + 430, fun[1] - 290, 165, W(7, "sur l'île") - .1, L(8)))
    maquette("metiers")
    plan(L(8) - .45, "metiers", 1.55, 1.65, **sur(.22, .50), **vers(.22, .52), go=.6)
    plan(W(8, "Son père") - .3, "metiers", 1.55, 1.68, **sur(.76, .56), **vers(.76, .57), go=.8)
    maquette("chambre")
    plan(L(9) - .4, "chambre", 1.0, 1.05, go=.6)
    compte("chambre", 4, -1480, 130, 640, L(9) + .05, "ENFANTS", dur=.25, cap=130); compte("chambre", 1, 1480, 130, 640, W(9, "Une seule") - .05, "CHAMBRE", dur=.1, cap=130, rgb=CREAM)
    maquette("materiel")
    plan(L(10) - .45, "materiel", 1.0, 1.14, **vers(.56, .52), go=.6)
    titre("materiel", "ANDORINHA", 0, -650, 250, W(10, "Andori") - .1, rgb=GOLD)
    plan(W(10, "C'est là") - .3, "materiel", 1.70, 1.85, **sur(.66, .56), **vers(.66, .55), go=.8)
    maquette("chaussures")
    plan(L(11) - .45, "chaussures", 1.0, 1.22, **vers(.50, .56), go=.6)
    titre("chaussures", "7 ANS", -1080, -420, 320, W(11, "sept ans") - .1, rgb=GOLD, hit=.4)
    maquette("touche")
    plan(L(12) - .45, "touche", 1.0, 1.06, go=.6)
    plan(W(12, "Son père") - .35, "touche", 1.65, 2.10, **sur(.65, .46), **vers(.652, .46), go=1.0); halo("touche", .652, .465, .10, W(12, "Tout seul") - .2)
    anime("gradins", (-1, "gradins", 0, False), (L(14) - .5, "gradins"))
    plan(L(13) - .5, "gradins", 1.05, 1.12, **vers(.48, .54), go=.7)
    plan(W(13, "il voit") - .2, "gradins", 1.42, 1.50, **sur(.48, .54), go=.8)
    plan(L(14) - .15, "gradins", 1.55, 1.95, **sur(.47, .55), **vers(.47, .53), go=.6)
    tc = passage("gradins", "atlantique", E(14) + .25, L(15) - .25)

    # ================================================================ 3. Les lunettes noires
    plan(tc, "atlantique", 1.12, 1.24, dx0=(fx + lx) / 2 + 180, dy0=(fy + ly) / 2 - 20, go=.85)
    add(Route(fun, lis, L(15) + .7, dur=2.2, bend=-.18, width=22, rgb=GOLD)); ville(lis, "LISBONNE", W(15, "Lisbonne") - .9, size=1.4)
    add(Titre("12 ANS", fun[0] + 20, lis[1] + 210, 330, L(15) + .1, W(16, "Seul") - .3, rgb=GOLD, hit=.4)); add(Titre("3 JOURS À L'ESSAI", fun[0] + 60, lis[1] + 440, 165, W(15, "trois") - .1, W(16, "Seul") - .3))
    plan(L(16) - .2, "atlantique", 1.55, 1.75, dx0=fx + 330, dy0=fy - 60, go=.9); add(Titre("SEUL", fun[0] + 780, fun[1] - 260, 420, W(16, "Seul") - .05, L(17) + .2, rgb=CREAM, hit=.6))
    maquette("lunettes")
    plan(L(17) - .45, "lunettes", 1.0, 1.10, **vers(.50, .50), go=.6)
    plan(W(17, "des lunettes") - .5, "lunettes", 1.62, 1.72, **sur(.50, .40), **vers(.50, .40), go=.8)
    maquette("larme"); add(Larme(CASES["larme"], [(.398, .612), (.398, .655), (.403, .70), (.416, .75), (.440, .80), (.462, .835)], W(18, "les larmes") - .2))
    plan(L(18) - .5, "larme", 1.10, 1.62, **sur(.46, .50), **vers(.44, .60), go=.6)
    maquette("hublot")
    plan(W(18, "Il emporte") - .35, "hublot", 1.0, 1.42, **vers(.62, .44), go=.6)
    maquette("dortoir")
    plan(L(19) - .55, "dortoir", 1.0, 1.50, **vers(.46, .55), go=.7); ombre = lambda nom, t, dur, a, t_out=None, z=8: setattr(add(Voile(CASES[nom], t, dur, a, t_out)), "z", z)
    add(Calendrier(CASES["calendrier"], L(20) - .35, W(20, "tous les quatre") - .15))
    plan(L(20) - .4, "calendrier", 1.0, 1.05, go=.5)
    for k in range(3): cue("pop", W(20, "tous les quatre") - .1 + .32 * k, .6)
    maquette("ombre")
    plan(L(21) - .45, "ombre", 1.0, 1.06, go=.6)
    plan(W(21, "Mais") - .2, "ombre", 1.12, 1.30, dy0=60, **vers(.50, .64), go=.9)
    titre("ombre", "« DOMMAGE QU'IL", -870, -130, 165, W(21, "Dommage") - .1); titre("ombre", "SOIT SI PETIT »", 870, -130, 165, W(21, "soit si") - .1, rgb=GOLD, hit=.5)
    anime("lampadaire", (-1, "lampadaire", 0, False), (L(22) + .2, "lampadaire"))
    plan(L(22) - .55, "lampadaire", 1.10, 1.50, **vers(.60, .58), go=.7)
    tc = passage("lampadaire", "poches", E(22) + .3, L(23) - .25)

    # ================================================================ 4. Ce qui reste
    maquette("poches")
    plan(tc, "poches", 1.0, 1.22, **vers(.50, .44), go=.85)
    maquette("ruelle")
    plan(L(24) - .45, "ruelle", 1.0, 1.08, **vers(.50, .48), go=.6)
    plan(W(24, "il va à") - .5, "ruelle", 1.75, 2.15, **sur(.53, .68), **vers(.53, .68), go=1.0)
    maquette("poing")
    plan(L(25) - .45, "poing", 1.0, 1.16, **vers(.46, .50), go=.5)
    titre("poing", "« IL VOUS RESTE", 540, -620, 230, L(25) - .05, t_out=L(26) - .5); titre("poing", "DES HAMBURGERS ? »", 540, -370, 230, W(25, "des ham") - .1, t_out=L(26) - .5, rgb=GOLD)
    for k in range(3): film.shake(E(25) + .22 + .24 * k, 9, .16)
    plan(L(26) - .5, "porte", 1.30, 1.42, **sur(.49, .52), **vers(.50, .52), go=.4)
    plan(W(26, "Il y a") - .2, "ouverte", 1.42, 1.60, **sur(.48, .52), **vers(.48, .50), go=.7)
    maquette("paquet")
    plan(W(26, "Elles donnent") - .3, "paquet", 1.0, 1.10, **vers(.50, .48), go=.6)
    plan(L(27) - .3, "paquet", 1.10, 1.28, **sur(.50, .48), **vers(.48, .46), go=.6)
    titre("paquet", "PRESQUE TOUS LES SOIRS", 0, -690, 240, W(27, "presque") - .1)
    plan(W(27, "Et lui") - .35, "timide", 1.16, 1.42, **sur(.62, .46), **vers(.70, .44), go=.7)
    noir = W(28, "ferme") + .05
    anime("eteinte", (-1, "@porte"), (noir, "@eteinte", 0, False, .25)); add(Voile(CASES["eteinte"], noir, .2, .30)).z = 9
    plan(L(28) - .5, "eteinte", 1.14, 1.24, **sur(.50, .52), go=.7); cue("impact", noir, .6)
    titre("eteinte", "EDNA", 0, 60, 760, W(28, "Edna") - .05, rgb=GOLD, hit=.5); add(Voile(CASES["eteinte"], W(28, "Il ne lui") - .2, 1.4, .62)).z = 10
    plan(W(28, "Il ne lui") - .1, "eteinte", 1.24, 1.38, **sur(.50, .50), go=1.2)

    # ================================================================ 5. Le cœur
    las = W(31, "au laser"); add(Cardio(CASES["ecg"], [(-1, 168), (las + .9, 62)], (las - .1, las + .8)))
    plan(L(29) - .7, "ecg", 1.0, 1.06, go=.8)
    titre("ecg", "15 ANS", -1180, -640, 360, L(29) + .1, t_out=L(30), rgb=GOLD, hit=.4)
    maquette("hopital")
    plan(L(30) - .45, "hopital", 1.09, 1.42, **vers(.40, .56), go=.6)
    plan(L(31) - .4, "ecg", 1.0, 1.10, dx1=60, go=.6)
    titre("ecg", "SORTI LE JOUR MÊME", -380, -700, 230, W(31, "Il sort") - .1, t_out=W(31, "Quelques") - .1); titre("ecg", "DE RETOUR À L'ENTRAÎNEMENT", -250, -700, 230, W(31, "Quelques") + .1, rgb=GOLD)
    maquette("evanouie")
    plan(L(32) - .4, "evanouie", 1.0, 1.06, go=.6)
    titre("evanouie", "17 ANS", 0, -720, 300, L(32) + .1, t_out=W(32, "Dans les") - .1, rgb=GOLD, hit=.4)
    plan(W(32, "sa mère") - .35, "evanouie", 1.60, 1.90, **sur(.50, .58), **vers(.50, .60), go=.9); film.shake(W(32, "s'évanouit"), 12, .4)
    add(Terrain(CASES["score03"], "LISBONNE, 6 AOÛT 2003", L(33) + .35, W(33, "trois à") - .25))
    titre("score03", "SPORTING", -1200, 720, 240, L(33) + .3); titre("score03", "MANCHESTER", 1200, 720, 240, W(33, "Manech") - .1); titre("score03", "3 – 1", 0, 190, 560, W(33, "trois à") - .15, rgb=GOLD, hit=.7)
    plan(L(33) - .45, "score03", 1.0, 1.06)
    a, b = rel("europe", V["Lisbonne"]), rel("europe", V["Manchester"])
    plan(L(34) - .45, "europe", 1.30, 1.42, dx0=(a[0] + b[0]) / 2 + 250, dy0=(a[1] + b[1]) / 2, go=.7)
    ville(V["Lisbonne"], "LISBONNE", L(34) - .1, size=1.3, t_out=L(35)); ville(V["Manchester"], "MANCHESTER", W(34, "Manech") - .2, size=1.3, t_out=L(35)); add(Route(V["Lisbonne"], V["Manchester"], W(34, "Six jours") - .1, dur=1.4, bend=.2, width=22, t_out=L(35), rgb=GOLD))
    add(Titre("18 ANS", CASES["europe"][0] + (a[0] + b[0]) / 2 + 1130, V["Manchester"][1] + 420, 340, W(34, "dix-huit") - .1, L(35), rgb=GOLD, hit=.4)); add(Titre("6 JOURS PLUS TARD", CASES["europe"][0] + (a[0] + b[0]) / 2 + 1130, V["Manchester"][1] + 680, 165, W(34, "Six jours") - .1, L(35)))
    maquette("maillot"); add(Dossard(CASES["maillot"][0] - 30, CASES["maillot"][1] + 40, 340, W(35, "vingt") - .15, W(35, "On lui") - .05, W(35, "sept") - .1)); cue("impact", W(35, "sept") - .08, .8)
    plan(L(35) - .4, "maillot", 1.15, 1.75, **sur(.49, .52), go=.5)
    tc = passage("maillot", "camera", E(35) + .2, L(36) - .2)

    # ================================================================ 6. La chaise vide
    anime("camera", (-1, "camera", 0, False), (W(36, "Devant") - .3, "camera"))
    plan(tc, "camera", 1.0, 1.10, **vers(.52, .50), go=.85)
    titre("camera", "ÉTÉ 2004", 1150, -560, 300, L(36) + .1, t_out=W(36, "son père"), rgb=GOLD)
    plan(W(36, "Devant") - .2, "camera", 1.50, 1.80, **sur(.54, .55), **vers(.51, .55), go=1.0)
    add(Tableau(CASES["euro04"], "FINALE DE L'EURO · LISBONNE, 4 JUILLET 2004", []))
    plan(L(37) - .45, "euro04", 1.0, 1.05, go=.5)
    titre("euro04", "PORTUGAL", -1230, 130, 270, W(37, "Portugal") - .1); titre("euro04", "GRÈCE", 1230, 130, 270, W(37, "Grèce") - .1); titre("euro04", "0 – 1", 0, 190, 560, W(37, "perd") - .05, rgb=RED, hit=.6)
    maquette("pleurs")
    plan(W(37, "Cristiano") - .35, "pleurs", 1.0, 1.60, **vers(.51, .55), go=.6)
    titre("pleurs", "19 ANS", -980, -250, 330, W(37, "dix-neuf") - .1, t_out=W(37, "Il pleure"), rgb=GOLD, hit=.4)
    m = rel("europe", V["Moscou"]); ville(V["Moscou"], "MOSCOU", L(38) + .5, side="left", size=1.5, t_out=L(39))
    plan(L(38) - .55, "europe", 1.39, 1.46, dx0=m[0] - 340, dy0=m[1] + 190, go=.9)
    add(Titre("SEPTEMBRE 2005", V["Moscou"][0] - 330, V["Moscou"][1] + 430, 230, L(38) + .2, L(39), rgb=GOLD))
    maquette("chaises")
    plan(W(38, "Son entr") - .3, "chaises", 1.0, 1.20, **vers(.54, .52), go=.7)
    anime("vide", (-1, "@vide"), (L(45), "@touche"), (W(46, "il manque") - .15, "@vide", 0, False, 1.1))
    plan(L(39) - .7, "vide", 2.10, 1.32, **sur(.53, .78), **vers(.51, .60), go=.9); halo("vide", .53, .80, .13, L(39) - .6, t_out=W(39, "Il en était"), a=.66, dur=.3)
    titre("vide", "52 ANS", 640, 560, 230, W(39, "cinquante") - .1, t_out=W(39, "Il avait fait"), rgb=GOLD)
    plan(L(40) - .55, "chaises", 1.25, 1.38, **sur(.58, .55), **vers(.60, .55), go=.8)
    x = 250; titre("chaises", "« AUJOURD'HUI, JE NE PEUX RIEN", x, -490, 150, L(40), t_out=W(40, "Demain") - .15); titre("chaises", "FAIRE POUR LUI.", x, -310, 190, W(40, "faire pour") - .1, t_out=W(40, "Demain") - .15)
    titre("chaises", "DEMAIN, JE JOUE.", x, -400, 260, W(40, "Demain") - .05, t_out=W(40, "Et après") - .1, rgb=GOLD, hit=.5); titre("chaises", "ET APRÈS, JE PARS. »", x, -400, 210, W(40, "Et après") + .05)
    add(Tableau(CASES["match90"], "RUSSIE – PORTUGAL · 7 SEPTEMBRE 2005", [])); add(Minutes(CASES["match90"][0], CASES["match90"][1] + 330, 860, 90, L(41) - .3, dur=1.5, caption="TOUT LE MATCH", rgb=GOLD, cap=190, t_out=L(42) + .2))
    plan(L(41) - .55, "match90", 1.0, 1.06, go=.45)
    tc = passage("match90", "vitrine", E(41) + .55, L(42) - .2)

    # ================================================================ 7. Tout gagner
    maquette("vitrine")
    plan(tc, "vitrine", 1.0, 1.42, **vers(.49, .52), go=.85)
    photo("celtic08", "celtic08", .12)
    plan(L(43) - .4, "celtic08", 1.0, 1.06, dx1=-40, go=.5)
    titre("celtic08", "2008", 950, -250, 620, L(43), rgb=GOLD, hit=.6)
    tirage("united09", "united09", -1050, -60, 1180, -2, W(43, "La Ligue") - .3, "MANCHESTER, 2009", fs=62)
    plan(W(43, "La Ligue") - .55, "united09", 1.0, 1.05, go=.5)
    titre("united09", "LIGUE DES CHAMPIONS", 690, -420, 250, W(43, "La Ligue") - .05, hit=.4); titre("united09", "BALLON D'OR", 690, -60, 350, W(43, "Le Ballon") - .1, rgb=GOLD, hit=.5); titre("united09", "23 ANS", 690, 400, 380, W(43, "vingt-trois") - .1, hit=.4)
    tirage("madrid09", "madrid10", 900, -60, 1480, 1.8, L(44) - .1, "REAL MADRID, 2010", fs=62)
    plan(L(44) - .45, "madrid09", 1.0, 1.06, dy1=-20)
    titre("madrid09", "REAL MADRID", -870, -560, 300, W(44, "Réal" if "réal" in doc.seg[44]["vo"].lower() else "Real") - .1, rgb=GOLD); titre("madrid09", "LE TRANSFERT LE PLUS CHER", -870, -330, 150, W(44, "le prix") - .1)
    compte("madrid09", 80_000, -870, 330, 560, W(44, "quatre-vingt") - .15, "PERSONNES POUR LE VOIR", dur=1.0, cap=130)
    tirage("ballonor", "madrid11", 780, -40, 1380, -1.6, L(45) - .3, "MADRID, 2011", fs=58)
    plan(L(45) - .45, "ballonor", 1.0, 1.08, dy1=-30)
    compte("ballonor", 5, -900, 130, 860, L(45) - .02, "BALLONS D'OR", dur=.3, cap=150)
    tirage("ligue18", "madrid18", -1050, -60, 1130, 2, W(45, "Cinq Ligues") - .3, "MADRID, 27 MAI 2018", fs=58)
    plan(W(45, "Cinq Ligues") - .45, "ligue18", 1.0, 1.05, go=.45)
    compte("ligue18", 5, 760, 130, 860, W(45, "Cinq Ligues") - .05, "LIGUES DES CHAMPIONS", dur=.3, cap=150)
    plan(L(46) - .5, "vide", 1.02, 1.20, **vers(.55, .54), go=.8)
    plan(W(46, "il manque") - .1, "vide", 1.25, 1.60, **sur(.55, .55), **vers(.55, .60), go=1.4)
    tc = passage("vide", "europe", E(46) + .25, L(47) - .2)

    # ================================================================ 8. Le papillon
    p = rel("europe", V["Paris"]); ville(V["Paris"], "PARIS", L(47) + .9, size=1.5, t_out=L(48))
    plan(tc, "europe", 1.30, 1.60, dx0=p[0] + 250, dy0=p[1], go=.85)
    add(Titre("10 JUILLET 2016", V["Paris"][0] + 300, V["Paris"][1] - 320, 260, L(47) + .05, W(47, "Contre"), rgb=GOLD, hit=.5)); add(Titre("FINALE DE L'EURO", V["Paris"][0] + 300, V["Paris"][1] + 360, 200, W(47, "finale") - .1, W(47, "Contre")))
    maquette("papillons"); add(Nuee(CASES["papillons"], 46, W(49, "Il y a des") - .8)); add(Nuee(CASES["papillons"], 9, L(47), seed=9, taille=(20, 40)))
    plan(W(47, "Contre") - .35, "papillons", 1.0, 1.10, dy1=40, go=.7)
    titre("papillons", "FRANCE – PORTUGAL", 0, 260, 260, W(47, "France") - .1, t_out=L(48) - .3)
    titre("papillons", "MINUTE 8", 0, 200, 380, L(48) - .05, t_out=W(48, "au genou") + .1, rgb=GOLD, hit=.5)
    plan(L(48) - .3, "papillons", 1.35, 1.45, **sur(.50, .58), go=.6); film.shake(W(48, "choc") - .05, 34, .55); cue("impact", W(48, "choc") - .05, 1.0)
    anime("papillon", (-1, "papillon", 0, False), (L(50) + .1, "papillon"))
    plan(W(48, "Il essaie") - .4, "papillon", 1.75, 1.90, **sur(.40, .68), **vers(.42, .66), go=.6)
    plan(L(49) - .45, "papillons", 1.60, 1.45, **sur(.50, .32), **vers(.50, .36), go=.8)
    plan(W(49, "Il y a des") - .3, "papillons", 1.02, 1.14, **vers(.50, .44), go=1.0)
    plan(L(50) - .4, "papillon", 1.0, 1.30, **vers(.55, .42), go=.6)
    plan(W(50, "Un pap") - .25, "papillon", 2.0, 2.35, **sur(.545, .33), **vers(.54, .36), go=1.1)
    anime("civiere", (-1, "civiere", 0, False), (L(51) - .2, "civiere"))
    plan(L(51) - .5, "civiere", 1.0, 1.12, **vers(.49, .53), go=.6)
    titre("civiere", "MINUTE 25", 0, -570, 300, L(51), rgb=GOLD, hit=.4)
    maquette("main")
    plan(L(52) - .45, "main", 1.0, 1.14, **vers(.52, .48), go=.6)
    titre("main", "EDER", 760, -150, 420, W(52, "Édère") - .1, t_out=W(52, "Ronaldo") + .2, rgb=GOLD, hit=.5)
    plan(W(52, "Ronaldo") - .3, "main", 1.50, 1.70, **sur(.54, .40), **vers(.54, .38), go=.9)
    anime("coupe", (-1, "@coupe"), or_=True)
    plan(L(53) - .45, "coupe", 1.0, 1.10, dy1=-20, go=.5)
    titre("coupe", "1 – 0", -1180, -240, 520, W(53, "marque") - .1, t_out=W(53, "Le Portugal") - .1, hit=1.0); titre("coupe", "MINUTE 109", 1120, -290, 240, W(53, "marque") + .1, t_out=W(53, "Le Portugal") - .1, rgb=GOLD)
    plan(W(53, "Le Portugal") - .3, "coupe", 1.35, 1.70, **sur(.50, .52), **vers(.50, .44), go=.9)
    plan(L(54) - .55, "atlantique", 1.50, 1.70, dx0=fx + 250, dy0=fy, go=.8)
    maquette("aeroport")
    plan(W(54, "l'aéroport") - .1, "aeroport", 1.0, 1.06, go=.6)
    plan(W(54, "Celui") - .25, "hublot", 1.15, 1.40, **sur(.55, .48), **vers(.60, .44), go=.7)
    tc = passage("hublot", "ecran", E(54) + .2, L(55) - .2)

    # ================================================================ 9. La vidéo
    maquette("ecran"); add(Ecran(CASES["ecran"], [(.522, .222), (.803, .207), (.803, .538), (.522, .527)], "camera", L(55) + .3))
    plan(tc, "ecran", 1.0, 1.10, **vers(.53, .48), go=.85)
    titre("ecran", "2019", -1350, -520, 380, L(55) + .1, t_out=W(55, "on lui") + .2, rgb=GOLD, hit=.4)
    plan(L(56) - .4, "ecran", 2.20, 2.75, **sur(.66, .37), **vers(.665, .37), go=1.1)
    plan(L(57) - .5, "ecran", 1.30, 1.75, **sur(.50, .48), **vers(.40, .48), go=1.0)
    maquette("table")
    plan(L(58) - .5, "table", 1.03, 1.10, **vers(.50, .53), go=.7)
    plan(W(58, "Je veux") - .35, "table", 1.28, 1.38, **sur(.50, .55), **vers(.50, .56), go=.9)
    titre("table", "« JE VEUX LES INVITER", 40, -430, 185, W(58, "Je veux") - .1); titre("table", "À DÎNER »", 40, -220, 230, W(58, "à dîner") - .1, rgb=GOLD, hit=.4)
    maquette("radio")
    plan(L(59) - .45, "radio", 1.06, 1.16, **vers(.44, .54), go=.7)
    plan(W(59, "Son propre") - .35, "radio", 1.60, 1.72, **sur(.78, .54), **vers(.80, .54), go=.9)
    tc = passage("radio", "bougies", E(59) + .2, L(60) - .2)

    # ================================================================ 10. On le dit fini
    maquette("bougies")
    plan(tc, "bougies", 1.0, 1.28, **vers(.505, .55), go=.85)
    titre("bougies", "2022", -1130, -560, 270, L(60) + .1, t_out=W(60, "Il garde"), rgb=CREAM)
    plan(W(60, "Je leur") - .35, "bougies", 1.75, 2.0, **sur(.50, .58), **vers(.50, .60), go=1.0)
    a, b = rel("orient", O["Manchester"]), rel("orient", O["Riyad"])
    plan(L(61) - .6, "orient", 1.0, 1.06, dx0=0, dy0=0, go=.9)
    ville(O["Manchester"], "MANCHESTER", L(61) + .2, size=1.4, t_out=L(62)); ville(O["Riyad"], "RIYAD", W(61, "Arabie") - .3, side="left", size=1.4, t_out=L(62), haut=300); add(Route(O["Manchester"], O["Riyad"], W(61, "Il part") - .1, dur=1.5, bend=-.2, width=24, t_out=L(62), rgb=GOLD))
    maquette("nassr23")
    plan(W(61, "Beaucoup") - .6, "nassr23", 1.0, 1.05, go=.5)
    add(Stamp("FINI ?", CASES["nassr23"][0] + 760, CASES["nassr23"][1], size=560, rot=-7, t_in=W(61, "fini") - .1, rgb=RED))
    add(Mille(CASES["mille"], [(L(62) + .1, 2.6, 899), (L(76) + .2, 2.2, 992)]))
    plan(L(62) - .5, "mille", 1.0, 1.05, go=.6)
    titre("mille", "39 ANS", -1180, -560, 330, W(62, "trente") - .1, t_out=W(62, "Je veux") - .75, rgb=CREAM)
    x, y = CASES["mille"]; add(Compteur(x + 760, y - 480, 400, 899, L(62) + .1, dur=2.6, caption="BUTS", t_out=L(63) + .2, rgb=GOLD, cap=130)); titre("mille", "« JE VEUX ARRIVER À 1000 »", -760, -560, 185, W(62, "Je veux") - .1, t_out=L(63) + .2)
    maquette("seul26")
    plan(L(63) - .45, "seul26", 1.0, 1.05)
    titre("seul26", "41 ANS", 560, 620, 420, W(63, "quarante") - .1, t_out=L(64) - .2, rgb=GOLD, hit=.4)
    for k, an in enumerate((2006, 2010, 2014, 2018, 2022, 2026)): titre("seul26", str(an), (.162 + .1356 * k - .5) * PW, -.315 * PH, 215, W(63, "six Coupes") - .25 + .14 * k, t_out=L(64) - .2, rgb=GOLD if an == 2026 else CREAM); cue("pop", W(63, "six Coupes") - .25 + .14 * k, .5)
    add(Tableau(CASES["score26"], "COUPE DU MONDE · 6 JUILLET 2026", []))
    titre("score26", "ESPAGNE", -1230, 130, 270, L(64) + .1); titre("score26", "PORTUGAL", 1230, 130, 270, W(64, "Portugal") - .1); titre("score26", "1 – 0", 0, 190, 560, W(64, "élimine") - .1, rgb=RED, hit=.6); titre("score26", "90 + 1", 0, 560, 300, W(64, "dans le temps") - .1, rgb=GOLD)
    plan(L(64) - .45, "score26", 1.0, 1.05)
    maquette("banc26")
    plan(L(65) - .35, "banc26", 1.0, 1.10, dy1=-30, go=.55)
    titre("banc26", "SEPTEMBRE 2026", 0, -640, 240, L(65) + .05, rgb=GOLD)
    maquette("vestiaire"); claque = W(65, "Il claque") + .15
    plan(W(65, "Il claque") - .25, "vestiaire", 1.35, 1.22, **sur(.57, .46), **vers(.56, .48), go=.4); film.shake(claque, 40, .6); cue("impact", claque, 1.1)
    maquette("plie")
    plan(L(66) - .5, "plie", 1.02, 1.10, **vers(.50, .53), go=.7)
    titre("plie", "5 NOVEMBRE 2026", 0, -690, 200, L(66) + .05, t_out=W(66, "Le jour"), rgb=CREAM)
    compte("plie", 234, -1130, 20, 480, W(66, "deux cent") - .1, "MATCHS", t_out=W(66, "Le jour"), dur=.7, cap=130, rgb=CREAM); compte("plie", 146, 1130, 20, 480, W(66, "cent quarante") - .1, "BUTS", t_out=W(66, "Le jour"), dur=.7, cap=130)
    plan(W(66, "Le jour") - .35, "plie", 1.26, 1.36, **sur(.49, .56), **vers(.49, .58), go=.9)
    titre("plie", "« LE JOUR EST VENU", -40, -420, 190, W(66, "Le jour") - .05); titre("plie", "DE RENDRE LE NUMÉRO 7 »", -40, -200, 190, W(66, "de rendre") - .1, rgb=GOLD)
    # les portes se ferment ; « Mais il reste une porte » : il ne reste que la lumière dessous
    lum["plie"] = [(-1, 1), (E(66) + .7, 1), (E(66) + 1.1, .10), (L(67) + .1, .10), (L(67) + 1.3, 1.25)]
    tc = passage("plie", "orient", E(66) + .25, L(68) - .35)

    # ================================================================ 11. L'aéroport
    a, b = rel("orient", O["Riyad"]), rel("orient", O["Lisbonne"])
    plan(tc, "orient", 1.06, 1.20, dx0=-60, dy0=0, dx1=-400, dy1=-60, go=.85)
    ville(O["Lisbonne"], "LISBONNE", W(68, "Lisbonne") - 1.0, size=1.5); add(Route(O["Riyad"], O["Lisbonne"], L(68) + .2, dur=2.2, bend=.2, width=24, rgb=GOLD)); add(Titre("NOVEMBRE 2025", CASES["orient"][0] - 420, CASES["orient"][1] + 560, 230, L(68) + .1, L(69), rgb=CREAM))
    maquette("hall")
    plan(L(69) - .4, "hall", 1.07, 1.14, **vers(.48, .54), go=.6)
    plan(W(69, "Un ami") - .3, "hall", 1.38, 1.50, **sur(.52, .62), **vers(.50, .62), go=.8)
    titre("hall", "« CRISTIANO, REGARDE ! »", 20, -260, 200, W(69, "Cristiano") - .1, rgb=GOLD)
    plan(L(70) - .45, "barriere", 1.03, 1.12, **vers(.48, .55), go=.6)
    plan(W(70, "C'est l'une") - .3, "barriere", 1.95, 2.15, **sur(.44, .58), **vers(.44, .58), go=.9); halo("barriere", .44, .58, .10, W(70, "C'est l'une"), t_out=L(71) - .4, a=.5)
    plan(L(71) - .25, "barriere", 1.60, 1.95, **sur(.46, .59), **vers(.45, .59), go=.5)      # elle s'approche…
    pas = W(71, "À chaque fois, on") - .1                                                        # … et chaque pas en arrière l'éloigne
    for k, z in enumerate((1.55, 1.24, 1.02)): plan(pas + .52 * k, "barriere", z, z * .985, **sur(.47, .58 - .02 * k), go=.20); cue("impact", pas + .52 * k + .1, .7)
    add(Duo(CASES["duo"], [("timide", .675, .50, .36, L(72) - .3), ("barriere", .45, .56, .36, W(72, "Maintenant") - .15)]))
    plan(L(72) - .45, "duo", 1.0, 1.05, go=.5)
    titre("duo", "AVANT", -1560, -760, 190, L(72) + .05, rgb=GOLD); titre("duo", "MAINTENANT", 1000, -800, 220, W(72, "Maintenant") - .05, rgb=GOLD, hit=.5)
    plan(L(73) - .5, "barriere", 2.05, 2.40, **sur(.44, .57), **vers(.44, .56), go=.7); halo("barriere", .44, .57, .10, L(73) - .3, a=.6)
    ti = W(74, "Et il la") - .35
    plan(L(74) - .4, "hall", 1.85, 2.0, **sur(.47, .54), **vers(.47, .53), go=.6)
    anime("etreinte", (-1, "etreinte", 0, False), (ti, "etreinte"))
    plan(ti, "etreinte", 1.0, 1.72, **vers(.475, .46), go=.45)
    plan(L(75) - .45, "etreinte", 1.75, 1.95, **sur(.56, .70), **vers(.55, .70), go=1.0)
    plan(L(76) - .5, "mille", 1.0, 1.04, go=.7)
    add(Compteur(x + 760, y - 480, 400, 992, L(76) - .1, dur=2.5, caption="BUTS", rgb=GOLD, cap=130, start=899, t_out=L(77))); titre("mille", "FIN 2026", -900, -520, 330, L(76), t_out=W(76, "Il en veut") - .1)
    plan(W(76, "Il en veut") - .3, "mille", 1.9, 2.25, dx0=1000, dy0=560, dx1=1060, dy1=590, go=.9); titre("mille", "IL EN MANQUE 8", 1130, 875, 140, W(76, "Il en veut") + .05, rgb=CREAM)

    # ---------------------------------------------------------------- la façade : tout s'éteint, sauf une porte
    add(Seuil(SEUIL, [(-1, "seuil", 0, False, 0), (W(79, "a ouvert") - .5, "seuil", 0, True, 0)]))
    tr = L(77) - .55
    plan(tr, (0, 1700), .0790, .0775, go=1.9, libre=True)
    ordre = sorted(CASES.items(), key=lambda q: -((q[1][0] / 1.5) ** 2 + (q[1][1] - SOL) ** 2)); d0, d1 = L(78) - .55, W(78, "celles") - .1
    for i, (n, p) in enumerate(ordre):
        t = d0 + (d1 - d0) * (i / (len(ordre) - 1)) ** .82
        k = cles.get(n, [(-1, OUVERT)]); add(Battants(p, k + [(t, OUVERT), (t + .42, 0)], lum.get(n, [(-1, 1)]) + [(t + .5, 1), (t + 1.1, 0)]))
        if i % 6 == 0: cue("pop", t + .38, .35)
    add(Nuit(d0 + .2, d1 - d0 + .6, .55))
    plan(L(79) - .95, SEUIL, .95, 1.50, dx0=-60, dy0=-60, dx1=-50, dy1=-130, go=1.9, libre=True)
    add(Titre("ÉCRIVEZ", SEUIL[0] - 870, SEUIL[1] - 250, 172, E(79) + .15, rgb=GOLD)); add(Titre("SON PRÉNOM", SEUIL[0] - 870, SEUIL[1] - 50, 172, E(79) + .3, rgb=GOLD))
    for k, txt in enumerate(("MAQUETTES, VOIX ET MUSIQUE", "CRÉÉES AVEC UNE IA", "AUTEURS DES PHOTOS", "EN DESCRIPTION")): add(Titre(txt, SEUIL[0] + 790, SEUIL[1] - 330 + 84 * k + 40 * (k > 1), 58, E(79) + .7, sfx=False))

    # un texte s'efface quand la caméra quitte sa porte
    lieux.sort(key=lambda q: q[0])
    for nom, o in textes:
        if o.t_out is None: o.t_out = next((t - .05 for t, at in lieux if t > o.t_in + .1 and at != nom), None)
    plans.sort(key=lambda p: p[0]); film.plans = plans
    for i, (t, go, a, b) in enumerate(plans):
        film.cam(t + go, *a); fin = plans[i + 1][0] if i + 1 < len(plans) else doc.duration
        assert fin > t + go + .1, (i, "plan trop court", round(t, 2), round(fin, 2)); film.cam(fin, *b)
    return film
