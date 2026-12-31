"""L'OBJET DU DESTIN, épisode 1 : la serviette en papier. Vertical 1080x1920, 60 à 70 s.

Douze panneaux 9:16 posés en grille (3 colonnes, 4 rangées) ; la caméra passe de l'un à l'autre en serpent,
puis recule à la fin pour montrer tout le chemin. M1 à M8 sont les maquettes ; la serviette est dessinée ici.
Tous les temps viennent de la voix : L(i) = début de la ligne i, W(i, "mot") = le mot prononcé.
"""
import math
import random

import skia

from engine import (BigText, Counter, Film, Item, Print, SAMPLING, Stamp, draw_text, drop_anim, ease_out_cubic, paint, partial_path,
                    ramp)

PW, PH, GAP = 4000, 7111, 620                # un panneau remplit l'écran à zoom 0.96
CREAM, GOLD, INK = (248, 242, 228), (255, 196, 72), (30, 62, 158)
LOOK = dict(board="charcoal.png", bg=(12, 10, 9), grade=(1.015, 1.0, 0.975), grain=0.016, glow=0.20, vignette=0.42, curve=0.18)


def cell(col, row):
    return (col - 1) * (PW + GAP), (row - 1.5) * (PH + GAP)


class Panel(Item):
    """Une maquette plein écran, avec un bord de carton."""
    z = 5

    def __init__(self, key, at, crop=None):
        super().__init__(-1, sfx=False)
        self.key, (self.x, self.y), self.crop = key, at, crop

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - PW / 2 - 80, self.y - PH / 2 - 80, PW + 160, PH + 160)

    def draw(self, c, res, t):
        r = skia.Rect.MakeXYWH(self.x - PW / 2, self.y - PH / 2, PW, PH)
        c.drawRect(r.makeOutset(46, 46), paint((0, 0, 0), 0.6, blur=60))
        c.drawRect(r.makeOutset(34, 34), paint((214, 196, 164)))
        im = res.image(self.key, px=int(PH * res.scale * 1.2 * (1 / (self.crop[2] - self.crop[0]) if self.crop else 1)))
        w, h = im.width(), im.height()
        k = max(PW / w, PH / h)                                   # remplir sans déformer
        sw, sh = PW / k, PH / k
        src = skia.Rect.MakeXYWH((w - sw) / 2, (h - sh) / 2, sw, sh)
        if self.crop:
            a = self.crop
            src = skia.Rect.MakeLTRB(src.left() + sw * a[0], src.top() + sh * a[1], src.left() + sw * a[2], src.top() + sh * a[3])
        c.drawImageRect(im, src, r, SAMPLING, skia.Paint(AntiAlias=True))
        # un voile en haut : les titres restent lisibles sur n'importe quelle image
        g = skia.GradientShader.MakeLinear([skia.Point(0, r.top()), skia.Point(0, r.top() + PH * 0.36)],
                                           [skia.Color(8, 7, 10, 170), skia.Color(8, 7, 10, 0)])
        p = skia.Paint()
        p.setShader(g)
        c.drawRect(r, p)


class Napkin(Item):
    """La serviette, vue de près. lines = [(texte ou None pour un gribouillis, y, taille, début, durée)]."""
    z = 5

    def __init__(self, at, lines, signs=(), seed=3):
        super().__init__(-1, sfx=False)
        (self.x, self.y), self.lines, self.signs, self.seed = at, lines, signs, seed

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - PW / 2 - 80, self.y - PH / 2 - 80, PW + 160, PH + 160)

    def scribble(self, x, y, w, rnd):
        p = skia.Path()
        p.moveTo(x, y)
        while x < w:
            n = rnd.randint(3, 8)                                 # un « mot »
            for _ in range(n):
                d, h = rnd.uniform(46, 80), rnd.choice((70, 80, 95, 95, 190))
                p.cubicTo(x + d * 0.2, y - h, x + d * 0.75, y - h * 1.05, x + d * 0.62, y - h * 0.2)
                p.cubicTo(x + d * 0.55, y + 14, x + d * 0.9, y + 10, x + d, y - 8)
                x += d
            x += rnd.uniform(90, 130)
            p.moveTo(x, y + rnd.uniform(-10, 10))
        return p

    def draw(self, c, res, t):
        r = skia.Rect.MakeXYWH(self.x - PW / 2, self.y - PH / 2, PW, PH)
        c.drawRect(r.makeOutset(34, 34), paint((214, 196, 164)))
        c.save()
        c.clipRect(r)
        g = skia.GradientShader.MakeRadial(skia.Point(self.x - 300, self.y - 700), 5200,
                                           [skia.Color(104, 66, 40), skia.Color(58, 34, 22), skia.Color(20, 12, 9)], [0, 0.55, 1])
        p = skia.Paint()
        p.setShader(g)
        c.drawRect(r, p)
        rnd = random.Random(11)
        for i in range(46):                                       # veines du bois
            yy = r.top() + i * PH / 45 + rnd.uniform(-40, 40)
            w = skia.Path()
            w.moveTo(r.left(), yy)
            w.cubicTo(self.x - 900, yy + rnd.uniform(-70, 70), self.x + 900, yy + rnd.uniform(-70, 70), r.right(), yy + rnd.uniform(-30, 30))
            c.drawPath(w, paint((14, 8, 5), rnd.uniform(0.10, 0.34), stroke=rnd.uniform(5, 16)))
        if getattr(self, "bare", False):
            c.restore()
            return
        c.translate(self.x, self.y - 420)
        c.rotate(-2.4)
        S = 3560
        q = skia.Rect.MakeXYWH(-S / 2, -S / 2, S, S)
        c.drawRect(q.makeOffset(50, 90), paint((0, 0, 0), 0.62, blur=90))
        c.drawRect(q, paint((246, 243, 236)))
        for m, a in ((120, 0.20), (230, 0.14)):                   # gaufrage du bord
            c.drawRect(q.makeInset(m, m), paint((150, 146, 138), a, stroke=9))
        for i in range(0, 40):
            for a in range(4):
                u = -S / 2 + 175 + i * (S - 350) / 39
                x, y = ((u, -S / 2 + 175), (u, S / 2 - 175), (-S / 2 + 175, u), (S / 2 - 175, u))[a]
                c.drawCircle(x, y, 15, paint((156, 152, 144), 0.34))
        for x0, y0, x1, y1 in ((0, -S / 2, 0, S / 2), (-S / 2, 0, S / 2, 0)):   # plis
            c.drawLine(x0, y0, x1, y1, paint((120, 116, 108), 0.26, stroke=22, blur=12))
            c.drawLine(x0 + 9, y0 + 9, x1 + 9, y1 + 9, paint((255, 255, 255), 0.8, stroke=9))
        rnd = random.Random(self.seed)
        for txt, y, size, t0, dur in self.lines:
            u = ramp(t, t0, dur)
            if txt is None:
                path = self.scribble(-1330, y, size, rnd)
                if u > 0:
                    c.save()                                      # le stylo avance de gauche à droite
                    c.clipRect(skia.Rect.MakeLTRB(-1700, y - 400, -1400 + (size + 1500) * u, y + 300))
                    c.drawPath(path, paint(INK, 0.92, stroke=19))
                    c.restore()
            elif u > 0:
                room = 1680 if txt.endswith("joueur") else 2720           # le texte reste sur la serviette
                size = min(size, size * room / res.font("hand", size).measureText(txt))
                draw_text(c, res, txt, -1360, y, size, "hand", INK, 0.95, 0.0, "left", reveal=len(txt) * u + 0.999)
                if txt.endswith("joueur"):                        # le nom reste caché jusqu'à la fin
                    x = -1360 + res.font("hand", size).measureText(txt) + 100
                    c.drawRect(skia.Rect.MakeXYWH(x, y - size * 0.62, 960 * ramp(t, t0 + dur, 0.25), size * 0.74), paint((22, 20, 24), 0.96))
        for k, (x, y, t0) in enumerate(self.signs):               # trois paraphes abstraits, pas les vraies signatures
            u = ease_out_cubic(ramp(t, t0, 0.45))
            if u > 0:
                s = skia.Path()
                s.moveTo(x - 330, y + 30)
                rs = random.Random(70 + k)
                for j in range(5):
                    xx = x - 330 + (j + 1) * 125
                    s.cubicTo(xx - 160, y - rs.uniform(160, 330), xx + 60, y - rs.uniform(120, 300), xx - 40, y + rs.uniform(0, 60))
                s.quadTo(x + 100, y + 150, x + 420, y - 30)
                c.drawPath(partial_path(s, u), paint(INK, 0.95, stroke=20))
        c.restore()
        draw_text(c, res, "RECONSTITUTION", self.x - PW / 2 + 260, self.y + 1595, 120, "cond", (236, 224, 200), 0.62, 0.10, "left")


class Dust(Item):
    """Poussière dans la lumière : des points chauds qui dérivent lentement, pour que la maquette respire."""
    z = 8

    def __init__(self, at, seed, n=34, gold=False):
        super().__init__(-1, sfx=False)
        (self.x, self.y), self.gold = at, gold
        r = random.Random(seed)
        self.p = [(r.uniform(-0.5, 0.5), r.random(), r.uniform(5, 15), r.uniform(0.010, 0.032), r.uniform(0, 6.3), r.uniform(0.25, 0.75)) for _ in range(n)]

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - PW / 2, self.y - PH / 2, PW, PH)

    def draw(self, c, res, t):
        c.save()
        c.clipRect(self.bounds(res))
        for x, y, r, v, ph, a in self.p:
            yy = (y + (v if self.gold else -v) * t) % 1.0             # l'or tombe, la poussière monte
            px = self.x + (x + 0.018 * math.sin(t * 0.5 + ph)) * PW
            k = a * (0.55 + 0.45 * math.sin(t * 1.3 + ph * 2)) * min(1, yy * 6, (1 - yy) * 6)
            if k > 0.02:
                c.drawCircle(px, self.y + (yy - 0.5) * PH, r * (1.7 if self.gold else 1), paint((255, 214, 120) if self.gold else (255, 236, 206), k, blur=r * 0.55))
        c.restore()


class Photo(Print):
    """Vraie photo, entière et sans retouche, sur un tirage à bord blanc avec l'année, l'auteur et la licence."""
    z = 12

    def __init__(self, key, x, y, w, rot, t_in, year, credit, size):
        super().__init__(key, x, y, w, rot, t_in, pin=False)
        self.year, self.credit, self.fs = year, credit, size

    def cues(self):
        return [("pop", self.t_in, 0.9, {}), ("impact", self.t_in + 0.02, 0.35, {})]

    def draw(self, c, res, t):
        s, a, lift = drop_anim(t, self.t_in, 0.32)
        if a <= 0:
            return
        w, h = self.size(res)
        m, foot = 70, self.fs * 2.1
        c.save()
        c.translate(self.x, self.y)
        c.rotate(self.rot + 4 * lift)
        c.scale(s, s)
        card = skia.Rect.MakeLTRB(-w / 2 - m, -h / 2 - m, w / 2 + m, h / 2 + foot)
        c.drawRect(card.makeOffset(26, 40 + 70 * lift), paint((0, 0, 0), 0.6 * a, blur=40 + 40 * lift))
        c.drawRect(card, paint((248, 245, 238), a))
        ip = skia.Paint(AntiAlias=True)
        ip.setAlphaf(a)
        c.drawImageRect(res.image(self.key, px=1800), skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), SAMPLING, ip)
        base = h / 2 + foot * 0.70
        draw_text(c, res, self.year, -w / 2, base, self.fs * 1.65, "cond", (24, 22, 20), a, 0.02, "left")
        x = -w / 2 + res.font("cond", self.fs * 1.65).measureText(self.year) + self.fs * 0.9
        draw_text(c, res, self.credit, x, base, self.fs * 0.86, "cond", (70, 66, 60), a, 0.03, "left")
        c.restore()


class Table(Napkin):
    """Le même bois que sous la serviette, sans la serviette."""

    def __init__(self, at):
        super().__init__(at, [])
        self.bare = True


class Title(BigText):
    """Titre plein cadre, sans usure, avec une ombre douce pour rester lisible sur une image."""

    def __init__(self, text, x, y, size, t_in, t_out=None, **kw):
        kw.setdefault("rgb", CREAM)
        super().__init__(text, x, y, size, t_in, t_out, grunge=False, **kw)

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, 0.35) * self.fade(t)
        if a > 0 and self.bar is None:
            f = res.font("cond", self.size)
            w = f.measureText(self.text) * 1.08
            c.drawString(self.text, self.x - w / 2, self.y + 16, f, paint((0, 0, 0), 0.75 * a, blur=60))
        super().draw(c, res, t)


class CounterFR(Counter):
    def draw(self, c, res, t):
        a = ramp(t, self.t_in, 0.2) * self.fade(t)
        if a <= 0:
            return
        v = int(round(self.value * ease_out_cubic(ramp(t, self.t_in, self.dur))))
        txt = f"{self.prefix}{v:,}{self.suffix}".replace(",", " ")
        f = res.font("cond", self.size)
        w = f.measureText(txt) * 1.06
        c.drawString(txt, self.x - w / 2, self.y + 20, f, paint((0, 0, 0), 0.8 * a, blur=70))
        draw_text(c, res, txt, self.x, self.y, self.size, "cond", self.rgb, a, 0.02, "center")
        if self.caption:
            ca = ramp(t, self.t_in + self.dur * 0.5, 0.3) * self.fade(t)
            draw_text(c, res, self.caption, self.x, self.y + self.size * 0.36, 270, "cond", CREAM, 0.95 * ca, 0.08, "center")


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=30, look=LOOK)
    film.fade_in, film.fade_out = 0.0, 0.5                        # la première image est déjà l'accroche
    add, cue = film.add, film.cue

    grid = [cell(0, 0), cell(1, 0), cell(2, 0), cell(2, 1), cell(1, 1), cell(0, 1),
            cell(0, 2), cell(1, 2), cell(2, 2), cell(2, 3), cell(1, 3), cell(0, 3)]
    expo, nap1, rosario, porte, soin, ocean, terrain, bureaux, table, nap2, stade, fin = grid
    for key, at, crop in (("M1", expo, None), ("M2", rosario, None), ("M3", porte, None), ("M4", soin, None), ("M5", ocean, None),
                          ("M9", terrain, None), ("M6", bureaux, None), ("M7", table, None), ("M8", stade, None)):
        add(Panel(key, at, crop))
        add(Dust(at, sum(map(ord, key)) + int(at[0])))
    add(Dust(stade, 5, n=60, gold=True))

    def top(at, dy=0):                                            # zone de titre : le quart haut, sous les boutons
        return at[0], at[1] - 2050 + dy

    def pose(at, t0, t1, z0=0.985, z1=1.06, dx=0, dy=0, r0=0.0, r1=0.0):
        """La caméra est posée sur un panneau de t0 à t1, en avançant doucement."""
        film.cam(t0, at[0], at[1], z0, r0)
        film.cam(t1, at[0] + dx, at[1] + dy, z1, r1)

    GO = 0.50                                                     # durée d'un passage d'un panneau à l'autre

    # ============================================================ 1. L'accroche (1-3)
    add(CounterFR(*top(expo, 120), 980, 965000, W(1, "million") - 0.75, dur=0.95, suffix=" $", caption="VENDUE AUX ENCHÈRES EN 2024", rgb=GOLD))
    cue("impact", W(1, "million") + 0.15, 0.7)
    film.cam(0.0, expo[0] - 150, expo[1] + 150, 1.42, -1.2)
    film.cam(W(1, "vendue") + 0.35, expo[0], expo[1], 1.0, 0.0)
    film.cam(L(2) - 0.12, expo[0], expo[1] - 60, 1.10, 0.3)

    t = L(2) + 0.25
    add(Napkin(nap1, [(None, -930 + i * 430, 1280 - (i == 4) * 900, t + i * 0.42, 0.55) for i in range(5)]))
    cue("pencil", t, 0.7)
    pose(nap1, L(2) - 0.12 + GO, L(4) - GO, 0.985, 1.05, dy=-120, r1=0.5)
    add(Title("L'OBJET DU DESTIN", *top(nap1, -420), 490, W(3, "changé") - 0.1, rgb=(20, 17, 15), bar=GOLD, bar_h=0.98))
    cue("impact", W(3, "changé") - 0.05, 0.6)

    # ============================================================ 2. L'enfant (4-7)
    add(Title("ROSARIO", *top(rosario), 860, L(4) + 0.05, t_out=W(4, "joue") - 0.3))
    add(Title("ARGENTINE", *top(rosario, 380), 330, L(4) + 0.35, t_out=W(4, "joue") - 0.3, rgb=GOLD, track=0.16))
    film.cam(L(4), *rosario, 1.0)
    film.cam(W(4, "garçon"), rosario[0], rosario[1] + 60, 1.05)
    film.cam(L(5) - 0.15, rosario[0] - 130, rosario[1] + 560, 1.55, -0.8)   # le garçon, de près

    pose(porte, L(5) - 0.15 + GO, W(6, "chaque") - 0.35, 1.0, 1.15, dx=-90, dy=60)
    add(Title("HORMONE DE CROISSANCE", porte[0] - 80, porte[1] - 1960, 330, W(6, "hormone") - 0.1, rgb=(20, 17, 15), bar=GOLD, bar_h=0.98))

    film.cam(W(6, "chaque") - 0.35 + GO, *soin, 1.0)
    film.cam(W(6, "pique") + 0.1, soin[0], soin[1] + 40, 1.04)
    film.cam(E(6) + 0.1, soin[0] - 560, soin[1] + 330, 1.42, -0.8)          # la glacière, de près
    film.cam(W(7, "fortune") - 0.2, *soin, 1.0)
    film.cam(L(8) - GO - 0.05, soin[0], soin[1] + 80, 1.08, 0.4)
    add(Stamp("TROP CHER", *top(soin, 350), size=640, rot=-7, t_in=W(7, "fortune") - 0.05, rgb=(240, 66, 50)))

    # ============================================================ 3. L'attente (8-10)
    add(Title("SEPTEMBRE 2000", *top(ocean, -220), 440, L(8) + 0.1, rgb=GOLD))
    add(Title("13 ANS", *top(ocean, 560), 1000, W(8, "treize") - 0.1, hit=0.6))
    pose(ocean, L(8) - 0.05, L(9) - 0.2, 1.02, 1.12, dx=150, dy=-60, r1=-0.7)

    film.cam(L(9) - 0.2 + 0.42, terrain[0], terrain[1] + 100, 1.06)
    film.cam(W(9, "bureaux") - 0.55, terrain[0] + 60, terrain[1] + 480, 1.42, 0.8)   # il s'échappe
    film.cam(W(9, "bureaux") - 0.10, *bureaux, 1.0)
    film.cam(L(10) + 0.1, bureaux[0], bureaux[1] + 420, 1.30, 0.5)          # la chaise vide
    film.cam(W(10, "Toujours") - 0.15, *bureaux, 1.0)
    film.cam(L(11) - 0.25, bureaux[0], bureaux[1] - 40, 1.07, 0.3)
    add(Stamp("EN ATTENTE", *top(bureaux, 300), size=600, rot=-6, t_in=W(10, "Toujours") - 0.05, rgb=(240, 66, 50)))

    # ============================================================ 4. La serviette (11-13)
    add(Title("14 DÉCEMBRE", *top(table), 700, L(11) + 0.15, t_out=W(11, "prend") - 0.2))
    add(Title("2000", *top(table, 560), 560, L(11) + 0.45, t_out=W(11, "prend") - 0.2, rgb=GOLD))
    film.cam(L(11) - 0.25 + GO, *table, 1.0)
    film.cam(W(11, "dirigeant"), table[0], table[1] + 40, 1.06)
    film.cam(L(12) - 0.2, table[0] + 60, table[1] + 330, 1.45, 0.8)         # vers la serviette

    add(Napkin(nap2, [("Barcelone, 14 décembre 2000", -1060, 300, L(12) + 0.1, 0.8),
                      ("il engage le joueur", -560, 300, W(12, "engage") - 0.05, 0.6),
                      ("sous sa responsabilité", -100, 330, W(12, "sous") - 0.05, 0.9),
                      ("malgré les avis contraires", 370, 330, W(12, "malgré") - 0.05, 1.0)],
               signs=[(-950 + i * 950, 1130, W(13, "Trois") + i * 0.32) for i in range(3)]))
    for w in ("engage", "sous", "malgré"):
        cue("pencil", W(12, w), 0.6)
    cue("pencil", W(13, "Trois"), 0.8)
    pose(nap2, L(12) - 0.2 + GO, L(14) - 0.25, 0.985, 1.06, dy=60, r1=-0.5)

    # ============================================================ 5. La révélation (14-16)
    film.cam(L(14) - 0.25 + GO, *stade, 1.0)
    film.cam(E(14), stade[0], stade[1] - 20, 1.04)
    film.cam(W(15, "s'appelait") - 0.1, stade[0], stade[1] + 760, 1.62, 0.6)   # le garçon trop petit
    film.cam(W(15, "Lionel") - 0.02, *stade, 1.0)
    film.cam(E(15) + 0.95, stade[0], stade[1] - 60, 1.07, -0.3)

    # ============================================================ 6. Le vrai Messi : trois photos libres, entières, créditées
    album, p0 = fin, E(15) + 1.25
    add(Table(album))
    ax, ay = album
    add(Photo("R2005", ax - 960, ay - 1700, 1780, -3.0, p0, "2005", "PHOTO JOSEP TOMÀS · CC BY-SA 4.0", 84))
    add(Photo("R2011", ax + 960, ay - 1640, 1780, 2.6, p0 + 1.12, "2011", "PHOTO CHRISTOPHER JOHNSON · CC BY-SA 2.0", 84))
    add(Photo("R2015", ax, ay + 400, 3120, -1.2, p0 + 2.24, "2015", "PHOTO JUSTINE MAGNY · CC BY-SA 2.0", 120))
    film.cam(p0 + 0.12, ax - 900, ay - 1430, 1.66, -1.5)
    film.cam(p0 + 0.95, ax - 900, ay - 1480, 1.73, -1.5)
    film.cam(p0 + 1.30, ax + 900, ay - 1430, 1.66, 1.2)
    film.cam(p0 + 2.05, ax + 900, ay - 1480, 1.73, 1.2)
    film.cam(p0 + 2.45, ax, ay - 60, 0.985, 0.0)
    film.cam(L(16) + 0.45, ax, ay - 60, 1.02, 0.0)
    add(CounterFR(*top(stade, 60), 1300, 672, W(14, "cent") - 0.35, dur=1.3, caption="BUTS POUR BARCELONE", rgb=GOLD, t_out=L(15) - 0.1))
    add(Title("LIONEL", *top(stade, -240), 900, W(15, "Lionel") - 0.08))
    add(Title("MESSI", *top(stade, 760), 1320, W(15, "Messi") - 0.12, rgb=GOLD, hit=0.9))

    end = doc.duration
    film.cam(L(16) + 1.15, 0, -1800, 0.200, 0.0)
    film.cam(end, 0, -2000, 0.188, 0.5)
    head = cell(0, 0)[1] - PH / 2
    add(Title("L'OBJET DU DESTIN · ÉPISODE 1", 0, head - 1500, 1450, L(16) + 0.3, rgb=GOLD, sfx=False))
    add(Title("MAQUETTES, VOIX ET MUSIQUE CRÉÉES AVEC UNE IA · PHOTOS RÉELLES", 0, head - 480, 640, L(16) + 0.3, sfx=False))
    return film
