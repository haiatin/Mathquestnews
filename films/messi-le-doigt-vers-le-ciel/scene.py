"""LE DOIGT VERS LE CIEL : le trajet de Lionel Messi, de sa grand-mère au 31 décembre 2026. Horizontal 1920x1080.

Une carte du monde au centre, 48 panneaux autour, en spirale. La caméra suit le récit, revient sur la carte à chaque voyage,
puis recule à la fin sur tout le chemin. Tous les temps viennent de la voix : L(i) = début de la phrase i, W(i, "mot") = le mot prononcé.
"""
import json
import pathlib
from decor import (CARTE, CASES, CREAM, DARK, GOLD, LOOK, PH, PW, RED, SKY, Bois, Carton, Case, Compteur, Course, Etoile, Image, Lettre, Pays, Poussiere, Tableau, Tirage, Titre, Video, Voile)
from engine import Film, GeoMap, Route, Stamp, XMarker

R = {r["id"]: r for r in json.loads((pathlib.Path(__file__).parent / "reelles.json").read_text())}


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look=LOOK)
    film.fade_in, film.fade_out = 0.0, 0.8
    add, cue = film.add, film.cue
    plans = []

    def plan(t, at, z0, z1=None, dx0=0, dy0=0, dx1=None, dy1=None, r0=0.0, r1=0.0, go=0.6):
        """À t la caméra quitte le plan précédent ; à t + go elle est en place, puis dérive doucement jusqu'au plan suivant."""
        x, y = CASES[at] if isinstance(at, str) else at
        z1, dx1, dy1 = z1 or z0, dx0 if dx1 is None else dx1, dy0 if dy1 is None else dy1
        if isinstance(at, str):                                   # la caméra ne montre jamais le bord du panneau
            garde = lambda d, demi, vue: max(-max(0, demi - vue), min(max(0, demi - vue), d))
            dx0, dy0, dx1, dy1 = garde(dx0, PW / 2, 1955 / z0), garde(dy0, PH / 2, 1112 / z0), garde(dx1, PW / 2, 1955 / z1), garde(dy1, PH / 2, 1112 / z1)
        plans.append((t, go, (x + dx0, y + dy0, z0, r0), (x + dx1, y + dy1, z1, r1)))

    def titre(nom, txt, dx, dy, size, t, t_out=None, **k):
        x, y = CASES[nom]
        return add(Titre(txt, x + dx, y + dy, size, t, t_out, **k))

    def maquette(nom, fichier=None, cy=0.5, voile=170, or_=False):
        add(Image(fichier or nom, CASES[nom], cy, voile)); add(Poussiere(CASES[nom], sum(map(ord, nom)), n=54 if or_ else 26, or_=or_))

    def animee(nom, *plages, or_=False):
        """Une maquette qui bouge : (instant, suite d'images, première image, joue)."""
        add(Video(CASES[nom], [(*q, 0, True)[:4] if len(q) == 2 else q for q in plages])); add(Poussiere(CASES[nom], sum(map(ord, nom)), n=54 if or_ else 26, or_=or_))

    def credit(i):
        return f"PHOTO {R[i]['court']} · {R[i]['license']}".upper()

    def plein(nom, i, cy=0.5, voile=150):
        add(Image(i, CASES[nom], cy, voile, credit=f"{credit(i)} · {R[i]['annee']}"))

    def tirage(nom, i, dx, dy, w, rot, t, fs=84):
        x, y = CASES[nom]
        return add(Tirage(i, x + dx, y + dy, w, rot, t, R[i]["annee"], credit(i), fs))

    # ---------------------------------------------------------------- la carte, au centre
    d = doc.map("monde"); f = d["frame"]; K = 17860 / (f[2] - f[0])
    geo = add(GeoMap(d, K, (-(f[0] + f[2]) / 2 * K, -(f[1] + f[3]) / 2 * K), look=CARTE, relief_tile=5200))
    ros, bue, bar, par, mia, qat, rio = (geo.place(n) for n in ("Rosario", "Buenos Aires", "Barcelone", "Paris", "Miami", "Qatar", "Rio"))
    mil = lambda a, b, u=0.5: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

    def pays(nom, t, rgb=GOLD, a=0.55):
        add(Pays(geo, [nom], rgb, t, alpha=a))

    def ville(p, nom, t, side="right", size=3.2):
        add(XMarker(*p, nom, t, side=side, size=size, label_size=92))

    # ================================================================ 1. Le geste
    # L'accroche : on commence sur le penalty de 2022, coupé juste avant la frappe
    hit = L(50) - 0.05
    animee("tireur", (1.0, "tireur_lent"), (L(47) - 1, "tireur", 0, False), (hit - 1.2, "tireur"))
    animee("ciel", (L(102) - 0.3, "ciel"), (L(3) - 0.4, "ciel_lent", 144, True), (L(48) - 0.45, "ciel_lent")); animee("mamie", (L(4) - 0.6, "mamie"))
    plan(-1, "tireur", 1.06, 1.32, dx0=60, dy0=0, dx1=200, dy1=40, go=0.9)
    titre("tireur", "UN SEUL PENALTY", 80, -560, 430, -0.3, t_out=W(101, "Et l'Argentine") - .1, rgb=GOLD)
    titre("tireur", "CHAMPIONNE DU MONDE", 200, -510, 330, W(101, "championne") - .1, t_out=L(102) - .2)
    cue("impact", 0.03, .9)
    plan(L(102) - 0.42, "ciel", 1.0, 1.16, dy1=-60, go=.45)
    plan(W(102, "Et il") - .2, "ciel", 1.5, 1.72, dy0=-60, dy1=-110, go=.9)
    titre("ciel", "« ... »", 0, -400, 400, W(102, "murmure") - .05, t_out=L(103) - .3, rgb=GOLD)
    geste = R["geste"]
    plein("geste", "geste", cy=geste.get("cy", 0.3))
    fx, fy = geste.get("main", (0, -500))
    plan(L(103) - 0.36, "geste", 1.85, 1.95, dx0=fx, dy0=fy, go=0.4)
    titre("geste", "À QUI PARLE-T-IL ?", fx - 10, fy - 245, 265, L(103) + .02, t_out=L(1) - .3, rgb=GOLD, hit=.9)
    plan(L(1) - 0.35, "geste", 1.5, 1.42, dx0=fx, dy0=fy, go=0.9)
    plan(L(2) - 0.1, "geste", 1.0, 1.10, dy1=-60, go=1.4)
    plan(L(3) - 0.35, "ciel", 1.0, 1.05, go=0.7)
    plan(W(3, "femme") - 0.3, "ciel", 1.42, 1.62, dy0=-380, dy1=-520, go=1.5)
    plan(L(4) - 0.4, "mamie", 1.0, 1.12, dx1=-160, dy1=60, go=0.7)
    titre("mamie", "CELIA", -1350, -560, 420, W(4, "Celia") - 0.1, t_out=L(5) - 0.2, rgb=GOLD)
    plan(L(5) - 0.1, "mamie", 1.0, 1.05, go=1.2)
    titre("mamie", "LE DOIGT VERS LE CIEL", 0, -600, 455, W(5, "monde") - 0.1, hit=0.6)
    cue("impact", W(5, "Lionel"), 0.4)
    plan(L(104) - 0.3, "terrain", 1.24, 1.42, dx0=-120, dy0=40, dx1=-240, dy1=60, go=0.7)
    titre("terrain", "2 MOTS", 330, -350, 380, W(104, "deux") - .1, t_out=L(6) - .3, rgb=GOLD, hit=.7)

    # ================================================================ 2. Rosario
    ville(ros, "ROSARIO", L(6) + 0.1)
    pays("Argentina", L(6) + 0.2, SKY)
    plan(L(6) - 0.75, ros, 0.42, 0.66, dx0=500, dy0=-250, dx1=700, dy1=-180, go=1.1)
    add(Titre("24 JUIN 1987", ros[0] + 1500, ros[1] - 700, 420, W(6, "vingt") - 0.1, W(6, "naît") + 1.4, rgb=GOLD, hit=0.5))
    add(Bois(CASES["maison"]))
    tirage("maison", "maison2", -850, -70, 1560, -2.4, W(6, "naît") - 0.3)
    tirage("maison", "maison3", 880, -60, 1560, 2.2, L(7) + 0.5)
    plan(W(6, "naît") - 0.4, "maison", 1.28, 1.36, dx0=-800, dy0=-30, go=0.7)
    plan(L(7) + 0.2, "maison", 1.02, 1.06, dy0=-30, go=0.9)
    titre("maison", "LA MAISON DE SON ENFANCE", 0, -840, 150, L(7) + 0.7, rgb=GOLD)
    maquette("classe"); maquette("terrain"); animee("banc", (W(15, "elle meurt") - .9, "banc"))
    plan(L(8) - 0.3, "classe", 1.0, 1.24, dx1=60, dy1=180)
    plan(L(9) - 0.35, "terrain", 1.0, 1.06)
    titre("terrain", "GRANDOLI · 1991", 0, -640, 360, W(9, "Grandoli") - 1.2, t_out=L(10) - 0.2)
    titre("terrain", "IL A 4 ANS", 0, -360, 240, W(9, "quatre ans") - 0.05, t_out=L(10) - 0.2, rgb=GOLD)
    plan(L(10) - 0.2, "terrain", 1.22, 1.34, dx0=-160, dy0=40, dx1=-240, dy1=60, go=1.0)
    titre("terrain", "« METS-LE »", -200, -430, 380, W(10, "Mets") - 0.12, t_out=L(11) - 0.1, rgb=GOLD, hit=0.6)
    plan(L(11) - 0.1, "terrain", 1.40, 1.50, dx0=240, dy0=100, go=0.9)
    # le premier dribble
    p0, p1, p2 = W(13, "dribble"), W(13, "deux") - 0.05, W(13, "trois") - 0.05
    j3 = [((.40, .56), p0), ((.56, .42), p1), ((.72, .57), p2)]
    add(Course(CASES["dribble"], [(.14, .50), (.25, .53), (.40, .44), (.56, .55), (.72, .44), (.90, .50)],
               [W(12, "deuxième") - 0.1, W(12, "pied"), p0, p1, p2, p2 + 0.9], joueurs=j3))
    plan(L(12) - 0.3, "dribble", 1.15, 1.18, dx0=-420, go=0.6)
    plan(L(13) - 0.1, "dribble", 1.0, 1.05, go=1.0)
    for n, ((a, b), ti) in enumerate(j3, 1):
        titre("dribble", str(n), (a - .5) * PW, -560, 420, ti, t_out=L(14) - 0.1, rgb=GOLD, hit=0.45)
    titre("dribble", "« CELUI-LÀ, JE NE LE SORS", 0, -540, 330, L(14) + 0.05); titre("dribble", "PLUS DE L'ÉQUIPE »", 0, -190, 330, W(14, "sors"))
    plan(L(15) - 0.4, "banc", 1.0, 1.08, dx1=60, dy1=40, go=0.8)
    titre("banc", "MAI 1998", 0, -600, 380, W(15, "mai") - 0.1, t_out=E(15) + 0.4, rgb=CREAM)
    add(Voile(CASES["banc"], W(15, "meurt") - 0.2, 2.0, 0.34))
    plan(E(15) + 0.2, "banc", 1.36, 1.62, dx0=60, dy0=60, dx1=40, dy1=-60, go=2.2)

    # ================================================================ 3. L'enfant trop petit
    animee("jongle", (L(17) - .5, "jongle")); animee("ocean", (W(20, "père") - .6, "ocean"), (L(61) - .4, "ocean_lent"))
    for n in ("toise", "soin", "serviette"):
        maquette(n)
    plan(L(17) - 0.5, "jongle", 1.0, 1.10, dy1=40, go=0.8)
    titre("jongle", "NEWELL'S", 0, -620, 360, W(17, "Newell") + 0.1, t_out=W(17, "stade") - 0.3)
    titre("jongle", "« MARADOOO ! »", 0, -300, 330, W(17, "chante"), rgb=GOLD, hit=0.6)
    plan(W(17, "chante") - 0.5, "jongle", 1.25, 1.36, dy0=130, dy1=150, go=1.0)
    plan(L(18) - 0.3, "toise", 1.0, 1.06)
    add(Compteur(CASES["toise"][0] + 1080, CASES["toise"][1] - 380, 500, 111, W(18, "mètre") - 0.7, dur=0.8, suffix=" CM", caption="À 10 ANS", rgb=GOLD, t_out=W(18, "hormone") - .6))
    plan(W(18, "hormone") - 0.4, "toise", 1.45, 1.6, dx0=100, dy0=330, dx1=60, dy1=380, go=1.1)
    plan(L(19) - 0.3, "soin", 1.04, 1.22, dx1=260, dy1=150)
    ville(bar, "BARCELONE", W(20, "treize") - 0.1)
    add(Route(ros, bar, L(20) + 0.6, dur=2.0, bend=-0.16, width=42, rgb=GOLD))
    pays("Spain", W(20, "treize") - 0.1, (214, 60, 50))
    plan(L(20) - 0.6, mil(ros, bar, .45), 0.235, 0.255, dx0=-200, go=0.9)
    add(Titre("SEPTEMBRE 2000", *mil(ros, bar, .1)[:1], ros[1] - 3300, 760, L(20) + 0.1, L(21) - 0.2))
    plan(W(20, "père") - 0.7, "ocean", 1.0, 1.10, dx1=120, dy1=-40, go=0.8)
    titre("ocean", "13 ANS", -960, -480, 380, W(20, "père") - 0.1, t_out=L(21) - .1, rgb=GOLD)
    plan(L(21) - 0.35, "serviette", 1.0, 1.16, dx1=-30, dy1=20)
    titre("serviette", "14 DÉCEMBRE 2000", 0, -600, 320, L(21) + 0.3)

    # ================================================================ 4. Barcelone
    for n in ("p2005", "getafe", "fete2009"):
        add(Bois(CASES[n]))
    tirage("p2005", "p2005", 980, -150, 1010, 2.6, L(22) + 0.05, fs=64)
    titre("p2005", "16 OCTOBRE 2004", -740, -420, 325, L(22) + 0.4)
    titre("p2005", "17 ANS", -760, 180, 600, W(22, "dix-sept") - 0.1, rgb=GOLD, hit=0.5)
    plan(L(22) - 0.35, "p2005", 1.0, 1.06, dy0=-20)
    b0 = W(23, "Ronaldinho")
    add(Course(CASES["but1"], [(.38, .22), (.55, .40), (.67, .55), (.80, .33), (.965, .50)], [b0, b0 + .8, W(23, "pique") - .3, W(23, "gardien") - .5, W(23, "Premier but") - .1], sol=(42, 92, 58),
               joueurs=[((.82, .52), W(23, "gardien") - .5)]))
    plan(L(23) - 0.3, "but1", 1.0, 1.04, dx0=60, dx1=110)
    titre("but1", "1ER MAI 2005", -760, -560, 310, L(23) + 0.2)
    titre("but1", "PREMIER BUT", -560, 380, 480, W(23, "Premier but") - 0.1, rgb=GOLD, hit=0.8)
    tirage("getafe", "getafe", -960, -170, 1720, -2.2, L(24) + 0.05)
    plan(L(24) - 0.35, "getafe", 1.22, 1.30, dx0=-880, dy0=-120, dx1=-840, dy1=-100)
    plan(W(24, "soixante") - .5, "getafe", 1.0, 1.03, dy0=-20, go=.8)
    add(Compteur(CASES["getafe"][0] + 1090, CASES["getafe"][1] - 330, 480, 62, W(24, "soixante") - .1, dur=0.8, suffix=" M", cap=140, caption="BALLON AU PIED", rgb=GOLD))
    add(Compteur(CASES["getafe"][0] + 1090, CASES["getafe"][1] + 380, 480, 6, W(24, "six ad") - .1, dur=0.6, caption="ADVERSAIRES", rgb=CREAM))
    tirage("fete2009", "fete2009", -680, -170, 2080, 1.8, L(25) + 0.05)
    plan(L(25) - 0.35, "fete2009", 1.0, 1.03, dy0=-20)
    titre("fete2009", "6 / 6", 1150, -300, 540, W(25, "Six") - .05, rgb=GOLD, hit=0.6)
    titre("fete2009", "TROPHÉES EN 2009", 1150, -90, 150, W(25, "Six") + .2)
    titre("fete2009", "1ER BALLON D'OR", 1150, 330, 200, W(25, "premier") - .05, rgb=GOLD)
    add(Video(CASES["p2012"], [(L(26) - 0.6, "campnou", 0, True)], voile=150, credit="IMAGE TIRÉE DE LA VIDÉO DE MARC CLUET · CC BY 3.0 · 24 AVRIL 2012"))      # une vraie vidéo, filmée des tribunes
    plan(L(26) - 0.35, "p2012", 1.0, 1.08, dy0=-20)
    titre("p2012", "2012", -1130, 40, 760, L(26) + .15, t_out=W(26, "Quatre") + .1)
    v = Voile(CASES["p2012"], W(26, "buts") - .3, .6, .5); v.z = 8; add(v)                     # sous la photo, au-dessus de la vidéo
    tirage("p2012", "p2012", -760, -40, 1700, -1.8, W(26, "buts") - .1)
    add(Compteur(CASES["p2012"][0] + 1130, CASES["p2012"][1] + 20, 900, 91, W(26, "Quatre") - .1, dur=1.1, caption="BUTS EN UNE ANNÉE", rgb=GOLD, cap=150))
    add(Bois(CASES["barca"]))
    tirage("barca", "barca", -700, -150, 1880, 1.6, L(27) + .05)
    plan(L(27) - 0.35, "barca", 1.0, 1.04, dy0=-20)
    titre("barca", "4", 1150, -330, 560, W(27, "Quatre") + .05, rgb=GOLD, hit=0.5); titre("barca", "LIGUES DES CHAMPIONS", 1150, -130, 150, W(27, "Quatre") + .25)
    titre("barca", "10", 1150, 440, 560, W(27, "Dix") - .05, rgb=GOLD, hit=0.5); titre("barca", "TITRES D'ESPAGNE", 1150, 640, 150, W(27, "Dix") + .15)

    # ================================================================ 5. La blessure bleue et blanche
    for n in ("argentine", "rouge", "pekin"):
        add(Bois(CASES[n]))
    tirage("argentine", "arg2007", 0, -170, 990, -1.6, L(28) + .3, fs=60)
    plan(L(28) - 0.4, "argentine", 1.0, 1.14, dy0=-40, dy1=-80, go=0.8)
    add(Carton(CASES["rouge"][0] + 950, CASES["rouge"][1] - 130, 1250, W(29, "Carton") - .1))
    titre("rouge", "17 AOÛT 2005", -850, -480, 340, L(29) + .3)
    add(Compteur(CASES["rouge"][0] - 850, CASES["rouge"][1] + 220, 760, 47, W(29, "quarante") - .5, dur=0.8, caption="SECONDES SUR LE TERRAIN", rgb=RED))
    plan(L(29) - 0.35, "rouge", 1.0, 1.06, dy0=-20)
    tirage("pekin", "pekin", -520, -170, 2400, -1.4, L(30) + .05)
    plan(L(30) - 0.35, "pekin", 1.0, 1.03, dy0=-20)
    titre("pekin", "PÉKIN", 1290, -420, 370, L(30) + .5); titre("pekin", "2008", 1290, -60, 370, L(30) + .7); titre("pekin", "OR", 1290, 420, 480, W(30, "or oly") - .05, rgb=GOLD, hit=0.6)
    plein("finale14", "finale14", cy=R["finale14"].get("cy", .4)); plein("larmes", "larmes", cy=R["larmes"].get("cy", .3))
    plan(L(31) - 0.35, "finale14", 1.0, 1.10, dx1=R["finale14"].get("dx", 0), dy1=40)
    titre("finale14", "FINALE", -930, -330, 420, W(31, "finale") - .1); titre("finale14", "DU MONDIAL 2014", -930, -70, 200, W(31, "finale") + .15)
    add(Stamp("PERDUE", CASES["finale14"][0] - 930, CASES["finale14"][1] + 420, size=360, rot=-8, t_in=W(31, "prolongation") - .1, rgb=RED))
    plan(L(32) - 0.35, "larmes", 1.0, 1.10, dy1=-20)
    plan(W(32, "larmes") - .7, "larmes", 1.5, 1.62, dx0=R["larmes"].get("dx", 0), dy0=R["larmes"].get("dy", 0), go=1.1)
    maquette("penalty")
    add(Voile(CASES["penalty"], L(34) - .2, 1.0, .20))
    plan(L(33) - 0.35, "penalty", 1.0, 1.05)
    for k, (an, ti) in enumerate((("2007", L(33) + .1), ("2014", L(33) + .45), ("2015", W(33, "Perdue") - .1), ("2016", W(34, "rate") - .1))):
        titre("penalty", an, -1260 + k * 840, -520, 340, ti, t_out=L(35) - .55, rgb=RED if k > 1 else CREAM, hit=.5 if k > 1 else None)
    titre("penalty", "FINALES PERDUES AVEC L'ARGENTINE", 0, -310, 140, L(33) + .8, t_out=L(35) - .55)
    plan(L(34) - 0.1, "penalty", 1.04, 1.12, dy0=20, dy1=40, go=1.2)
    add(Voile(CASES["penalty"], L(35) - .5, .8, .72))
    plan(L(35) - 0.5, "penalty", 1.0, 1.05, go=.8)
    titre("penalty", "« LA SÉLECTION,", 0, -200, 420, L(35) + .05); titre("penalty", "C'EST FINI POUR MOI »", 0, 240, 420, W(35, "fini") - .2)
    plein("retour", "retour", cy=R["retour"].get("cy", .3))
    plan(L(36) - 0.4, "retour", 1.0, 1.12, dx1=R["retour"].get("dx", 0), dy1=-40, go=.8)
    titre("retour", "IL REVIENT", R["retour"].get("tx", 850), 330, 400, W(36, "il revient") - .1, rgb=GOLD, hit=0.6)

    # ================================================================ 6. L'été des larmes
    add(XMarker(*rio, "MARACANÃ", W(37, "Maracan") - .1, L(39), size=3.2, label_size=92))
    add(Pays(geo, ["Brazil"], (230, 206, 60), L(37) + .2, L(39), alpha=.35))
    plan(L(37) - 0.6, mil(ros, rio), 0.46, 0.56, dx0=500, dy0=-150, go=.9)
    add(Titre("ARGENTINE 1 – 0 BRÉSIL", mil(ros, rio)[0] + 900, rio[1] - 1150, 440, W(37, "bat") - .1, L(39), rgb=GOLD, hit=0.6))
    maquette("genoux"); maquette("micros")
    add(Poussiere(CASES["genoux"], 9, 50, or_=True))
    plan(L(38) - 0.35, "genoux", 1.0, 1.14, dy1=60)
    plan(W(38, "Après") - .3, "genoux", 1.45, 1.62, dy0=260, dy1=300, go=1.2)
    titre("genoux", "10 JUILLET 2021", 0, -650, 300, L(38) + .2, t_out=W(38, "Après") - .4)
    titre("genoux", "ENFIN", 0, -20, 380, W(38, "enfin") - .1, rgb=GOLD, hit=0.7)
    plan(L(39) - 0.35, "micros", 1.0, 1.05, go=.8)
    plan(L(40) - 0.1, "micros", 1.06, 1.0, dx0=120, dy0=30, dx1=40, dy1=0, go=1.2)
    titre("micros", "8 AOÛT 2021", 1080, -720, 230, L(40) + .2)
    x, y = CASES["micros"]
    add(Compteur(x + 1150, y - 230, 480, 672, W(40, "cent") - .5, dur=1.1, caption="BUTS", rgb=GOLD))
    add(Compteur(x + 1150, y + 440, 480, 35, W(40, "Trente") - .1, dur=.8, caption="TROPHÉES", rgb=GOLD))
    add(Voile(CASES["micros"], W(40, "Et c'est") - .1, .9, .50))
    ville(par, "PARIS", L(41) + .5)
    pays("France", L(41) + .5, (70, 110, 190))
    add(Route(bar, par, L(41) - .1, dur=.9, bend=.35, width=26, rgb=GOLD))
    plan(L(41) - 0.7, mil(bar, par), 0.80, 0.95, dx0=250, go=.9)
    add(Bois(CASES["psg"])); add(Bois(CASES["trio"]))
    tirage("psg", "psg", 900, -150, 1090, 2.4, W(41, "numéro") - .5, fs=64)
    plan(W(41, "Il reprend") - .3, "psg", 1.0, 1.06, dy0=-20)
    titre("psg", "PARIS", -800, -380, 480, W(41, "Il reprend")); titre("psg", "N° 30", -800, 240, 760, W(41, "trente") - .1, rgb=GOLD, hit=.6)
    plein("trio", "trio", cy=R["trio"].get("cy", .4))
    plan(L(42) - 0.35, "trio", 1.0, 1.04, dx1=20)
    titre("trio", "2 SAISONS", 1120, -430, 270, L(42) + .2, t_out=W(42, "Mais")); titre("trio", "2 TITRES", 1120, -120, 270, W(42, "deux titres") - .1, t_out=W(42, "Mais"))
    titre("trio", "7E BALLON D'OR", 1190, 190, 180, W(42, "septième") - .1, t_out=W(42, "Mais"), rgb=GOLD)
    plan(W(42, "Mais") - .2, "trio", 1.16, 1.22, dx0=R["trio"].get("dx", 0), dy0=40, go=1.3)
    add(Voile(CASES["trio"], W(42, "Mais") - .1, 1.2, .35))

    # ================================================================ 7. Le Qatar
    ville(qat, "QATAR", L(43) + .7, side="left")
    pays("Qatar", L(43) + .5, GOLD, .9)
    add(Route(par, qat, L(43) - .2, dur=1.3, bend=-.14, width=42, rgb=GOLD))
    plan(L(43) - 0.8, mil(par, qat, .55), 0.34, 0.42, dy0=100, go=1.0)
    maquette("qatar", "penalty"); add(Voile(CASES["qatar"], 0, .1, .25))
    plan(W(43, "Sa cinq") - .3, "qatar", 1.0, 1.04, dy0=-20)
    titre("qatar", "5E COUPE DU MONDE", 0, -560, 360, W(43, "cinquième") - .1); titre("qatar", "35 ANS", 0, -60, 640, W(43, "trente") - .1, rgb=GOLD, hit=.5)
    q = W(45, "ne perd") - .2
    res = [("ARGENTINE", "1 – 2", "ARABIE SAOUDITE", W(44, "défaite") - .1, RED), ("ARGENTINE", "2 – 0", "MEXIQUE", q, GOLD), ("ARGENTINE", "2 – 0", "POLOGNE", q + .22, GOLD), ("ARGENTINE", "2 – 1", "AUSTRALIE", q + .44, GOLD),
           ("ARGENTINE", "2 – 2", "PAYS-BAS (TIRS AU BUT)", q + .66, GOLD), ("ARGENTINE", "3 – 0", "CROATIE", q + .88, GOLD)]
    add(Tableau(CASES["scores"], "COUPE DU MONDE 2022", res, pas=222, taille=190))
    for r in res:
        cue("pop", r[3], .5)
    plan(L(44) - 0.35, "scores", 1.12, 1.16, dy0=-320, go=.6)
    plan(L(45) - 0.1, "scores", 1.0, 1.03, go=.8)
    plein("finale22", "finale22", cy=.5)
    plan(L(46) - 0.35, "finale22", 1.0, 1.10)
    titre("finale22", "18 DÉCEMBRE 2022", 0, -640, 300, L(46) + .15, t_out=W(46, "Trois") - .3)
    titre("finale22", "ARGENTINE 3 – 3 FRANCE", 0, -580, 360, W(46, "Trois") - .1, rgb=GOLD, hit=.6)
    animee("coupe", (W(50, "L'Argentine") - .3, "coupe"), or_=True)
    plan(L(47) - 0.35, "tireur", 1.0, 1.20, dx1=-60, dy1=80)
    x, y = CASES["ciel"]
    et = (x, y - 852)
    plan(L(48) - 0.45, "ciel", 1.05, 1.20, dy0=300, dy1=150, go=.9)
    titre("ciel", "« ÇA PEUT ÊTRE AUJOURD'HUI »", 0, -335, 270, W(48, "peut") - .15, t_out=L(49) - .2)
    plan(L(49) - 0.2, "ciel", 1.45, 1.75, dy0=-380, dy1=-600, go=1.6)
    titre("ciel", "« MAMIE » ?", 0, -330, 330, W(49, "mamie") - .1, t_out=W(49, "Lui"), rgb=GOLD)
    plan(L(50) - 1.05, "tireur", 1.1, 1.22, dx0=260, dy0=30, go=.45)
    plan(W(50, "L'Argentine") - .35, "coupe", 1.0, 1.04, go=.5)
    add(Stamp("CHAMPION DU MONDE", CASES["coupe"][0], CASES["coupe"][1] - 755, size=270, rot=-2, t_in=W(50, "championne") - .05, rgb=GOLD))
    cue("impact", L(50) + .02, .6)

    # ================================================================ 8. Miami
    ville(mia, "MIAMI", W(51, "Floride") - .2)
    pays("United States of America", W(51, "Floride") - .4, (240, 150, 170), .5)
    add(Route(par, mia, L(51) + 1.4, dur=1.7, bend=-.18, width=42, rgb=GOLD))
    plan(L(51) - 0.7, mil(par, mia), 0.24, 0.27, dy0=200, go=1.0)
    add(Tableau(CASES["classement"], "CHAMPIONNAT NORD-AMÉRICAIN · JUILLET 2023", []))
    titre("classement", "29E", -560, 260, 900, W(52, "dernier") - .15, rgb=RED, hit=.7); titre("classement", "SUR 29", 780, 260, 520, W(52, "dernier") + .15)
    titre("classement", "INTER MIAMI", 0, -480, 330, W(52, "Inter") - .1); titre("classement", "0 TROPHÉE DEPUIS SA CRÉATION", 0, 640, 200, W(52, "jamais") - .1, rgb=GOLD)
    plan(L(52) - 0.4, "classement", 1.0, 1.06)
    for n in ("miami23", "ballon8", "titre25"):
        add(Bois(CASES[n]))
    tirage("miami23", "miami23", -600, -170, 2300, -1.6, L(53) + .05)
    plan(L(53) - 0.35, "miami23", 1.0, 1.03, dy0=-20)
    titre("miami23", "COUP FRANC", 1270, -430, 220, W(53, "coup") - .1); titre("miami23", "BUT", 1270, 120, 560, W(53, "But") - .1, rgb=GOLD, hit=.8)
    add(Stamp("1ER TROPHÉE", CASES["miami23"][0] + 1220, CASES["miami23"][1] + 500, size=200, rot=-6, t_in=W(54, "premier") - .05, rgb=GOLD))
    plan(L(54) - 0.1, "miami23", 1.03, 1.06, dx0=30, dy0=0, dx1=50, dy1=10, go=1.2)
    tirage("ballon8", "ballon8", -900, -150, 1090, 1.6, L(55) + .05)
    plan(L(55) - 0.35, "ballon8", 1.0, 1.03, dy0=-20)
    titre("ballon8", "8E", 1270, -200, 640, W(55, "huitième") - .1, rgb=GOLD, hit=.6); titre("ballon8", "BALLON D'OR", 1270, 60, 210, W(55, "huitième") + .2)
    tirage("titre25", "miami25", -1050, -150, 990, -2.6, W(55, "deuxième") - .2, fs=60)
    plan(W(55, "deuxième") - .45, "titre25", 1.0, 1.05, dy0=-20)
    titre("titre25", "COPA AMÉRICA 2024", 720, -330, 295, W(55, "Copa") - .1); titre("titre25", "CHAMPION 2025", 720, 160, 380, W(55, "champion") - .1, rgb=GOLD, hit=.6)

    # ================================================================ 9. 2026
    add(Bois(CASES["egypte"]))
    tirage("egypte", "egypte", 900, -150, 990, 2.4, L(56) + .05, fs=60)
    plan(L(56) - 0.4, "egypte", 1.0, 1.06, dy0=-20, go=.8)
    titre("egypte", "2026", -780, -420, 620, L(56) + .1, hit=.6); titre("egypte", "6E COUPE DU MONDE", -780, -120, 260, W(56, "sixième") - .1); titre("egypte", "39 ANS", -780, 300, 380, W(56, "trente") - .1, t_out=L(57) - .1, rgb=GOLD)
    add(Compteur(CASES["egypte"][0] - 780, CASES["egypte"][1] + 440, 560, 8, W(57, "huit") - .15, dur=.6, caption="BUTS", rgb=GOLD))
    plein("espagne", "espagne", cy=R["espagne"].get("cy", .35))
    plan(L(58) - 0.35, "espagne", 1.0, 1.10, dx1=R["espagne"].get("dx", 0), dy1=40)
    titre("espagne", "ESPAGNE 1 – 0 ARGENTINE", 0, 590, 320, W(58, "Espagne") - .1, hit=.5)
    plan(L(59) - 0.5, mil(ros, bar, .5), 0.235, 0.25, go=.9)
    add(Route(bar, ros, L(59) + .2, dur=2.4, bend=.10, width=42, rgb=RED))
    maquette("lettre")
    plan(L(60) - 0.4, "lettre", 1.0, 1.10, dx1=-80, dy1=60, go=.8)
    plan(W(60, "Mais") - .2, "lettre", 1.35, 1.55, dx0=-180, dy0=220, go=1.3)
    add(Voile(CASES["lettre"], W(60, "Son père") - .3, 1.4, .30))
    plan(L(61) - 0.45, "ocean", 1.10, 1.28, dx0=60, dy0=80, dx1=20, dy1=220, go=1.0)
    titre("ocean", "JORGE MESSI", 690, 560, 300, L(61) + .6)
    citation = [("« Me vacié, ya no tengo más para dar. »", -320, 250, W(62, "Je me") - .1, 1.5), ("Je me suis vidé. Je n'ai plus rien à donner.", 260, 200, W(62, "Je me") + 1.0, 1.4)]
    add(Lettre(CASES["citation"], citation))
    cue("pencil", W(62, "Je me"), .7); cue("pencil", W(62, "Je n'ai"), .6)
    plan(L(62) - 0.45, "citation", 1.0, 1.10, dy1=-40, go=.8)
    maquette("micro")
    plan(L(63) - 0.45, "micro", 1.0, 1.06, go=.8)
    titre("micro", "6 OCTOBRE 2026", 0, -790, 220, L(63) + .15)
    add(Compteur(CASES["micro"][0], CASES["micro"][1] - 420, 400, 208, W(63, "deux cent") - .2, dur=1.0, caption="MATCHS AVEC L'ARGENTINE", rgb=GOLD, t_out=L(64) - .2, cap=130))
    plan(L(64) - 0.2, "micro", 1.40, 1.58, dx0=80, dy0=150, dy1=130, go=1.5)

    # ================================================================ 10. Aujourd'hui
    plan(L(65) - 0.7, ros, 0.42, 0.62, dx0=900, dy0=-300, dx1=950, dy1=-220, go=1.1)
    add(Titre("31 DÉCEMBRE 2026", ros[0] + 1750, ros[1] - 820, 420, W(65, "trente") - .1, L(67), rgb=GOLD))
    for k, (dx, dy) in enumerate(((-330, -430), (-90, -520), (150, -540), (390, -480), (590, -380))):
        ti = W(66, "Antonela") - .1 + (0 if k == 0 else .35 if k == 1 else W(66, "leurs") - W(66, "Antonela") - .1 + (k - 2) * .16)
        add(Etoile(ros[0] + dx, ros[1] + dy, 70 if k < 2 else 50, ti, L(67) + .3, ph=k))
    maquette("vide")
    plan(L(67) - 0.12, "vide", 1.0, 1.14, dy1=60, go=.8)
    titre("vide", "« METS-LE »", 0, -560, 330, W(67, "Mets") - .1, rgb=GOLD)
    plein("chiffres", "portrait", cy=R["portrait"].get("cy", .3))
    add(Voile(CASES["chiffres"], L(68) - .6, .3, .34))
    plan(L(68) - 0.4, "chiffres", 1.0, 1.07)
    for (n, cap, w), dx, dy in zip((("39", "ANS", "trente"), ("900+", "BUTS", "neuf"), ("8", "BALLONS D'OR", "Huit"), ("1", "COUPE DU MONDE", "Une Coupe")), (-1100, 1100, -1100, 1100), (-280, -280, 480, 480)):
        titre("chiffres", n, dx, dy, 640, W(68, w) - .1, rgb=GOLD, hit=.5); titre("chiffres", cap, dx, dy + 210, 170, W(68, w) + .15)
    add(Bois(CASES["miami25"]))
    plein("miami25", "nycfc", cy=R["nycfc"].get("cy", .35))
    plan(L(69) - 0.35, "miami25", 1.0, 1.10, dx1=R["nycfc"].get("dx", 0))
    titre("miami25", "2028", R["nycfc"].get("tx", 1000), 0, 640, W(69, "deux mille") + .3, rgb=GOLD, hit=.5)
    plan(L(70) - 0.45, "geste", 1.08, 1.55, dx1=fx, dy1=fy, go=.9)
    animee("deux", (L(71) - .5, "deux"))
    plan(L(71) - 0.5, "deux", 1.0, 1.14, dy1=-160, go=.9)
    end = doc.duration
    x, y = CASES["deux"]
    tr = E(71) + .55
    plan(tr, (0, -2350), 0.0725, 0.0705, go=1.9)
    haut = -3.5 * 2870 - PH / 2
    add(Etoile(-1000, haut - 3700, 640, tr + .5)); add(Etoile(1000, haut - 4200, 640, tr + .7, ph=1.6))
    add(Titre("LE DOIGT VERS LE CIEL", 0, haut - 750, 2300, tr + .9, rgb=GOLD, sfx=False))
    add(Titre("MAQUETTES, VOIX ET MUSIQUE CRÉÉES AVEC UNE IA · AUTEURS DES PHOTOS EN DESCRIPTION", 0, -haut + 1300, 860, tr + 1.2, sfx=False))

    plans.sort(key=lambda p: p[0]); film.plans = plans
    for i, (t, go, a, b) in enumerate(plans):
        film.cam(t + go, *a)
        fin = plans[i + 1][0] if i + 1 < len(plans) else end
        assert fin > t + go + 0.15, (i, "plan trop court", round(t, 2), round(fin, 2))
        film.cam(fin, *b)
    return film
