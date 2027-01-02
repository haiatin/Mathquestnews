"""LA PORTE DE DERRIÈRE : la vie de Cristiano Ronaldo, de la porte d'un restaurant de Lisbonne à la veille de son 1000e but. Horizontal 1920x1080.

Chaque scène est derrière une double porte d'une même façade. Entre les chapitres les portes se ferment et se rouvrent ; à la fin elles se ferment toutes, sauf une petite, jaune, en bas.
Tous les temps viennent de la voix : L(i) = début de la phrase i, E(i) = sa fin, W(i, "mot") = le mot prononcé.
"""
import json, pathlib
from decor import (CARTE, CASES, JX, JY, CREAM, GOLD, LOOK, OUVERT, PH, PW, RED, SEUIL, SOL, VIDES, Battants, Bouton, Calendrier, Cardio, Cliche, Compteur, Dossard, Duo, Ecran, Etiquette, Facade, Halo, Image, Larme, Mille, Minutes, Nuee, Nuit,
                   Photo, Poussiere, Seuil, Suite, Tableau, Terrain, Titre, Ville, Voile)
from engine import Film, GeoMap, Route, Stamp

FICHE = pathlib.Path(__file__).parent / "reelles.json"
R = {r["id"]: r for r in json.loads(FICHE.read_text())} if FICHE.exists() else {}


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look=LOOK); film.fade_in, film.fade_out = 0.0, 1.0
    add, cue, plans, cles, lum, lieux, textes, passages = film.add, film.cue, [], {}, {}, [], [], []

    def plan(t, at, z0, z1=None, dx0=0, dy0=0, dx1=None, dy1=None, go=0.6, libre=False):
        """À t la caméra quitte le plan précédent ; à t + go elle est en place, puis dérive doucement jusqu'au plan suivant."""
        x, y = CASES[at] if isinstance(at, str) else at; lieux.append((t, at))
        z1, dx1, dy1 = z1 or z0, dx0 if dx1 is None else dx1, dy0 if dy1 is None else dy1
        if isinstance(at, str) and not libre:                      # la caméra ne montre jamais le bord du panneau
            garde = lambda d, demi, vue: max(-max(0, demi - vue), min(max(0, demi - vue), d))
            dx0, dy0, dx1, dy1 = garde(dx0, PW / 2, 1990 / z0), garde(dy0, PH / 2, 1122 / z0), garde(dx1, PW / 2, 1990 / z1), garde(dy1, PH / 2, 1122 / z1)
        plans.append((t, go, (x + dx0, y + dy0, z0, 0), (x + dx1, y + dy1, z1, 0))); return dx0, dy0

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

    def lieu(nom, t, txt, dx=-1660, dy=-880, t_out=None):
        """La date et l'endroit d'une vraie photo, sur une bande jaune."""
        x, y = CASES[nom]; o = add(Etiquette(x + dx, y + dy, txt, t, t_out)); textes.append((nom, o)); return o

    def photo(nom, cle, *zone, voile=90):
        """Vraie photo plein cadre (cle = son nom dans reelles.json) ; zone = ce qu'on en montre (gauche, haut, droite, bas)."""
        assert cle in R, cle; add(Photo(cle, CASES[nom], zone or (0, 0, 1, 1), voile))

    def cliche(nom, cle, fx=.3, **k):
        """Vraie photo en hauteur, entière, devant la même photo floue."""
        assert cle in R, cle; add(Cliche(cle, CASES[nom], fx, **k))

    def halo(nom, fx, fy, r, t, t_out=None, **k):
        return add(Halo(CASES[nom], fx, fy, r, t, t_out, **k))

    def passage(a, b, t0, t1=None):
        """Changement de chapitre : les portes claquent sur a et s'ouvrent aussitôt sur b (un tiers de seconde de porte fermée ; plus longtemps si t1 est donné). Renvoie l'instant où la caméra entre."""
        tc = max(t0 + .44, (t1 or 0) - .1); t1 = tc + .06; lieux.append((t0 - .1, "portes")); cles.setdefault(a, [(-1, OUVERT)]).extend([(t0, OUVERT), (t0 + .34, 0), (tc + .1, 0), (tc + .101, OUVERT)]); cue("impact", t0 + .32, .75)
        cles.setdefault(b, [(-1, OUVERT)]).extend([(tc - .101, OUVERT), (tc - .1, 0), (t1, 0), (t1 + .6, OUVERT)]); passages.append((t0 + .33, t1))
        plan(t0 - .05, a, .88, .86, go=.34, libre=True); plan(tc, b, .86, .88, go=.02, libre=True); return tc + .15

    # ---------------------------------------------------------------- les trois cartes
    def carte(nom):
        d = doc.map(nom); f = d["frame"]; K = max((PW + 150) / (f[2] - f[0]), (PH + 150) / (f[3] - f[1])); x, y = CASES[nom]
        return add(GeoMap(d, K, (x - (f[0] + f[2]) / 2 * K, y - (f[1] + f[3]) / 2 * K), look=CARTE, relief_tile=2600))

    add(Facade()); atl, eur, ori = carte("atlantique"), carte("europe"), carte("orient")
    P = {"atlantique": {n: atl.place(n) for n in ("Funchal", "Lisbonne")}, "europe": {n: eur.place(n) for n in ("Lisbonne", "Manchester", "Moscou", "Paris")}, "orient": {n: ori.place(n) for n in ("Lisbonne", "Manchester", "Riyad")}}

    def vue(nom, villes, zmin=1.0, zmax=1.7, x=0, y=-60):
        """Cadrage d'une carte : les villes tiennent dans l'image, loin des bords et des sous-titres ; (x, y) = où tombe leur milieu à l'écran."""
        q = [P[nom][v] for v in villes]; X, Y = [a for a, _ in q], [b for _, b in q]; z = max(zmin, min(zmax, 2300 / max(1, max(X) - min(X)), 820 / max(1, max(Y) - min(Y)))); return z, (max(X) + min(X)) / 2 - CASES[nom][0] - x / z, (max(Y) + min(Y)) / 2 - CASES[nom][1] - y / z

    def survol(t, nom, villes, zoom=1.08, go=.6, **k):
        z, dx, dy = vue(nom, villes, **k); dx, dy = plan(t, nom, z, z * zoom, dx0=dx, dy0=dy, go=go); return z, CASES[nom][0] + dx, CASES[nom][1] + dy

    def ville(nom, v, t, t_out=None, ecrit=None, **k):
        o = add(Ville(*P[nom][v], ecrit or v.upper(), t, t_out, **k)); textes.append((nom, o)); return o

    def trajet(nom, a, b, t, dur, bend, t_out=None):
        add(Route(P[nom][a], P[nom][b], t, dur=dur, bend=bend, width=26, t_out=t_out, rgb=GOLD))

    def mots(nom, c, txt, sx, sy, size, t, t_out=None, **k):
        """Texte sur une carte, placé par rapport à l'écran (c = zoom et centre rendus par survol)."""
        z, x, y = c; o = add(Titre(txt, x + sx / z, y + sy / z, size / z, t, t_out, plaque=.74, **k)); textes.append((nom, o)); return o

    # ================================================================ 1. La porte
    photo("visage", "portugal11", 0, .04, 1, .883)
    plan(-1, "visage", 2.35, 2.25, **sur(.545, .36), **vers(.545, .36), go=.9); cue("impact", .02, .9)
    plan(.42, "visage", 1.0, 1.05, dx1=-60, dy1=-20, go=.62)
    compte("visage", 670_000_000, -1010, 60, 330, W(1, "six cent") - .1, "PERSONNES LE SUIVENT", dur=1.1, cap=130, t_out=W(1, "suivent") - .12); lieu("visage", .9, "PORTUGAL, 2011", dx=-1640)
    photo("bras", "madrid11", 0, .05, 1, .572)
    plan(W(1, "suivent") - .2, "bras", 1.02, 1.16, **vers(.46, .42), go=.3); lieu("bras", W(1, "suivent"), "MADRID, 2011", t_out=L(3))
    cliche("maison", "maison25", .27, haut=.90)
    plan(W(1, "Il s'app") - .15, "maison", 1.0, 1.07, go=.35)
    titre("maison", "CRISTIANO", 760, -230, 470, W(1, "Cristiano") - .1, t_out=L(3), hit=.6); titre("maison", "RONALDO", 760, 260, 560, W(1, "Ronaldo") - .08, t_out=L(3), rgb=GOLD, hit=.9); lieu("maison", W(1, "Il s'app") + .1, "NOVEMBRE 2025", dx=-40, t_out=L(3))
    maquette("timide")
    plan(L(2) - .35, "timide", 1.0, 1.12, **vers(.54, .48), go=.35); halo("timide", .715, .48, .22, W(2, "il avait") - .2, t_out=W(2, "Le soir"), a=.45); cue("impact", L(2) - .05, .9)
    titre("timide", "À 12 ANS,", -720, -240, 310, W(2, "douze") - .1, t_out=W(2, "Le soir") - .1, hit=.6); titre("timide", "IL AVAIT FAIM", -720, 110, 310, W(2, "il avait") - .05, t_out=W(2, "Le soir") - .1, rgb=GOLD, hit=.8)
    frappe = W(2, "derrière") - .1
    anime("porte", (-1, "frappe", 0, False), (frappe, "frappe"), (L(24) - .5, "ouvre", 0, False), (L(24) - .15, "ouvre"))
    plan(W(2, "Le soir") - .15, "porte", 1.12, 1.70, **sur(.49, .56), **vers(.51, .62), go=.5)
    maquette("ouverte")
    plan(L(3) - .3, "ouverte", 1.35, 1.62, **sur(.48, .52), **vers(.47, .50), go=.5)
    maquette("paquet")
    plan(W(3, "Il ne les") - .2, "paquet", 1.0, 1.14, **vers(.50, .48), go=.5)
    maquette("barriere")
    plan(L(4) - .35, "barriere", 1.0, 1.10, dy1=40, go=.55)
    plan(W(4, "Et cette") - .2, "barriere", 1.55, 1.80, **sur(.47, .58), **vers(.46, .58), go=.7); halo("barriere", .44, .58, .12, W(4, "c'est elle") - .1, t_out=E(4) + .1, a=.5)
    titre("barriere", "LA PORTE", 0, -130, 640, E(4) + .55, L(5) - .15, rgb=GOLD, hit=.9); titre("barriere", "DE DERRIÈRE", 0, 440, 480, E(4) + .72, L(5) - .15, rgb=CREAM)
    lum["barriere"] = [(-1, 1.0), (E(4), 1.0), (E(4) + .6, 2.2), (L(5), 2.2), (L(5) + .5, 1.0)]
    tc = passage("barriere", "atlantique", E(4) + .15, L(5) - .5)

    # ================================================================ 2. L'île
    c = survol(tc, "atlantique", ["Funchal"], zoom=1.10, go=.5, zmax=1.6, x=-560, y=40)
    ville("atlantique", "Funchal", W(5, "Founchal") - .2, W(5, "sur l'île") - .1, dy=190, taille=150)
    mots("atlantique", c, "NÉ LE", 620, -420, 190, L(5) + .1, W(5, "sur l'île") - .1); mots("atlantique", c, "5 FÉVRIER 1985", 620, -130, 320, W(5, "cinq") - .1, W(5, "sur l'île") - .1, rgb=GOLD, hit=.5)
    maquette("aeroport")
    plan(W(5, "sur l'île") - .25, "aeroport", 1.75, 1.55, **sur(.60, .40), **vers(.58, .42), go=.5); titre("aeroport", "MADÈRE", 330, 190, 300, W(5, "Madère") - .15, t_out=L(6) - .2, hit=.4, plaque=.55)
    maquette("metiers")
    plan(L(6) - .4, "metiers", 1.50, 1.62, **sur(.22, .50), **vers(.22, .52), go=.5)
    plan(W(6, "Son père") - .25, "metiers", 1.50, 1.64, **sur(.76, .56), **vers(.76, .57), go=.7)
    maquette("chambre")
    plan(L(7) - .35, "chambre", 1.0, 1.06, go=.5)
    compte("chambre", 4, -1450, 130, 640, L(7) + .05, "ENFANTS", dur=.25, cap=130); compte("chambre", 1, 1450, 130, 640, W(7, "Une seule") - .05, "CHAMBRE", dur=.1, cap=130, rgb=CREAM)
    maquette("materiel")
    plan(L(8) - .4, "materiel", 1.0, 1.10, **vers(.52, .52), go=.55)
    titre("materiel", "CLUB D'ANDORINHA", 0, -610, 230, W(8, "Andori") - .1, t_out=W(8, "C'est là") - .25, rgb=GOLD)
    plan(W(8, "C'est là") - .25, "materiel", 1.70, 1.90, **sur(.66, .56), **vers(.66, .55), go=.7)
    maquette("chaussures")
    plan(L(9) - .4, "chaussures", 1.0, 1.08, **vers(.50, .54), go=.55)
    titre("chaussures", "7 ANS", -1180, -330, 340, W(9, "sept ans") - .1, t_out=W(9, "et de") - .05, rgb=GOLD, hit=.4, plaque=.62)
    plan(W(9, "et de") - .1, "chaussures", 1.45, 1.62, **sur(.52, .56), **vers(.55, .58), go=.7)
    maquette("touche")
    plan(L(10) - .4, "touche", 1.0, 1.06, go=.55)
    plan(W(10, "Son père") - .3, "touche", 1.65, 2.15, **sur(.65, .46), **vers(.652, .46), go=.9); halo("touche", .652, .465, .10, W(10, "Tout seul") - .2, t_out=L(11))
    anime("gradins", (-1, "gradins", 0, False), (L(12) - .5, "gradins"))
    plan(L(11) - .45, "gradins", 1.05, 1.12, **vers(.48, .54), go=.65)
    plan(W(11, "il voit") - .2, "gradins", 1.42, 1.50, **sur(.48, .54), go=.7)
    plan(L(12) - .15, "gradins", 1.55, 2.05, **sur(.47, .55), **vers(.47, .53), go=.5)
    tc = passage("gradins", "atlantique", E(12) + .2)

    # ================================================================ 3. Les lunettes noires
    c = survol(tc, "atlantique", ["Funchal", "Lisbonne"], zoom=1.05, go=.5, y=-40, x=260); s = W(13, "Sporting") - .15
    ville("atlantique", "Funchal", tc + .1, s, dy=-120, taille=130); ville("atlantique", "Lisbonne", W(13, "trois"), s, dy=-120, taille=130); trajet("atlantique", "Funchal", "Lisbonne", L(13) + .5, 1.8, -.18, s)
    mots("atlantique", c, "12 ANS", -980, -420, 330, L(13) + .1, s, rgb=GOLD, hit=.4); mots("atlantique", c, "3 JOURS À L'ESSAI", -980, -160, 170, W(13, "trois") - .1, s)
    maquette("ruelle")
    plan(s, "ruelle", 1.55, 1.75, **sur(.29, .36), **vers(.29, .38), go=.55); titre("ruelle", "ON LE GARDE", -860, 90, 250, W(13, "On le") - .05, t_out=L(14) - .1, rgb=GOLD, hit=.6)
    plan(L(14) - .35, "touche", 2.45, 2.35, **sur(.66, .73), **vers(.66, .72), go=.5); titre("touche", "SEUL", 200, 560, 320, W(14, "Seul") - .05, t_out=L(15) - .2, hit=.6, plaque=.5)
    maquette("lunettes")
    plan(L(15) - .4, "lunettes", 1.0, 1.10, **vers(.50, .50), go=.55)
    plan(W(15, "des lunettes") - .5, "lunettes", 1.62, 1.75, **sur(.50, .40), **vers(.50, .40), go=.7)
    maquette("larme"); add(Larme(CASES["larme"], [(.398, .612), (.398, .655), (.403, .70), (.416, .75), (.440, .80), (.462, .835)], W(16, "les larmes") - .2))
    plan(L(16) - .45, "larme", 1.10, 1.62, **sur(.46, .50), **vers(.44, .60), go=.55)
    maquette("hublot")
    plan(W(16, "Il emporte") - .3, "hublot", 1.0, 1.50, **vers(.61, .44), go=.55)
    maquette("dortoir")
    plan(L(17) - .5, "dortoir", 1.0, 1.55, **vers(.46, .55), go=.6); ombre = lambda nom, t, dur, a, t_out=None, z=8: setattr(add(Voile(CASES[nom], t, dur, a, t_out)), "z", z)
    add(Calendrier(CASES["calendrier"], L(18) - .35, W(18, "tous les quatre") - .15))
    plan(L(18) - .35, "calendrier", 1.0, 1.05, go=.45)
    for k in range(3): cue("pop", W(18, "tous les quatre") - .1 + .32 * k, .6)
    maquette("ombre")
    plan(L(19) - .4, "ombre", 1.0, 1.06, go=.5)
    plan(W(19, "Dommage") - .3, "ombre", 1.05, 1.16, dx0=-90, dx1=-90, dy0=60, dy1=90, go=.6)
    titre("ombre", "« DOMMAGE", -1130, -270, 250, W(19, "Dommage") - .1); titre("ombre", "QU'IL SOIT", -1130, -10, 250, W(19, "qu'il soit") - .05); titre("ombre", "SI PETIT »", -1130, 270, 300, W(19, "si petit") - .1, rgb=GOLD, hit=.6)
    anime("lampadaire", (-1, "lampadaire", 0, False), (L(20) + .2, "lampadaire"), (L(29), "lampadaire"))
    plan(L(20) - .5, "lampadaire", 1.10, 1.60, **vers(.60, .58), go=.6)
    tc = passage("lampadaire", "poches", E(20) + .2)

    # ================================================================ 4. Ce qui reste
    maquette("poches")
    plan(tc, "poches", 1.0, 1.24, **vers(.50, .44), go=.5)
    plan(L(22) - .4, "ruelle", 1.0, 1.08, **vers(.50, .48), go=.55)
    plan(W(22, "il va à") - .45, "ruelle", 1.75, 2.25, **sur(.53, .68), **vers(.53, .68), go=.9)
    maquette("poing")
    plan(L(23) - .4, "poing", 1.0, 1.16, **vers(.46, .50), go=.45)
    titre("poing", "« IL VOUS RESTE", 620, -560, 230, L(23) - .05, t_out=L(24) - .5); titre("poing", "DES HAMBURGERS ? »", 620, -300, 230, W(23, "des ham") - .1, t_out=L(24) - .5, rgb=GOLD)
    for k in range(3): film.shake(E(23) + .22 + .24 * k, 9, .16)
    plan(L(24) - .5, "porte", 1.30, 1.42, **sur(.49, .52), **vers(.50, .52), go=.4)
    plan(W(24, "Il y a") - .2, "ouverte", 1.42, 1.62, **sur(.48, .52), **vers(.48, .50), go=.6)
    plan(W(24, "Elles donnent") - .25, "paquet", 1.0, 1.14, **sur(.50, .48), **vers(.48, .47), go=.5)
    maquette("radio")
    plan(L(25) - .35, "radio", 1.75, 1.85, **sur(.42, .55), **vers(.43, .55), go=.55)
    plan(W(25, "c'était presque") - .2, "ouverte", 1.0, 1.12, **vers(.49, .50), go=.5); titre("ouverte", "PRESQUE TOUS LES SOIRS", 0, 430, 270, W(25, "presque") - .1, t_out=W(25, "Et lui") - .3, rgb=GOLD, plaque=.45)
    plan(W(25, "Et lui") - .3, "timide", 1.16, 1.50, **sur(.62, .46), **vers(.70, .44), go=.6)
    noir = W(26, "ferme") + .05
    anime("eteinte", (-1, "@porte"), (noir, "@eteinte", 0, False, .25)); add(Voile(CASES["eteinte"], noir, .2, .08)).z = 9
    plan(L(26) - .45, "eteinte", 1.14, 1.24, **sur(.50, .52), go=.6); cue("impact", noir, .6)
    titre("eteinte", "EDNA", 0, 110, 760, W(26, "Edna") - .05, rgb=GOLD, hit=.6); add(Voile(CASES["eteinte"], W(26, "Il ne lui") - .2, 1.0, .40)).z = 10
    plan(W(26, "Il ne lui") - .1, "eteinte", 1.24, 1.34, **sur(.50, .50), go=1.0)

    # ================================================================ 5. Le cœur
    las = W(29, "au laser"); add(Cardio(CASES["ecg"], [(-1, 168), (las + .9, 62)], (las - .1, las + .8)))
    plan(L(27) - .7, "ecg", 1.0, 1.06, go=.6)
    titre("ecg", "15 ANS", -1180, -560, 360, L(27) + .1, t_out=L(28), rgb=GOLD, hit=.4)
    maquette("hopital")
    plan(L(28) - .4, "hopital", 1.09, 1.45, **vers(.40, .56), go=.55)
    plan(L(29) - .35, "ecg", 1.0, 1.08, dx1=60, go=.5)
    titre("ecg", "SORTI LE JOUR MÊME", -380, -600, 250, W(29, "Il sort") - .1, t_out=W(29, "Quelques") - .1)
    plan(W(29, "Quelques") - .15, "lampadaire", 1.75, 2.0, **sur(.60, .60), **vers(.60, .60), go=.55); titre("lampadaire", "IL S'ENTRAÎNE DÉJÀ", 400, -130, 190, W(29, "il s'ent") - .15, t_out=L(30) - .2, rgb=GOLD)
    maquette("evanouie")
    plan(L(30) - .35, "evanouie", 1.0, 1.06, go=.5)
    titre("evanouie", "17 ANS", 0, -560, 340, L(30) + .1, t_out=W(30, "Dans les") - .1, rgb=GOLD, hit=.4, plaque=.45)
    plan(W(30, "sa mère") - .35, "evanouie", 1.55, 1.85, **sur(.50, .58), **vers(.50, .60), go=.8); film.shake(W(30, "s'évanouit"), 14, .4)
    plan(W(30, "Plusieurs") - .15, "evanouie", 2.5, 2.7, **sur(.475, .59), **vers(.475, .60), go=.3)
    add(Terrain(CASES["score03"], "LISBONNE, 6 AOÛT 2003", L(31) + .35, W(31, "trois à") - .25))
    titre("score03", "SPORTING", -1160, 610, 220, L(31) + .2); titre("score03", "MANCHESTER", 1120, 610, 220, W(31, "Manech") - .1); titre("score03", "3 – 1", 0, 190, 620, W(31, "trois à") - .15, rgb=GOLD, hit=.8)
    plan(L(31) - .4, "score03", 1.0, 1.04, go=.5); plan(W(31, "trois à") - .2, "score03", 1.07, 1.10, go=.2)
    s = L(33) - .3; c = survol(L(32) - .4, "europe", ["Lisbonne", "Manchester"], zoom=1.05, go=.55, x=-500, y=-20)
    ville("europe", "Lisbonne", L(32) - .1, s, dx=-60, dy=-130, taille=130 / c[0] * 1.2); ville("europe", "Manchester", W(32, "Six jours") + .4, s, dx=-60, dy=-120, taille=130 / c[0] * 1.2); trajet("europe", "Lisbonne", "Manchester", W(32, "Six jours") - .1, 1.1, .2, s)
    mots("europe", c, "18 ANS", 760, -260, 420, W(32, "dix-huit") - .1, s, rgb=GOLD, hit=.4); mots("europe", c, "6 JOURS PLUS TARD", 760, 60, 190, W(32, "Six jours") - .1, s)
    maquette("maillot"); add(Dossard(CASES["maillot"][0] - 30, CASES["maillot"][1] + 40, 340, W(33, "vingt") - .15, W(33, "On lui") - .05, W(33, "sept") - .1)); cue("impact", W(33, "sept") - .08, .8)
    plan(L(33) - .35, "maillot", 1.15, 1.80, **sur(.49, .52), go=.45)
    photo("united09", "united09", 0, .33, 1, .78)
    plan(E(33) + .12, "united09", 1.0, 1.05, go=.3); lieu("united09", E(33) + .2, "MANCHESTER, 2009"); cue("impact", E(33) + .25, .6)
    tc = passage("united09", "camera", L(34) - .75)

    # ================================================================ 6. La chaise vide
    anime("camera", (-1, "camera", 0, False), (W(34, "Devant") - .3, "camera"), (W(54, "Il dit") - .3, "camera", 40))
    plan(tc, "camera", 1.0, 1.08, **vers(.52, .50), go=.5)
    titre("camera", "ÉTÉ 2004", 1050, -480, 320, L(34) + .1, t_out=W(34, "Devant") - .2, rgb=GOLD, hit=.4)
    plan(W(34, "Devant") - .2, "camera", 1.50, 1.72, **sur(.54, .55), **vers(.52, .55), go=.8)
    plan(W(34, "Il est fier") - .25, "camera", 2.5, 2.75, **sur(.475, .47), **vers(.475, .46), go=.6)
    add(Tableau(CASES["euro04"], "FINALE DE L'EURO · LISBONNE, 4 JUILLET 2004", []))
    plan(L(35) - .4, "euro04", 1.0, 1.05, go=.45)
    titre("euro04", "PORTUGAL", -1215, 130, 300, L(35) - .25); titre("euro04", "GRÈCE", 1230, 130, 300, L(35) - .1); titre("euro04", "0 – 1", 0, 190, 620, W(35, "perd") - .05, rgb=RED, hit=.7)
    maquette("pleurs")
    plan(W(35, "Cristiano") - .3, "pleurs", 1.0, 1.10, **vers(.50, .53), go=.55)
    titre("pleurs", "19 ANS", -980, -190, 360, W(35, "dix-neuf") - .1, t_out=W(35, "Il pleure") - .2, rgb=GOLD, hit=.4, plaque=.4)
    plan(W(35, "Il pleure") - .2, "pleurs", 1.9, 2.3, **sur(.51, .56), **vers(.51, .55), go=.7)
    s = W(36, "Son entr") - .2; c = survol(L(36) - .5, "europe", ["Moscou"], zoom=1.08, go=.7, zmax=1.45, x=560, y=120)
    ville("europe", "Moscou", L(36) + .3, s, dx=-40, dy=-130, taille=150); mots("europe", c, "1 AN PLUS TARD", -640, -330, 200, L(36) + .05, s); mots("europe", c, "SEPTEMBRE 2005", -640, -60, 290, W(36, "il est à") - .1, s, rgb=GOLD)
    maquette("chaises")
    plan(s, "chaises", 1.0, 1.22, **vers(.53, .52), go=.6)
    anime("vide", (-1, "@vide"), (L(43), "@touche"), (W(44, "il manque") - .15, "@vide", 0, False, 1.1))
    plan(L(37) - .7, "vide", 2.10, 1.62, **sur(.53, .765), **vers(.52, .625), go=.8); halo("vide", .53, .80, .15, L(37) - .6, t_out=W(37, "Il avait fait"), a=.55, dur=.3)
    titre("vide", "52 ANS", -260, 400, 260, W(37, "cinquante") - .1, t_out=W(37, "Il avait fait") - .1, rgb=GOLD)
    plan(W(37, "Il avait fait") - .25, "camera", 2.3, 2.5, **sur(.475, .49), **vers(.475, .47), go=.55); add(Voile(CASES["camera"], W(37, "Il avait fait") - .6, .2, .38, L(38) - .6)).z = 9
    titre("camera", "ANGOLA", 310, 30, 200, W(37, "Angola") - .1, t_out=W(37, "Il en était") - .15)
    plan(W(37, "Il en était") - .2, "vide", 1.0, 1.14, **vers(.53, .54), go=.7)
    plan(L(38) - .55, "chaises", 1.25, 1.38, **sur(.58, .55), **vers(.60, .55), go=.7)
    x = 250; titre("chaises", "« AUJOURD'HUI, JE NE PEUX RIEN", x, -470, 165, L(38), t_out=W(38, "Demain") - .15); titre("chaises", "FAIRE POUR LUI.", x, -280, 190, W(38, "faire pour") - .1, t_out=W(38, "Demain") - .15)
    titre("chaises", "DEMAIN, JE JOUE.", x, -370, 290, W(38, "Demain") - .05, t_out=W(38, "Et après") - .1, rgb=GOLD, hit=.5); titre("chaises", "ET APRÈS, JE PARS. »", x, -370, 230, W(38, "Et après") + .05); plan(W(38, "Demain") - .25, "chaises", 1.45, 1.55, **sur(.57, .46), go=.6)
    add(Tableau(CASES["match90"], "RUSSIE – PORTUGAL · 7 SEPTEMBRE 2005", [])); add(Minutes(CASES["match90"][0], CASES["match90"][1] + 210, 820, 90, L(39) - .3, dur=1.5, caption="TOUT LE MATCH", rgb=GOLD, cap=170, t_out=L(40) - .9))
    plan(L(39) - .5, "match90", 1.0, 1.06, go=.4)
    photo("coupfranc", "coupfranc08", .1, .40, .9, 1)
    tc = passage("match90", "coupfranc", L(40) - .85)

    # ================================================================ 7. Tout gagner
    plan(tc, "coupfranc", 1.0, 1.10, go=.45); lieu("coupfranc", tc + .15, "MANCHESTER, 2008", dy=-860)
    maquette("vitrine")
    plan(W(40, "il gagne") - .15, "vitrine", 1.10, 1.45, **vers(.49, .52), go=.5)
    photo("celtic08", "celtic08", .0, .02, 1, .86)
    plan(L(41) - .35, "celtic08", 1.0, 1.06, dx1=-40, go=.4)
    titre("celtic08", "2008", 950, -250, 620, L(41), rgb=GOLD, hit=.7)
    photo("chelsea07", "chelsea07", .22, .05, 1, .635)
    plan(W(41, "La Ligue") - .2, "chelsea07", 1.0, 1.06, go=.35); lieu("chelsea07", W(41, "La Ligue"), "MANCHESTER, 2007", dy=-860); titre("chelsea07", "LIGUE DES CHAMPIONS", 0, 560, 330, W(41, "La Ligue") - .02, rgb=GOLD, hit=.6, plaque=.5)
    cliche("langue08", "langue08", .28, haut=.90)
    plan(W(41, "Le Ballon") - .2, "langue08", 1.0, 1.07, go=.35); lieu("langue08", W(41, "Le Ballon"), "NOVEMBRE 2008", dx=-90)
    titre("langue08", "BALLON D'OR", 760, -180, 430, W(41, "Le Ballon") - .05, rgb=GOLD, hit=.7); titre("langue08", "À 23 ANS", 760, 330, 470, W(41, "vingt-trois") - .1, hit=.5)
    photo("madrid09", "madrid10", 0, .05, 1, .89)
    plan(L(42) - .35, "madrid09", 1.0, 1.05, dx1=80, go=.4); lieu("madrid09", L(42) + .3, "MADRID, 2010", dx=600, dy=-860, t_out=W(42, "le prix") - .3)
    titre("madrid09", "REAL MADRID", 690, -330, 400, W(42, "Réal" if "réal" in doc.seg[42]["vo"].lower() else "Real") - .1, t_out=W(42, "le prix") - .3, rgb=GOLD, hit=.5, plaque=.35)
    plan(W(42, "le prix") - .2, "madrid09", 1.22, 1.32, **sur(.45, .45), **vers(.44, .45), go=.5); titre("madrid09", "LE JOUEUR LE PLUS CHER", 290, -60, 185, W(42, "le plus") - .1, plaque=.5); titre("madrid09", "DE L'HISTOIRE", 290, 170, 185, W(42, "jamais") - .1, plaque=.5)
    s = W(42, "Et quatre-vingt") - .2; plan(s, "bras", 1.0, 1.04, go=.4); lieu("bras", s + .2, "MADRID, 2011")
    compte("bras", 80_000, 960, 400, 500, W(42, "quatre-vingt") - .1, "PERSONNES POUR LE VOIR", dur=1.0, cap=130)
    cliche("ballonor", "ballonor14", .29, haut=.90, rot=1)
    plan(L(43) - .35, "ballonor", 1.0, 1.06, go=.4); compte("ballonor", 5, 780, 150, 900, L(43) - .02, "BALLONS D'OR", dur=.3, cap=170); lieu("ballonor", L(43), "SON MUSÉE, MADÈRE", dx=-60)
    cliche("ligue18", "madrid18", .29, haut=.86)
    plan(W(43, "Cinq Ligues") - .3, "ligue18", 1.0, 1.06, go=.35); lieu("ligue18", W(43, "Cinq Ligues"), "MADRID, MAI 2018", dx=-20)
    compte("ligue18", 5, 780, 150, 900, W(43, "Cinq Ligues") - .05, "LIGUES DES CHAMPIONS", dur=.3, cap=170)
    plan(L(44) - .4, "vide", 1.02, 1.20, **vers(.55, .54), go=.6)
    plan(W(44, "il manque") - .1, "vide", 1.25, 1.66, **sur(.55, .55), **vers(.55, .60), go=1.2)
    tc = passage("vide", "europe", E(44) + .2)

    # ================================================================ 8. Le papillon
    s = W(45, "Contre") - .25; c = survol(tc, "europe", ["Paris"], zoom=1.14, go=.5, zmax=1.5, x=-700, y=60)
    ville("europe", "Paris", tc + .3, s, dy=-140, taille=160); mots("europe", c, "10 JUILLET 2016", 560, -330, 310, L(45) + .05, s, rgb=GOLD, hit=.5); mots("europe", c, "FINALE DE L'EURO", 560, -60, 240, W(45, "finale") - .1, s)
    maquette("papillons"); add(Nuee(CASES["papillons"], 46, W(47, "Il y a des") - .8)); add(Nuee(CASES["papillons"], 9, L(45), seed=9, taille=(20, 40)))
    plan(s, "papillons", 1.0, 1.10, dy1=40, go=.6)
    titre("papillons", "FRANCE – PORTUGAL", 0, 300, 300, W(45, "France") - .1, t_out=L(46) - .3, plaque=.35)
    titre("papillons", "MINUTE 8", 0, 250, 420, L(46) - .05, t_out=W(46, "au genou") + .1, rgb=GOLD, hit=.5)
    plan(L(46) - .25, "papillons", 1.35, 1.45, **sur(.50, .58), go=.5); film.shake(W(46, "choc") - .05, 34, .55); cue("impact", W(46, "choc") - .05, 1.0)
    anime("papillon", (-1, "papillon", 0, False), (L(48) + .1, "papillon"))
    plan(W(46, "Il essaie") - .35, "papillon", 1.75, 1.92, **sur(.40, .68), **vers(.42, .66), go=.5)
    plan(L(47) - .4, "papillons", 1.60, 1.45, **sur(.50, .32), **vers(.50, .36), go=.7)
    plan(W(47, "Il y a des") - .3, "papillons", 1.02, 1.14, **vers(.50, .44), go=.9)
    plan(L(48) - .35, "papillon", 1.0, 1.30, **vers(.54, .42), go=.55)
    plan(W(48, "Un pap") - .25, "papillon", 2.0, 2.45, **sur(.545, .33), **vers(.54, .36), go=1.0)
    anime("civiere", (-1, "civiere", 0, False), (L(49) - .2, "civiere"))
    plan(L(49) - .45, "civiere", 1.0, 1.16, **vers(.49, .53), go=.55)
    titre("civiere", "MINUTE 25", 0, -520, 330, L(49), rgb=GOLD, hit=.4)
    maquette("main")
    plan(L(50) - .4, "main", 1.0, 1.10, **vers(.52, .48), go=.55)
    titre("main", "EDER", 1150, -150, 430, W(50, "Édère") - .1, t_out=W(50, "Ronaldo") - .1, rgb=GOLD, hit=.5)
    plan(W(50, "Ronaldo") - .25, "main", 1.60, 1.95, **sur(.54, .40), **vers(.54, .37), go=.8)
    but = W(51, "marque"); add(Terrain(CASES["but109"], "FRANCE – PORTUGAL · MINUTE 109", L(51) - .1, but + .12, pas=[(260, -210), (430, -150), (620, 40), (840, 60), (1120, -40), (1800, -60)], rouges=[(520, -120), (700, 130), (1010, 40), (1300, -130), (1640, 60)]))
    plan(L(51) - .4, "but109", 1.0, 1.10, dx1=180, go=.4); titre("but109", "BUT !", -560, 210, 720, but + .05, t_out=W(51, "Le Portugal") - .1, rgb=GOLD, hit=1.0); film.shake(but + .05, 26, .5)
    anime("coupe", (-1, "@coupe"), or_=True)
    plan(W(51, "Le Portugal") - .2, "coupe", 1.0, 1.10, dy1=-20, go=.4)
    titre("coupe", "1 – 0", -1230, -240, 480, W(51, "Le Portugal") - .05, t_out=W(51, "grand") - .1, hit=.8); titre("coupe", "CHAMPIONS", 1130, -240, 260, W(51, "gagne") - .1, t_out=W(51, "grand") - .1, rgb=GOLD)
    plan(W(51, "grand") - .2, "coupe", 1.40, 1.72, **sur(.50, .50), **vers(.50, .42), go=.8)
    cliche("statue", "statue17", .70, haut=.90, rot=1)
    plan(L(52) - .55, "statue", 1.0, 1.07, go=.55); lieu("statue", L(52) - .1, "FUNCHAL, 2017"); titre("statue", "SUR SON ÎLE", -740, 120, 400, L(52), rgb=GOLD, hit=.4)
    plan(W(52, "l'aéroport") - .1, "aeroport", 1.0, 1.10, go=.5); titre("aeroport", "AÉROPORT CRISTIANO RONALDO", 0, -560, 250, W(52, "porte") - .1, t_out=W(52, "Celui") - .25)
    plan(W(52, "Celui") - .2, "hublot", 1.15, 1.48, **sur(.55, .48), **vers(.60, .44), go=.6)
    tc = passage("hublot", "ecran", E(52) + .2)

    # ================================================================ 9. La vidéo
    maquette("ecran"); add(Ecran(CASES["ecran"], [(.522, .222), (.803, .207), (.803, .538), (.522, .527)], "camera", L(53) + .3))
    plan(tc, "ecran", 1.0, 1.08, **vers(.53, .48), go=.5)
    titre("ecran", "2019", -1180, -430, 420, L(53) + .1, t_out=W(53, "on lui") - .1, rgb=GOLD, hit=.4)
    plan(W(53, "on lui") - .1, "ecran", 1.45, 1.60, **sur(.64, .40), **vers(.65, .39), go=.8)
    plan(L(54) - .35, "ecran", 2.30, 2.70, **sur(.66, .37), **vers(.665, .37), go=.7)
    plan(W(54, "Il dit") - .25, "camera", 1.9, 2.25, **sur(.475, .50), **vers(.475, .47), go=.6); titre("camera", "« FIER DE SON FILS »", 180, 190, 150, W(54, "fier") - .1, t_out=L(55) - .4, rgb=GOLD)
    plan(L(55) - .45, "ecran", 1.35, 1.95, **sur(.50, .48), **vers(.40, .46), go=.8)
    maquette("table")
    plan(L(56) - .45, "table", 1.03, 1.10, **vers(.50, .53), go=.6)
    plan(W(56, "Je veux") - .3, "table", 1.28, 1.40, **sur(.50, .55), **vers(.50, .56), go=.8)
    titre("table", "« JE VEUX LES INVITER", 330, -400, 190, W(56, "Je veux") - .1); titre("table", "À DÎNER »", 330, -180, 230, W(56, "à dîner") - .1, rgb=GOLD, hit=.4)
    plan(L(57) - .4, "radio", 1.06, 1.20, **vers(.44, .54), go=.6)
    plan(W(57, "Son propre") - .3, "radio", 1.60, 1.78, **sur(.78, .54), **vers(.80, .54), go=.8)
    tc = passage("radio", "bougies", E(57) + .2)

    # ================================================================ 10. On le dit fini
    maquette("bougies")
    plan(tc, "bougies", 1.0, 1.16, **vers(.505, .54), go=.5)
    titre("bougies", "2022", -1130, -430, 320, L(58) + .1, t_out=W(58, "Il garde") - .2, rgb=CREAM)
    plan(W(58, "Il garde") - .2, "bougies", 1.45, 1.65, **sur(.50, .55), **vers(.50, .57), go=.9)
    plan(W(58, "Je leur") - .3, "bougies", 2.0, 2.3, **sur(.50, .58), **vers(.50, .60), go=.9)
    s, q = W(59, "Beaucoup") - .35, W(59, "Il part") - .3; c = survol(L(59) - .5, "orient", ["Manchester"], zoom=1.06, go=.6, zmax=1.35, x=-560, y=330); mots("orient", c, "LA MÊME ANNÉE", 700, -60, 240, L(59) + .1, q)
    c = survol(q, "orient", ["Manchester", "Riyad"], zoom=1.05, go=.8, x=-120, y=-60); ville("orient", "Manchester", L(59) + .1, s, dx=60, dy=190, taille=140); ville("orient", "Riyad", W(59, "Arabie") - .3, s, dx=-60, dy=-140, taille=140); trajet("orient", "Manchester", "Riyad", W(59, "Il part") - .1, 1.3, -.2, s)
    maquette("nassr23")
    plan(s, "nassr23", 1.0, 1.06, go=.45)
    add(Stamp("FINI ?", CASES["nassr23"][0] + 760, CASES["nassr23"][1], size=560, rot=-7, t_in=W(59, "fini") - .1, rgb=RED))
    add(Mille(CASES["mille"], [(L(60) + .1, 2.2, 899), (L(74) + .2, 2.2, 992)]))
    plan(L(60) - .45, "mille", 1.0, 1.05, go=.5)
    titre("mille", "39 ANS", -1180, -470, 360, W(60, "trente") - .1, t_out=W(60, "Je veux") - .55, rgb=CREAM)
    x, y = CASES["mille"]; add(Compteur(x + 760, y - 480, 400, 899, L(60) + .1, dur=2.2, caption="BUTS", t_out=L(61) + .2, rgb=GOLD, cap=130)); titre("mille", "« JE VEUX ARRIVER À 1000 »", -700, -470, 200, W(60, "Je veux") - .1, t_out=L(61) + .2)
    maquette("seul26")
    plan(L(61) - .4, "seul26", 1.0, 1.04, go=.5)
    titre("seul26", "41 ANS", 560, 560, 440, W(61, "quarante") - .1, t_out=W(61, "six Coupes") - .2, rgb=GOLD, hit=.4); titre("seul26", "6 COUPES DU MONDE", 560, 530, 300, W(61, "six Coupes") - .05, t_out=L(62) - .2, rgb=GOLD, hit=.6)
    for k, an in enumerate((2006, 2010, 2014, 2018, 2022, 2026)): titre("seul26", str(an), (.162 + .1356 * k - .5) * PW, -.315 * PH, 215, W(61, "six Coupes") - .25 + .14 * k, t_out=L(62) - .2, rgb=GOLD if an == 2026 else CREAM); cue("pop", W(61, "six Coupes") - .25 + .14 * k, .5)
    plan(W(61, "six Coupes") - .3, "seul26", 1.08, 1.12, dy0=-60, dy1=-70, go=.5)
    add(Tableau(CASES["score26"], "COUPE DU MONDE · 6 JUILLET 2026", []))
    titre("score26", "ESPAGNE", -1230, 130, 300, L(62) - .25); titre("score26", "PORTUGAL", 1215, 130, 300, L(62) - .1); titre("score26", "1 – 0", 0, 190, 620, W(62, "élimine") - .1, rgb=RED, hit=.7); titre("score26", "90 + 1", 0, 560, 300, W(62, "dans le temps") - .1, rgb=GOLD)
    plan(L(62) - .4, "score26", 1.0, 1.05, go=.45)
    maquette("banc26")
    plan(L(63) - .3, "banc26", 1.0, 1.10, dy1=-30, go=.45)
    titre("banc26", "SEPTEMBRE 2026", 0, -560, 290, L(63) + .05, rgb=GOLD)
    maquette("vestiaire"); claque = W(63, "Il claque") + .15
    plan(W(63, "Il claque") - .25, "vestiaire", 1.35, 1.18, **sur(.57, .46), **vers(.56, .48), go=.35); film.shake(claque, 40, .6); cue("impact", claque, 1.1)
    maquette("plie")
    plan(L(64) - .45, "plie", 1.02, 1.10, **vers(.50, .53), go=.6)
    titre("plie", "5 NOVEMBRE 2026", 0, -620, 240, L(64) + .05, t_out=W(64, "Le jour") - .2, rgb=CREAM)
    compte("plie", 234, -1130, 20, 480, W(64, "deux cent") - .1, "MATCHS", t_out=W(64, "Le jour") - .2, dur=.7, cap=130, rgb=CREAM); compte("plie", 146, 1130, 20, 480, W(64, "cent quarante") - .1, "BUTS", t_out=W(64, "Le jour") - .2, dur=.7, cap=130)
    plan(W(64, "Le jour") - .3, "plie", 1.26, 1.38, **sur(.49, .56), **vers(.49, .58), go=.8)
    titre("plie", "« LE JOUR EST VENU", -40, -380, 205, W(64, "Le jour") - .05); titre("plie", "DE RENDRE LE NUMÉRO 7 »", -40, -170, 205, W(64, "de rendre") - .1, rgb=GOLD)
    # les portes se ferment ; « Mais il reste une porte » : la petite porte jaune, seule dans la nuit
    add(Seuil(SEUIL, [(-1, "seuil", 0, False, 0), (W(77, "a ouvert") - .5, "seuil", 0, True, 0)]))
    t0 = E(64) + .25; lieux.append((t0 - .1, "portes")); cles["plie"] = cles.get("plie", [(-1, OUVERT)]) + [(t0, OUVERT), (t0 + .34, 0), (L(66), 0), (L(66) + .01, OUVERT)]; cue("impact", t0 + .32, .9); passages.append((t0 + .33, None))
    plan(t0 - .05, "plie", .88, .86, go=.34, libre=True); plan(t0 + .62, SEUIL, .96, 1.28, dy0=-100, dy1=-120, go=.02, libre=True); lieux.append((t0 + .6, "seuil"))

    # ================================================================ 11. L'aéroport
    plan(L(66) - .35, "maison", 1.0, 1.08, go=.4); lieu("maison", L(66) - .1, "WASHINGTON, 18 NOVEMBRE 2025", dx=-340)
    titre("maison", "1 AN PLUS TÔT,", 720, -180, 330, L(66) - .05, t_out=W(66, "à l'aéroport") - .1, hit=.4); titre("maison", "IL RACONTE", 720, 200, 420, W(66, "raconté") - .1, t_out=W(66, "à l'aéroport") - .1, rgb=GOLD, hit=.5)
    maquette("hall", voile=200)
    plan(W(66, "à l'aéroport") - .1, "hall", 1.05, 1.10, go=.5); titre("hall", "AÉROPORT DE LISBONNE", 0, -560, 260, W(66, "à l'aéroport"), t_out=L(67) - .1, plaque=.55)
    plan(L(67) - .3, "hall", 1.55, 1.70, **sur(.47, .58), **vers(.47, .58), go=.6)
    plan(W(67, "Un ami") - .2, "hall", 1.38, 1.50, **sur(.60, .60), **vers(.58, .60), go=.7)
    titre("hall", "« CRISTIANO, REGARDE ! »", 300, -150, 230, W(67, "Cristiano") - .1, rgb=GOLD, plaque=.6)
    plan(L(68) - .4, "barriere", 1.03, 1.12, **vers(.48, .55), go=.55)
    plan(W(68, "C'est l'une") - .25, "barriere", 1.95, 2.2, **sur(.44, .58), **vers(.44, .58), go=.8); halo("barriere", .44, .58, .10, W(68, "C'est l'une"), t_out=L(69) - .4, a=.5)
    plan(L(69) - .3, "hall", 1.9, 2.05, **sur(.475, .55), **vers(.475, .55), go=.5)                        # lui, de loin…
    plan(W(69, "elle essaie") - .2, "barriere", 1.60, 2.0, **sur(.46, .59), **vers(.45, .59), go=.5)      # … elle s'approche…
    pas = W(69, "À chaque fois, on") - .1                                                        # … et chaque pas en arrière l'éloigne
    for k, z in enumerate((1.55, 1.24, 1.02)): plan(pas + .52 * k, "barriere", z, z * .985, **sur(.47, .58 - .02 * k), go=.20); cue("impact", pas + .52 * k + .1, .7)
    add(Duo(CASES["duo"], [("timide", .665, .50, .36, L(70) - .3), ("barriere", .45, .56, .36, W(70, "Maintenant") - .25)]))
    plan(L(70) - .4, "duo", 1.0, 1.04, go=.45)
    titre("duo", "AVANT", -1000, -560, 330, L(70) + .05, rgb=GOLD, plaque=.5); titre("duo", "MAINTENANT", 1000, -560, 330, W(70, "Maintenant") - .05, rgb=GOLD, hit=.6, plaque=.5)
    plan(L(71) - .45, "barriere", 2.15, 2.6, **sur(.44, .56), **vers(.44, .54), go=.6); halo("barriere", .44, .57, .10, L(71) - .3, a=.55, t_out=L(74))
    ti = W(72, "Et il la") - .35
    plan(L(72) - .35, "hall", 2.1, 2.35, **sur(.47, .54), **vers(.47, .52), go=.5)
    anime("etreinte", (-1, "etreinte", 0, False), (ti, "etreinte"))
    plan(ti, "etreinte", 1.0, 1.75, **vers(.475, .46), go=.4)
    plan(L(73) - .4, "etreinte", 1.75, 2.0, **sur(.56, .70), **vers(.55, .70), go=.9)
    plan(L(74) - .45, "mille", 1.0, 1.04, go=.6)
    add(Compteur(x + 760, y - 480, 400, 992, L(74) - .1, dur=2.3, caption="BUTS", rgb=GOLD, cap=130, start=899, t_out=W(74, "Il en veut") - .25)); titre("mille", "FIN 2026", -900, -470, 360, L(74), t_out=W(74, "Il en veut") - .25)
    plan(W(74, "Il en veut") - .25, "mille", 1.9, 2.25, dx0=1000, dy0=560, dx1=1060, dy1=590, go=.8); titre("mille", "IL EN MANQUE 8", 1040, 820, 170, W(74, "Il en veut") + .05, rgb=CREAM, plaque=.6)
    # « Le monde entier connaît celui qui marque » : trois vraies photos, au rythme des mots
    photo("rage", "rage11", .30, .0, .98, .58)
    for nom, t, k in (("rage", L(75) - .3, {}), ("visage", W(75, "connaît") - .1, sur(.535, .38)), ("bras", W(75, "celui") - .05, {})): plan(t, nom, 1.0 if not k else 1.5, 1.08 if not k else 1.62, **k, go=.12); cue("impact", t + .04, .5)
    lieu("rage", L(75) - .2, "MADRID, 2011"); lieu("bras", W(75, "celui"), "MADRID, 2011")

    # ---------------------------------------------------------------- la façade : tout se ferme, sauf une porte
    plan(E(75) + .2, (0, SOL - 6600), .0780, .0740, go=1.5, libre=True)
    ordre = sorted(CASES.items(), key=lambda q: -((q[1][0] / 1.5) ** 2 + (q[1][1] - SOL) ** 2)); d0, d1 = L(76) - .35, W(76, "celles") + .1
    for i, (n, p) in enumerate(ordre):
        t = d0 + (d1 - d0) * (i / (len(ordre) - 1)) ** .82
        k = cles.get(n, [(-1, OUVERT)]); add(Battants(p, k + [(t, OUVERT), (t + .42, 0)], lum.get(n, [(-1, 1)]) + [(t + .5, 1), (t + 1.6, .62)]))
        if i % 6 == 0: cue("pop", t + .38, .35)
    for p in VIDES: add(Battants(p, [(-1, 0)], [(-1, .62)]))
    add(Nuit(d0 + .2, d1 - d0 + .6, .16))

    # ================================================================ 12. À vous
    X, Y = SEUIL; plan(L(77) - .75, SEUIL, .95, 1.55, dx0=-60, dy0=-60, dx1=-50, dy1=-130, go=1.3, libre=True)
    plan(L(78) - .5, SEUIL, 1.0, 1.04, dx0=-50, dy0=-60, go=.9, libre=True); plan(L(80) - .15, SEUIL, 1.05, 1.0, dx0=-50, dy0=-60, go=.4, libre=True)
    t1, t2, t3, t4 = L(79) - .05, W(79, "quelle") - .05, W(80, "Écrivez") - .05, W(80, "abonnez") - .15; lieux.append((L(77) - .8, "seuil"))
    add(Titre("LA PROCHAINE", X - 1190, Y - 130, 260, L(78) + .1, t1 - .1)); add(Titre("PORTE ?", X + 1140, Y - 130, 360, L(78) + .35, t1 - .1, rgb=GOLD, hit=.5)); add(Titre("QUEL", X - 1180, Y - 270, 310, t1, t3 - .1)); add(Titre("SPORTIF ?", X - 1180, Y + 50, 310, t1 + .15, t3 - .1, rgb=GOLD, hit=.6)); add(Titre("QUELLE", X + 1135, Y - 270, 310, t2, t3 - .1)); add(Titre("SPORTIVE ?", X + 1135, Y + 50, 310, t2 + .15, t3 - .1, rgb=GOLD, hit=.6))
    add(Titre("ÉCRIVEZ", X - 1190, Y - 470, 320, t3, hit=.5)); add(Titre("SON NOM", X - 1190, Y - 160, 320, t3 + .15, rgb=GOLD)); add(Titre("EN COMMENTAIRE", X - 1170, Y + 80, 184, t3 + .35)); add(Bouton(X + 1160, Y - 290, "ABONNEZ-VOUS", 175, t4, tap=E(80) + .5)); add(Titre("MAQUETTES, VOIX ET MUSIQUE CRÉÉES AVEC UNE IA", X - 50, Y - 935, 70, E(80) + 1.0, sfx=False))

    # porte voisine : la caméra glisse ; porte lointaine : coupe franche, placée exactement entre deux images (sinon on verrait défiler six autres scènes)
    plans.sort(key=lambda p: p[0]); coupes = {}
    for i in range(1, len(plans)):
        (t, go, a, b), c = plans[i], plans[i - 1][3]
        if go < .03 or abs(a[0] - c[0]) > 1.5 * (PW + JX) or abs(a[1] - c[1]) > 1.5 * (PH + JY):
            n = int((t + (0 if go < .03 else .45 * go)) * film.fps); coupes[t] = n / film.fps + .010; plans[i] = (coupes[t], .013, a, b)
    lieux[:] = sorted([(coupes.get(t, t), at) for t, at in lieux], key=lambda q: q[0])

    # un texte s'efface quand la caméra quitte sa porte
    for nom, o in textes:
        if o.t_out is None: o.t_out = next((t - .05 for t, at in lieux if t > o.t_in + .1 and at != nom), None)
    film.plans, film.passages = plans, passages
    for i, (t, go, a, b) in enumerate(plans):
        film.cam(t + go, *a); fin = plans[i + 1][0] if i + 1 < len(plans) else doc.duration
        assert fin > t + go + .1, (i, "plan trop court", round(t, 2), round(fin, 2)); film.cam(fin, *b)
    return film
