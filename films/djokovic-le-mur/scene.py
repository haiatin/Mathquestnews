"""LE MUR : la vie de Novak Djokovic, du mur de son enfance au 31 décembre 2026. Horizontal 1920x1080.

56 panneaux posés comme des briques. La caméra suit le récit de brique en brique ; à la dernière phrase elle recule, et sa vie est un mur.
Tous les temps viennent de la voix : L(i) = début de la phrase i, E(i) = sa fin, W(i, "mot") = le mot prononcé.
"""
import json, pathlib
from decor import (CARTE, CASES, COLS, CREAM, GOLD, LOOK, PH, PW, RANGS, RED, SKY, Balles, Beton, Bois, Bouton, Chrono, Coeur, Compteur, Cri, Image, Poussiere, Rayons, Repere, Rideau, Suite, Tableau, Tirage, Titre, Vitrine, Voile, brique)
from engine import Film, GeoMap, Route, Stamp, XMarker

R = {r["id"]: r for r in json.loads((pathlib.Path(__file__).parent / "reelles.json").read_text())}


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look=LOOK); film.fade_in, film.fade_out = 0.0, 0.8
    add, cue, plans = film.add, film.cue, []

    def plan(t, at, z0, z1=None, dx0=0, dy0=0, dx1=None, dy1=None, go=0.6, libre=False):
        """À t la caméra quitte le plan précédent ; à t + go elle est en place, puis dérive doucement jusqu'au plan suivant."""
        x, y = CASES[at] if isinstance(at, str) else at
        z1, dx1, dy1 = z1 or z0, dx0 if dx1 is None else dx1, dy0 if dy1 is None else dy1
        if isinstance(at, str) and not libre:                      # la caméra ne montre jamais le bord du panneau
            garde = lambda d, demi, vue: max(-max(0, demi - vue), min(max(0, demi - vue), d))
            dx0, dy0, dx1, dy1 = garde(dx0, PW / 2, 1955 / z0), garde(dy0, PH / 2, 1112 / z0), garde(dx1, PW / 2, 1955 / z1), garde(dy1, PH / 2, 1112 / z1)
        plans.append((t, go, (x + dx0, y + dy0, z0, 0), (x + dx1, y + dy1, z1, 0)))

    def titre(nom, txt, dx, dy, size, t, t_out=None, **k):
        x, y = CASES[nom]; return add(Titre(txt, x + dx, y + dy, size, t, t_out, **k))

    def compte(nom, v, dx, dy, size, t, leg, t_out=None, dur=.8, rgb=GOLD, **k):
        x, y = CASES[nom]; return add(Compteur(x + dx, y + dy, size, v, t, dur=dur, caption=leg, rgb=rgb, t_out=t_out, **k))

    def poudre(nom, n=26, or_=False):
        add(Poussiere(CASES[nom], sum(map(ord, nom)), n=n, or_=or_))

    def maquette(nom, cy=.5, voile=170):
        add(Image(nom, CASES[nom], cy, voile)); poudre(nom)

    def anime(nom, *plages, or_=False):
        """Un panneau qui bouge : (instant, source, première image, joue, fondu)."""
        add(Suite(CASES[nom], [(*q, *(0, True, 0)[len(q) - 2:]) for q in plages])); poudre(nom, 54 if or_ else 26, or_)

    def photo(nom, cy=.5, voile=150, cle=None):
        add(Image(cle or nom, CASES[nom], cy, voile))

    def tirage(nom, dx, dy, w, rot, t, annee, fs=84):
        x, y = CASES[nom]; add(Bois(CASES[nom])); return add(Tirage(nom, x + dx, y + dy, w, rot, t, annee, "", fs))

    def ombre(nom, t, dur, a, t_out=None, z=8):
        v = Voile(CASES[nom], t, dur, a, t_out); v.z = z; return add(v)

    # ---------------------------------------------------------------- les trois cartes
    def carte(nom, ech=CARTE):
        d = doc.map(nom); f = d["frame"]; K = max((PW + 150) / (f[2] - f[0]), (PH + 150) / (f[3] - f[1])); x, y = CASES[nom]
        return add(GeoMap(d, K, (x - (f[0] + f[2]) / 2 * K, y - (f[1] + f[3]) / 2 * K), look=ech, relief_tile=2600))

    balk, euro, monde = carte("balkans"), carte("europe"), carte("monde")
    rel = lambda nom, p: (p[0] - CASES[nom][0], p[1] - CASES[nom][1])      # décalage d'une ville dans son panneau
    bel, kop = balk.place("Belgrade"), balk.place("Kopaonik"); bel2, mun = euro.place("Belgrade"), euro.place("Munich")
    M = {n: monde.place(n) for n in ("Belgrade", "Melbourne", "New York", "Pékin", "Riyad")}

    def ville(p, nom, t, side="right", size=1.7, t_out=None, haut=0):
        add((Repere if haut else XMarker)(*p, nom, t, t_out, side=side, size=size, label_size=92)).haut = haut

    # ================================================================ 1. La bombe d'hier
    anime("entree", (-1, "@bombe"), (L(2) - .35, "entree", 0, True, .5), (L(81) - .8, "@bombe"))
    plan(-1, "entree", 1.48, 1.28, dy0=210, dy1=110, go=.9)
    titre("entree", "BELGRADE, 1999", 0, -280, 290, -.3, t_out=L(2) - .15, rgb=GOLD); cue("impact", .02, .9)
    plan(L(2) - .35, "entree", 1.05, 1.30, dy0=60, dy1=230, go=.6)
    titre("entree", "11 ANS", -850, -190, 400, W(2, "onze") - .1, t_out=L(3) - .2, rgb=GOLD, hit=.5)
    maquette("carte")
    plan(L(3) - .35, "carte", 1.0, 1.10, dx1=60)
    plan(L(4) - .15, "carte", 1.55, 1.75, dx0=430, dy0=60, dx1=520, dy1=110, go=.8)
    titre("carte", "HIER", 90, -210, 200, W(4, "hier") - .15, rgb=RED, hit=.4); titre("carte", "AUJOURD'HUI", 640, 470, 190, W(4, "aujourd") - .15, rgb=GOLD, hit=.4)
    photo("rg23", .665); photo("podium23", .56)
    plan(L(5) - .35, "podium23", 1.0, 1.10, dx1=-100, dy1=-40, go=.5)
    plan(W(5, "Grands") - .45, "rg23", 1.0, 1.06, dx1=60, go=.4)
    compte("rg23", 24, 1130, -60, 720, W(5, "Grands") - .1, "TITRES DU GRAND CHELEM", dur=.6, cap=140)
    anime("mur", (0, "@mur"))
    plan(L(6) - .3, "mur", 1.0, 1.10, dx1=-60, dy1=-40)
    titre("mur", "LE MUR", -250, -330, 640, W(6, "C'était un mur") + .25, t_out=L(9), rgb=GOLD, hit=.9)

    # ================================================================ 2. La montagne
    bx, by = rel("balkans", bel); kx, ky = rel("balkans", kop)
    ville(bel, "BELGRADE", L(7) + .2); ville(kop, "KOPAONIK", L(8) + .55)
    plan(L(7) - .75, "balkans", 1.25, 1.45, dx0=bx + 200, dy0=by - 60, dx1=bx + 160, dy1=by - 30, go=1.0)
    add(Titre("22 MAI 1987", bel[0] + 200, bel[1] - 330, 330, W(7, "vingt") - .1, L(8) + .3, rgb=GOLD, hit=.4))
    plan(L(8) - .1, "balkans", 1.45, 1.60, dx0=kx + 200, dy0=ky - 60, dy1=ky - 60, go=.8)
    maquette("pizzeria")
    plan(W(8, "montagne") - .35, "pizzeria", 1.55, 1.45, dx0=-720, dy0=-260, dx1=-660, dy1=-220, go=.55)
    plan(L(9) - .2, "pizzeria", 1.0, 1.04, go=.8)
    titre("pizzeria", "3 COURTS", -300, 640, 330, W(9, "trois") - .1, t_out=W(9, "Et un mur") - .1)
    plan(W(9, "Et un mur") - .35, "pizzeria", 1.65, 1.8, dx0=900, dy0=-80, dx1=960, go=.7)
    titre("pizzeria", "1 MUR", 1010, -390, 270, W(9, "un mur") - .05, rgb=GOLD, hit=.6)
    anime("grillage", (0, "grillage", 0, False), (L(10) - .4, "grillage"))
    plan(L(10) - .4, "grillage", 1.0, 1.16, dy1=40)
    titre("grillage", "ÉTÉ 1993", 0, -600, 300, L(10) + .1, rgb=GOLD)
    maquette("jelena")
    plan(L(11) - .35, "jelena", 1.05, 1.28, dy1=20)
    titre("jelena", "JELENA GENČIĆ", 0, -570, 300, W(11, "Yéléna") - .1, rgb=GOLD, hit=.4)
    titre("jelena", "ELLE A FORMÉ MONICA SELES", 0, -395, 130, W(11, "formé") - .1)
    maquette("sac")
    plan(L(12) - .3, "sac", 1.0, 1.14, dy1=50)
    maquette("objets")
    plan(L(13) - .35, "objets", 1.12, 1.18, dx0=-60, dy0=-40, dx1=-160)
    boites = [("raquette", (.232, .20, .09, .34)), ("serviette", (.34, .19, .135, .245)), ("de l'eau", (.50, .17, .075, .25)), ("banane", (.23, .53, .10, .25)), ("t-shirt", (.33, .47, .15, .31)), ("bandeau", (.495, .43, .085, .125)), ("casquette", (.49, .57, .095, .19))]
    for m, b in boites:
        t = W(13, m) - .08; add(Rideau(CASES["objets"], b, t)); cue("pop", t, .35)
    plan(L(14) - .15, "sac", 1.0, 1.05, dy0=-10, go=.8)
    titre("sac", "« C'EST MOI QUI JOUE AU TENNIS,", 0, -770, 235, W(14, "moi qui") - .15, t_out=L(15) - .3); titre("sac", "PAS MA MÈRE. »", 0, -520, 260, W(14, "pas ma") - .1, t_out=L(15) - .3, rgb=GOLD, hit=.6)
    plan(L(15) - .3, "sac", 1.62, 1.72, dx0=130, dy0=40, go=.55)
    titre("sac", "6 ANS", 750, 20, 420, L(15), t_out=L(16) - .3, rgb=GOLD, hit=.6)
    maquette("famille")
    plan(L(16) - .4, "famille", 1.0, 1.30, dx1=300, dy1=140)
    titre("famille", "« UN ENFANT EN OR »", 330, -430, 270, W(16, "enfant") - .1, rgb=GOLD, hit=.5)

    # ================================================================ 3. La coupe
    maquette("tele")
    plan(L(17) - .45, "tele", 1.0, 1.18)
    titre("tele", "WIMBLEDON 1993", 0, -690, 240, W(17, "Wimbledonne") - .1)
    anime("coupe", (0, "@coupe"), (W(44, "la vraie") - .35, "@coupe_or", 0, False, .7))
    plan(L(18) - .4, "coupe", 1.40, 1.12, dx0=-60, dy0=120, dy1=40)
    anime("miroir", (0, "miroir", 0, False), (L(19) - .3, "miroir"))
    plan(L(19) - .35, "miroir", 1.0, 1.22, dx1=240, dy1=-60)
    titre("miroir", "« CHAMPION", 1130, -560, 215, W(19, "champion") - .1, rgb=GOLD, hit=.5); titre("miroir", "DE WIMBLEDON »", 1130, -320, 215, W(19, "champion") + .35, rgb=GOLD)
    maquette("lecon")
    plan(L(20) - .35, "lecon", 1.0, 1.08, dy1=-20)
    titre("lecon", "6 ANS D'ENTRAÎNEMENT", 0, -790, 230, W(20, "six ans") - .1, t_out=W(20, "Et elle") - .1)
    plan(W(20, "Et elle") - .25, "lecon", 1.55, 1.68, dx0=0, dy0=-130, go=.8)
    anime("piscine", (0, "piscine", 0, False), (L(21) + .6, "piscine"))
    plan(L(21) - .4, "piscine", 1.0, 1.16, dx1=20, dy1=30)
    titre("piscine", "BELGRADE, L'HIVER", -820, -680, 220, L(21) + .1)
    maquette("fond")
    plan(L(22) - .4, "fond", 1.45, 1.08, dx0=-250, dy0=250, dx1=0, dy1=60)
    titre("fond", "45 CM", 860, 130, 290, W(22, "quarante") - .1, rgb=GOLD, hit=.5)

    # ================================================================ 4. 78 jours
    plan(L(23) - .8, "balkans", 1.05, 1.22, dx0=0, dy0=0, dx1=60, dy1=-60, go=1.0)
    x, y = CASES["balkans"]
    add(Titre("24 MARS 1999", x + 100, y + 200, 400, L(23) + .1, L(24) - .1, rgb=CREAM, hit=.7)); ombre("balkans", W(23, "guerre") - .2, 1.4, .60, L(24) + .4, z=40)
    maquette("immeuble")
    plan(L(24) - .4, "immeuble", 1.0, 1.45, dx1=-140, dy1=-140)
    film.shake(W(24, "explosion"), 26, .7); cue("impact", W(24, "explosion"), .7)
    maquette("rue")
    plan(L(25) - .35, "rue", 1.0, 1.22, dy1=125)
    plan(W(25, "Au-dessus") - .3, "rue", 1.45, 1.55, dy0=-740, dy1=-760, go=.9)
    plan(L(26) - .6, "carte", 1.0, 1.10, dx1=60, go=.8)
    plan(W(26, "Et c'est") - .3, "carte", 1.60, 1.80, dx0=470, dy0=90, dx1=560, dy1=130, go=.8)
    maquette("chaise")
    plan(L(27) - .4, "chaise", 1.0, 1.32, dx1=-160, dy1=0, go=.7); ombre("chaise", W(27, "tuée") - .2, 1.6, .28)
    plan(L(28) - .5, "mur", 1.08, 1.20, dx0=-60, dx1=-80, dy1=-20)
    titre("mur", "5 HEURES PAR JOUR", -250, -330, 290, W(28, "cinq") - .1, t_out=L(29) - .3, rgb=GOLD)
    noir = W(29, "raid") + .05
    anime("gateau", (0, "gateau_fete", 0, False), (max(L(29) - .3, noir - 4.55), "gateau_fete"), (noir, "gateau_noir"))
    plan(L(29) - .35, "gateau", 1.0, 1.24, dy1=70)
    titre("gateau", "22 MAI 1999", 1040, -640, 190, W(29, "vingt") - .05, t_out=noir)
    titre("gateau", "12 ANS", 1090, -330, 330, W(29, "douze") - .1, rgb=GOLD, hit=.4)
    maquette("ruines")
    plan(L(30) - .5, "ruines", 1.18, 1.0, dy0=100, dy1=0, go=.8)
    compte("ruines", 78, 0, -420, 460, W(30, "soixante") - .5, "JOURS DE BOMBARDEMENTS", cap=140, t_out=W(30, "À la mont") - .1)
    add(Stamp("DÉTRUITS", CASES["ruines"][0], CASES["ruines"][1] - 420, size=400, rot=-5, t_in=W(30, "détruits") - .1, rgb=RED))
    ombre("mur", L(31) - .5, .3, .66, L(32), z=30)
    plan(L(31) - .4, "mur", 1.30, 1.42, dx0=-120, dy0=-60, go=.6)

    # ================================================================ 5. Dix marks
    maquette("billet")
    plan(L(32) - .55, "billet", 1.0, 1.32, dy1=0, go=.8)
    titre("billet", "10 MARKS", -830, -400, 340, W(32, "Dix marks") - .1, t_out=L(33) - .3, rgb=GOLD, hit=.5)
    plan(L(33) - .35, "billet", 1.95, 2.15, dx0=40, dy0=-60, go=.7)
    titre("billet", "« C'EST TOUT CE QU'ON A »", 40, -330, 165, L(33) + .05, t_out=L(34) - .3)
    maquette("dettes")
    plan(L(34) - .4, "dettes", 1.0, 1.16, dx1=-160, dy1=60)
    plan(W(34, "Pour que") - .3, "dettes", 1.60, 1.72, dx0=1200, dy0=-140, go=.7)
    ex, ey = rel("europe", bel2); mx, my = rel("europe", mun)
    ville(bel2, "BELGRADE", L(35) - .1, size=1.25); ville(mun, "MUNICH", W(35, "Allemagne") - .2, side="left", size=1.25)
    add(Route(bel2, mun, L(35) + .5, dur=1.6, bend=-.22, width=22, rgb=GOLD))
    plan(L(35) - .7, "europe", 1.35, 1.14, dx0=ex - 100, dy0=170, dx1=(ex + mx) / 2 + 150, dy1=90, go=1.0)
    x, y = CASES["europe"]
    add(Titre("MOINS DE 14 ANS : NON", x + 820, y - 400, 190, W(35, "refuse") - .1, rgb=RED, hit=.4)); add(Titre("NOVAK : OUI", x + 820, y - 110, 280, W(35, "il dit") - .05, rgb=GOLD, hit=.6))
    maquette("depart")
    plan(L(36) - .45, "depart", 1.0, 1.20, dx1=-120, dy1=60, go=.7)
    titre("depart", "SEPTEMBRE 1999", 0, -610, 240, L(36) + .1, t_out=W(36, "Novak") - .1)
    titre("depart", "12 ANS", 0, -540, 330, W(36, "Il a douze") - .1, rgb=GOLD, hit=.4)

    # ================================================================ 6. Le champion qui s'écroule
    mxy = {n: rel("monde", p) for n, p in M.items()}
    for a, b in ((L(37) - .4, L(38)), (L(60) - .5, L(61))): ville(M["Belgrade"], "BELGRADE", a, side="left", size=1.4, t_out=b)
    for a, b in ((W(37, "Open") - .1, L(38)), (L(60) - .5, L(61)), (L(71) - .4, W(71, "À New"))): ville(M["Melbourne"], "MELBOURNE", a, side="left", size=1.4, t_out=b, haut=300)
    add(Route(M["Belgrade"], M["Melbourne"], L(37) - .1, dur=1.4, bend=-.18, width=24, t_out=L(38), rgb=GOLD))
    plan(L(37) - .7, "monde", 1.02, 1.10, dx0=60, dx1=140, dy1=40, go=1.0)
    x, y = CASES["monde"]
    add(Titre("OPEN D'AUSTRALIE 2008", x - 480, y + 330, 245, W(37, "Open") - .1, L(38), rgb=GOLD, hit=.6)); add(Titre("À 20 ANS", x - 520, y + 610, 250, W(37, "Open") + .35, L(38)))
    photo("nadal16", .50)
    plan(L(38) - .4, "nadal16", 1.0, 1.10, dx1=100, dy1=-20)
    titre("nadal16", "FEDERER", -930, -330, 400, W(38, "Fédéreur") - .1, hit=.4); titre("nadal16", "NADAL", -930, 130, 400, W(38, "Fédéreur") + .5, hit=.4)
    titre("nadal16", "RAFAEL NADAL, 2016", 330, 560, 95, L(38) + .1)
    maquette("plie")
    plan(W(38, "Et son propre") - .3, "plie", 1.0, 1.10)
    plan(L(39) - .2, "plie", 1.28, 1.50, dx1=40, dy0=60, dy1=230, go=1.0)
    titre("plie", "MELBOURNE, 2010", 0, -400, 230, L(39) + .1, t_out=W(39, "En plein") + .3)
    maquette("salon")
    plan(L(40) - .4, "salon", 1.0, 1.12)
    plan(W(40, "Pour lui") - .3, "salon", 1.75, 1.95, dx0=440, dy0=230, dx1=500, dy1=280, go=.9)
    plan(L(41) - .1, "salon", 1.95, 1.75, dx0=500, dy0=260, go=.5)
    add(Stamp("SANS GLUTEN", CASES["salon"][0] + 500, CASES["salon"][1] + 60, size=180, rot=-6, t_in=W(41, "gluten") - .1, rgb=RED))
    photo("herbe_vraie", .45)
    plan(L(42) - .45, "herbe_vraie", 1.0, 1.08, dx1=60, go=.55)
    titre("herbe_vraie", "2011", 0, -650, 340, L(42) - .05, hit=.5)
    compte("herbe_vraie", 70, -1180, 60, 640, W(42, "soixante") - .2, "VICTOIRES", dur=.7); compte("herbe_vraie", 6, 1230, 60, 640, W(42, "six dé") - .1, "DÉFAITES", dur=.3, rgb=CREAM)
    tirage("wimbledon11", -860, -130, 1560, -1.8, L(43) - .1, "2011")
    plan(L(43) - .4, "wimbledon11", 1.0, 1.05, dy0=-20)
    titre("wimbledon11", "3 JUILLET 2011", 960, -330, 270, L(43) + .15); titre("wimbledon11", "WIMBLEDON", 960, 80, 390, W(43, "Wimbledonne") - .1, rgb=GOLD, hit=.6)
    maquette("herbe")
    plan(W(43, "Il s'agenouille") - .4, "herbe", 1.0, 1.45, dx1=0, dy1=60)
    plan(L(44) - .4, "coupe", 1.02, 1.30, dx1=-90, dy1=60)
    titre("coupe", "N° 1 MONDIAL", 0, -660, 300, W(44, "numéro") - .1, t_out=W(44, "Et la coupe"), rgb=GOLD, hit=.6)

    # ================================================================ 7. Le dernier appel
    gc = [("AUSTRALIE", "dur", "2008", L(45) - .3, L(45) - .05), ("ROLAND-GARROS", "terre", "2016", L(45) - .2, W(52, "enfin") - .1), ("WIMBLEDON", "gazon", "2011", L(45) - .1, L(45) + .2), ("NEW YORK", "nuit", "2011", L(45), L(45) + .45)]
    add(Vitrine(CASES["quatre"], gc, ("OR OLYMPIQUE", "terre", "2024", W(63, "Sauf") - .1, W(67, "Il tombe"))))
    for t in (L(45) - .05, L(45) + .2, L(45) + .45): cue("pop", t, .5)
    plan(L(45) - .5, "quatre", 1.08, 1.11, dy0=-90, dy1=-120, go=.5)
    plan(W(45, "Roland") - .4, "quatre", 1.27, 1.32, dx0=-440, dy0=-190, dy1=-170, go=.7)
    anime("appel", (0, "appel", 0, False), (L(46) - .5, "appel"))
    plan(L(46) - .55, "appel", 1.0, 1.18, dx1=60, dy1=-40, go=.7)
    titre("appel", "MAI 2013", 0, -760, 230, L(46), t_out=W(46, "Concentre") - .1)
    titre("appel", "« CE TOURNOI, TU DOIS LE GAGNER »", 0, -735, 205, W(46, "Ce tournoi") - .1, rgb=GOLD)
    maquette("couloir")
    plan(L(47) - .4, "couloir", 1.0, 1.40, dx1=20, dy1=-60)
    maquette("lampe")
    plan(L(48) - .55, "lampe", 1.0, 1.10, go=.5)
    ombre("lampe", E(48) - .2, 1.8, .35, L(49))
    maquette("vestiaire")
    plan(L(49) - .55, "vestiaire", 1.0, 1.22, dx1=60, dy1=20, go=.7)
    titre("vestiaire", "« MA DEUXIÈME MÈRE »", 0, -630, 235, W(49, "deuxième") - .15, rgb=GOLD)
    add(Tableau(CASES["score13"], "ROLAND-GARROS · DEMI-FINALE 2013", []))
    titre("score13", "NADAL", -1150, 70, 330, L(50) + .1); titre("score13", "DJOKOVIC", 1120, 70, 330, L(50) + .3); titre("score13", "9 – 7", 0, 110, 560, W(50, "neuf") - .1, rgb=RED, hit=.6)
    titre("score13", "CINQUIÈME SET", 0, 560, 230, W(50, "cinquième") - .1)
    plan(L(50) - .4, "score13", 1.0, 1.06)
    plan(L(51) - .4, "lecon", 1.0, 1.10, dy1=-40, go=.8)
    titre("lecon", "WIMBLEDON 2014", 0, -790, 240, W(51, "Wimbledonne") - .1, t_out=W(51, "Ce titre") - .5)
    titre("lecon", "« CE TITRE EST POUR ELLE »", 0, -790, 235, W(51, "Ce titre") - .05, rgb=GOLD, hit=.4)
    plan(L(52) - .45, "quatre", 1.08, 1.11, dy0=-90, dy1=-120, go=.7)
    plan(W(52, "Roland") - .45, "quatre", 1.27, 1.32, dx0=-440, dy0=-190, dy1=-170, go=.7)
    cue("impact", W(52, "enfin") - .08, .8)
    maquette("coeur"); add(Coeur(CASES["coeur"], W(53, "il dessine") - .1, 1.5, L(54)))
    plan(L(53) - .4, "coeur", 1.55, 1.05, dy0=60, dy1=0)

    # ================================================================ 8. Seul contre le stade
    maquette("stade")
    plan(L(54) - .5, "stade", 1.0, 1.10, dy1=60, go=.7)
    titre("stade", "WIMBLEDON 2019", 0, -670, 280, L(54) + .1, t_out=W(54, "Et presque"), rgb=GOLD)
    plan(W(54, "Et presque") - .3, "stade", 1.38, 1.50, dy0=-330, dy1=-350, go=.9)
    x, y = CASES["stade"]
    plan(L(55) - .35, "stade", 1.24, 1.30, dy0=150, dy1=180, go=.7)
    titre("stade", "8 – 7", -640, -270, 440, W(55, "Fédéreur") - .1, t_out=L(57) - .35, hit=.4); titre("stade", "40 – 15", 640, -270, 440, W(55, "deux balles") - .1, t_out=L(57) - .35, rgb=RED, hit=.5)
    add(Balles(x, y - 20, 120, W(55, "balles") - .05, (W(56, "la première"), W(56, "la deuxième")), L(57) - .35))
    cue("pop", W(55, "balles") - .05, .6); cue("pop", W(55, "balles") + .17, .6); cue("impact", W(56, "la première"), .5); cue("impact", W(56, "la deuxième"), .8)
    plan(L(56) - .1, "stade", 1.42, 1.50, dy0=40, dy1=60, go=.6)
    cris = [(-40, -330, 360, -3), (-1080, -120, 230, 6), (1060, -150, 230, -5), (-960, -640, 190, -4), (930, -660, 200, 5), (-20, -760, 170, 2), (-1480, -430, 170, 8), (1480, -440, 170, -8), (-560, 70, 170, 3), (560, 60, 170, -3)]
    add(Cri(CASES["stade"], W(57, "Rodgeur") - .1, W(57, "Novak") - .15, L(58) - .3, cris))
    plan(L(57) - .4, "stade", 1.16, 1.24, dy0=-150, dy1=-150)
    plan(L(58) - .4, "stade", 1.0, 1.10, dy1=30, go=.6)
    add(Chrono(x, y - 330, 620, 297, W(58, "quatre") - .1, dur=1.6, caption="LA PLUS LONGUE FINALE DU TOURNOI", rgb=GOLD, cap=140, t_out=L(59) + .3))
    maquette("passeport")
    plan(L(59) - .45, "passeport", 1.0, 1.24, dx1=-150, dy1=170, go=.7)
    titre("passeport", "JANVIER 2022", 0, -535, 250, L(59) + .1, t_out=W(59, "L'Australie") + .3)
    add(Stamp("VISA ANNULÉ", CASES["passeport"][0] - 760, CASES["passeport"][1] + 450, size=250, rot=-9, t_in=W(59, "annule") + .15, rgb=RED))
    add(Route(M["Melbourne"], M["Belgrade"], L(60) - .1, dur=1.3, bend=.20, width=24, t_out=L(61), rgb=RED)); add(Route(M["Belgrade"], M["Melbourne"], W(60, "il revient") - .1, dur=1.0, bend=.30, width=24, t_out=L(61), rgb=GOLD))
    plan(L(60) - .55, "monde", 1.06, 1.10, dx0=60, dx1=120, dy1=30, go=.8)
    x, y = CASES["monde"]
    add(Titre("UN AN PLUS TARD", x - 560, y + 330, 230, W(60, "Un an") - .1, L(61))); add(Titre("IL GAGNE", x - 560, y + 640, 330, W(60, "Et il") - .05, L(61), rgb=GOLD, hit=.8))
    maquette("etreinte")
    plan(L(61) - .4, "etreinte", 1.0, 1.42, dx1=30, dy1=60)
    photo("newyork23", .555)
    plan(L(62) - .5, "newyork23", 1.0, 1.10, dx1=100, go=.7)
    titre("newyork23", "SEPTEMBRE 2023", -900, -640, 220, L(62) + .1); compte("newyork23", 24, -900, 180, 900, W(62, "Vingt-quatre") - .1, "TITRES DU GRAND CHELEM", cap=150)

    # ================================================================ 9. La terre de Paris
    plan(L(63) - .5, "quatre", 1.08, 1.11, dy0=-90, dy1=-120, go=.7)
    plan(W(63, "Sauf") - .35, "quatre", 1.86, 1.96, dy0=525, dy1=555, go=.8)
    maquette("genou")
    plan(L(64) - .45, "genou", 1.0, 1.10, dx1=-60)
    titre("genou", "ÉTÉ 2024", -1080, -640, 260, L(64) + .1, t_out=W(64, "un genou"))
    titre("genou", "37 ANS", -1080, -250, 420, W(64, "trente") - .1, t_out=W(64, "un genou"), rgb=GOLD, hit=.4)
    plan(W(64, "un genou") - .3, "genou", 1.50, 1.65, dx0=100, dy0=280, dx1=60, dy1=330, go=.8)
    titre("genou", "8 SEMAINES", 700, -120, 190, W(64, "huit") - .1, rgb=GOLD)
    add(Tableau(CASES["duel"], "FINALE OLYMPIQUE · PARIS 2024", []))
    titre("duel", "37 ANS", -960, 160, 540, L(65) + .1, hit=.4); titre("duel", "DJOKOVIC", -960, 430, 200, L(65) + .25); titre("duel", "21 ANS", 960, 160, 540, W(65, "Vingt") - .1, rgb=GOLD, hit=.5); titre("duel", "ALCARAZ", 960, 430, 200, W(65, "Alcar") - .1)
    plan(L(65) - .4, "duel", 1.0, 1.05)
    plan(L(66) - .3, "coeur", 1.30, 1.05, dy0=0, go=.6)
    titre("coeur", "ROLAND-GARROS", 0, -640, 340, W(66, "Roland") - .1, t_out=L(67) - .2, rgb=GOLD, hit=.6)
    ti = L(67) - .4
    anime("or", (0, "or", 0, False), (ti, "or"), (W(68, "Cette fois") - .5, "or", 170), or_=True)
    plan(ti, "or", 1.0, 1.36, dx1=0, dy1=170, go=.5)
    titre("or", "7-6   7-6", 0, -470, 380, L(67), t_out=W(67, "Il tombe") + .2, hit=.7); titre("or", "OR OLYMPIQUE", 0, -270, 340, W(67, "Ses mains") - .1, t_out=L(68), rgb=GOLD, hit=1.0)
    plan(L(68) - .5, "lampe", 1.05, 1.16, go=.8)
    plan(W(68, "Cette fois") - .45, "or", 1.55, 1.80, dx0=20, dy0=300, dx1=40, dy1=320, go=.8)

    # ================================================================ 10. 2026
    maquette("soir")
    plan(L(69) - .5, "soir", 1.0, 1.06, go=.7)
    photo("ao26", .62)
    plan(L(70) - .35, "ao26", 1.22, 1.32, dy0=-120, dy1=-150, go=.6)
    titre("ao26", "MELBOURNE, 2026", 0, -720, 270, L(70) + .1, t_out=W(70, "Il devient") - .1); titre("ao26", "38 ANS", -860, -130, 400, W(70, "trente") - .1, t_out=W(70, "Il devient") - .1, rgb=GOLD, hit=.4)
    titre("ao26", "BAT SINNER EN 5 SETS", 0, 340, 210, W(70, "Sinneur") - .1, t_out=W(70, "Il devient") - .5)
    plan(W(70, "Il devient") - .3, "ao26", 1.55, 1.36, dy0=-170, dy1=-140, go=.9)
    titre("ao26", "LE PLUS VIEUX FINALISTE", 0, 262, 230, W(70, "plus vieux") - .1, t_out=L(71) - .2, rgb=GOLD, hit=.5)
    a, b = mxy["Melbourne"], mxy["New York"]
    ville(M["New York"], "NEW YORK", W(71, "New York") - .1, size=1.4, t_out=L(72) + .3)
    plan(L(71) - .5, "monde", 1.35, 1.45, dx0=a[0] - 200, dy0=a[1], go=.8)
    add(Titre("FINALE PERDUE", M["Melbourne"][0] - 760, M["Melbourne"][1] - 610, 210, W(71, "perd") - .05, W(71, "À New") - .3, rgb=RED, hit=.4))
    plan(W(71, "À New") - .35, "monde", 1.35, 1.45, dx0=b[0] + 200, dy0=b[1], go=.9)
    add(Titre("1ER TOUR", M["New York"][0] + 330, M["New York"][1] - 270, 210, W(71, "premier") - .1, L(72), rgb=RED, hit=.4))
    add(Stamp("FINI ?", M["New York"][0] + 330, M["New York"][1] + 330, size=300, rot=-7, t_in=W(71, "fini") - .1, t_out=L(72), rgb=RED))
    p = mxy["Pékin"]
    ville(M["Pékin"], "PÉKIN", L(72) + .5, side="left", size=1.4, t_out=L(73) - .3); add(Route(M["New York"], M["Pékin"], L(72) - .4, dur=1.2, bend=.20, width=24, t_out=L(73) - .3, rgb=GOLD))
    plan(L(72) - .6, "monde", 1.30, 1.40, dx0=p[0] - 200, dy0=p[1] - 60, go=1.1)
    add(Titre("6 OCTOBRE", M["Pékin"][0] - 250, M["Pékin"][1] - 330, 230, W(72, "six oc") - .05, W(72, "gagne")))
    tirage("suisse26", 900, -130, 1560, 1.8, W(72, "il gagne") - .15, "BÂLE, OCT. 2026", fs=62)
    plan(W(72, "il gagne") - .5, "suisse26", 1.0, 1.06, dy0=-20)
    compte("suisse26", 102, -950, -60, 760, W(72, "cent deux") - .15, "TITRE", dur=.6, cap=200, suffix="E"); titre("suisse26", "39 ANS", -950, 620, 330, W(72, "trente") - .1, hit=.4)
    q = mxy["Riyad"]
    ville(M["Riyad"], "RIYAD", L(73) + .3, side="left", size=1.4, t_out=L(74))
    plan(L(73) - .5, "monde", 1.30, 1.42, dx0=q[0] - 150, dy0=q[1] - 40, go=.9)
    add(Titre("30 DÉCEMBRE", M["Riyad"][0] - 150, M["Riyad"][1] - 330, 250, W(73, "trente") - .05, W(73, "Près"), rgb=GOLD))
    plan(W(73, "Près") - .4, "soir", 1.22, 1.42, dx0=-300, dy0=140, dx1=-400, dy1=200, go=.8)
    titre("soir", "3 HEURES", -380, -130, 330, W(73, "trois") - .1, t_out=L(74) - .3)
    photo("or_paris", .30)
    plan(L(74) - .5, "or_paris", 1.0, 1.12, dx1=60, dy1=-40, go=.7)
    ombre("or_paris", L(74) - .5, .3, .18)
    titre("or_paris", "2028", -1060, 60, 620, W(74, "deux mille") - .1, rgb=GOLD, hit=.7)

    # ================================================================ 11. Le mur
    plan(L(75) - .85, "balkans", 1.35, 1.65, dx0=kx + 330, dy0=ky - 40, dx1=kx + 330, dy1=ky - 20, go=1.4)
    plan(W(75, "Vous vous") - .3, "mur", 1.0, 1.12, dx1=-60, dy1=-40, go=.8)
    maquette("herbes")
    plan(L(76) - .5, "herbes", 1.0, 1.25, dx1=0, dy1=140, go=.8)
    titre("herbes", "2016", 0, -500, 380, W(76, "deux mille") - .05, t_out=W(76, "Les trois") + .6, rgb=GOLD)
    maquette("troue")
    plan(L(77) - .45, "troue", 1.0, 1.20, go=.8)
    plan(L(78) - .4, "troue", 1.42, 1.58, dx0=40, dy0=-60, dy1=-40, go=1.0)
    titre("troue", "« IL A SURVÉCU AUX BOMBES »", 40, -470, 215, W(78, "survécu") - .3, t_out=W(78, "Et un mur") - .1, rgb=GOLD, hit=.6)
    titre("troue", "IL NE RATE JAMAIS", 40, -470, 255, W(78, "ne rate") - .1, t_out=L(79) - .2, hit=.5)
    f = L(79) - .45; coup = E(79) + .35                             # la raquette touche la balle à l'image 85 du clip : juste après « balle »
    refrappe = E(81) - .2
    anime("frappe", (0, "frappe", 0, False), (coup - 85 / 30, "frappe"), (refrappe - 85 / 30, "frappe"), (W(83, "balle") + .12 - 85 / 30, "frappe"))
    plan(f, "frappe", 1.0, 1.16, dx1=60, dy1=30, go=.7)
    maquette("deux")
    plan(W(80, "Comme") - .4, "deux", 1.0, 1.10, go=.7)
    plan(L(81) - .4, "entree", 1.25, 1.35, dy0=130, go=.4)
    plan(W(81, "les dettes") - .25, "dettes", 1.15, 1.2, dx0=-150, dy0=40, go=.35)
    plan(W(81, "les sifflets") - .25, "stade", 1.35, 1.42, dy0=-300, go=.35)
    plan(W(81, "Toute") - .35, "frappe", 1.12, 1.25, dx1=80, dy1=40, go=.5)
    plan(L(82) - .4, "deux", 1.08, 1.24, dy0=60, dy1=80, go=.7)
    for r in range(-2, RANGS + 2):                                  # le mur continue au-delà de l'écran, en béton nu
        for c in range(-3, COLS + 3):
            if not (0 <= r < RANGS and 0 <= c < COLS): add(Beton(c, r))
    tr = W(82, "Il apprenait") - .25
    plan(tr, (0, 0), .1085, .1045, go=2.5)
    coin = lambda c, r: (brique(c, r)[0] + (PW + 260) / 2, brique(c, r)[1] + (PH + 260) / 2)
    add(Rayons([(*coin(c, r), L_) for c, r, L_ in ((7, -1, 9000), (5, 0, 7000), (2, 0, 6000), (6, 1, 8000), (0, 1, 5000), (3, 2, 6500), (7, 3, 8000), (1, 4, 5500), (5, 4, 7000), (3, 5, 6000), (6, 6, 6000), (0, 6, 4500))], tr + 1.7, L(83) - .6))
    v = Voile((0, 0), tr + 1.6, 1.2, .0); add(v)
    add(Titre("LE MUR", 0, 1700, 5600, tr + 2.0, L(83) - .55, rgb=GOLD, sfx=False)); cue("impact", tr + 2.0, .8)

    # ================================================================ 12. À vous
    plan(L(83) - .75, "frappe", 1.0, 1.14, dx1=70, dy1=30, go=1.1)      # la caméra replonge dans le mur : la balle revient vers nous
    plan(L(84) - .4, "deux", 1.0, 1.03, go=.7)
    titre("deux", "QUEL SPORTIF ?", -985, -560, 270, W(84, "Quel sportif") - .05, t_out=L(85) - .2, rgb=GOLD, hit=.6)
    titre("deux", "QUELLE SPORTIVE ?", 860, -560, 270, W(84, "quelle") - .05, t_out=L(85) - .2, rgb=GOLD, hit=.6)
    plan(L(85) - .1, "deux", 1.03, 1.10, go=.4)
    titre("deux", "ÉCRIVEZ SON NOM EN COMMENTAIRE", 0, -640, 270, L(85) + .05, hit=.5)
    titre("deux", "MAQUETTES, VOIX ET MUSIQUE CRÉÉES AVEC UNE IA", 0, -865, 62, E(85) + .6, sfx=False)
    dx, dy = CASES["deux"]; add(Bouton(dx, dy - 420, "ABONNEZ-VOUS", 165, W(85, "Et abonnez") - .05, E(85) + .5))

    plans.sort(key=lambda p: p[0]); film.plans = plans
    for i, (t, go, a, b) in enumerate(plans):
        film.cam(t + go, *a); fin = plans[i + 1][0] if i + 1 < len(plans) else doc.duration
        assert fin > t + go + .1, (i, "plan trop court", round(t, 2), round(fin, 2)); film.cam(fin, *b)
    return film
