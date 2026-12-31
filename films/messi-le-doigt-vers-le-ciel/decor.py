"""Le décor du film : une carte du monde au centre, et 48 panneaux 16:9 autour, posés en spirale dans l'ordre du récit."""
import math, random
import skia
from engine import BigText, Counter, Item, Print, RegionFill, SAMPLING, draw_text, drop_anim, ease_out_cubic, ease_in_out, paint, partial_path, ramp

PW, PH, GX, GY = 4000, 2250, 620, 620
CREAM, GOLD, INK, RED, SKY, DARK = (248, 242, 228), (255, 196, 72), (30, 62, 158), (240, 66, 50), (120, 196, 236), (20, 17, 15)
LOOK = dict(board="charcoal.png", bg=(12, 10, 9), grade=(1.015, 1.0, 0.975), grain=0.016, glow=0.20, vignette=0.40, curve=0.18)
CARTE = dict(sheet=(214, 196, 164), water=(20, 52, 62), land=(178, 142, 98), border=(96, 68, 42), relief=0.22, neighbor=(178, 142, 98), neighbor_line=(96, 68, 42),
             dark=(120, 96, 70), dark_line=(80, 60, 40), frame=(60, 44, 30))

NOMS = """geste ciel mamie maison classe terrain dribble banc jongle toise soin ocean serviette p2005 but1 getafe fete2009 p2012 barca argentine
rouge pekin finale14 larmes penalty retour genoux micros psg trio qatar scores finale22 tireur coupe classement miami23 ballon8 titre25 egypte espagne lettre citation micro
vide chiffres miami25 deux""".split()


def anneau(a, b):
    """Les cases d'un anneau de la grille 8 x 8, dans le sens des aiguilles d'une montre."""
    return ([(c, a) for c in range(a, b + 1)] + [(b, r) for r in range(a + 1, b + 1)] + [(c, b) for c in range(b - 1, a - 1, -1)] + [(a, r) for r in range(b - 1, a, -1)])


CASES = {n: ((c - 3.5) * (PW + GX), (r - 3.5) * (PH + GY)) for n, (c, r) in zip(NOMS, anneau(1, 6) + anneau(0, 7))}
assert len(CASES) == len(NOMS) == 48


def cadre(at):
    return skia.Rect.MakeXYWH(at[0] - PW / 2, at[1] - PH / 2, PW, PH)


CREDITS_A_L_IMAGE = False      # les auteurs et les licences sont dans la description (publication.md)


class Case(Item):
    """Base d'un panneau : bord de carton, contenu coupé au cadre."""
    z = 5

    def __init__(self, at):
        super().__init__(-1, sfx=False)
        self.x, self.y = at

    def bounds(self, res):
        return cadre((self.x, self.y)).makeOutset(90, 90)

    def draw(self, c, res, t):
        r = cadre((self.x, self.y))
        c.drawRect(r.makeOutset(46, 46), paint((0, 0, 0), 0.6, blur=60))
        c.drawRect(r.makeOutset(34, 34), paint((214, 196, 164)))
        c.save(); c.clipRect(r)
        self.fond(c, res, t, r)
        c.restore()


class Image(Case):
    """Une maquette, ou une vraie photo entière coupée au format, plein cadre. cy = hauteur gardée (0 haut, 1 bas)."""

    def __init__(self, key, at, cy=0.5, voile=170, credit=None):
        super().__init__(at)
        self.key, self.cy, self.voile, self.credit = key, cy, voile, credit

    def fond(self, c, res, t, r):
        im = res.image(self.key, px=int(PW * res.scale * 1.15))
        w, h = im.width(), im.height()
        k = max(PW / w, PH / h)
        sw, sh = PW / k, PH / k
        c.drawImageRect(im, skia.Rect.MakeXYWH((w - sw) / 2, (h - sh) * self.cy, sw, sh), r, SAMPLING, skia.Paint(AntiAlias=True))
        g = skia.GradientShader.MakeLinear([skia.Point(0, r.top()), skia.Point(0, r.top() + PH * 0.42)], [skia.Color(8, 7, 10, self.voile), skia.Color(8, 7, 10, 0)])
        p = skia.Paint(); p.setShader(g)
        c.drawRect(r, p)
        if self.credit and CREDITS_A_L_IMAGE:
            draw_text(c, res, self.credit, r.left() + 334, r.top() + 245, 70, "cond", (0, 0, 0), 0.7, 0.05, "left")
            draw_text(c, res, self.credit, r.left() + 330, r.top() + 240, 70, "cond", (240, 234, 222), 0.92, 0.05, "left")


class Video(Image):
    """Une vidéo plein cadre : images de assets/prep/video/<suite>/0001.jpg…, à 30 images par seconde.

    plages = [(instant, suite, première image, joue)] ; avant, entre et après les extraits, l'image reste figée."""

    def __init__(self, at, plages, cy=0.5, voile=170, credit=None):
        super().__init__(None, at, cy, voile, credit)
        self.plages, self.nb, self.vue = sorted(plages), {}, (None, None)

    def fond(self, c, res, t, r):
        t0, suite, i0, joue = next((q for q in reversed(self.plages) if q[0] <= t + 1e-6), self.plages[0])
        d = res.prep / "video" / suite
        if suite not in self.nb:
            self.nb[suite] = len(list(d.glob("*.jpg")))
        k = 1 + max(0, min(self.nb[suite] - 1, i0 + (max(0, int(round((t - t0) * 30))) if joue else 0)))
        if self.vue[0] != (suite, k):                             # une seule image gardée en mémoire par panneau
            self.vue = ((suite, k), skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(str(d / f"{k:04d}.jpg"))).withDefaultMipmaps())
        self.key = f"video {self.x:.0f} {self.y:.0f}"; res.imgs[self.key] = self.vue[1]
        super().fond(c, res, t, r)


class Bois(Case):
    """Une table en bois sombre, pour y poser les vraies photos."""

    def fond(self, c, res, t, r):
        g = skia.GradientShader.MakeRadial(skia.Point(self.x - 300, self.y - 300), 2900, [skia.Color(104, 66, 40), skia.Color(58, 34, 22), skia.Color(20, 12, 9)], [0, 0.55, 1])
        p = skia.Paint(); p.setShader(g)
        c.drawRect(r, p)
        rnd = random.Random(int(self.x + self.y))
        for i in range(24):
            yy = r.top() + i * PH / 23 + rnd.uniform(-30, 30)
            w = skia.Path(); w.moveTo(r.left(), yy)
            w.cubicTo(self.x - 900, yy + rnd.uniform(-60, 60), self.x + 900, yy + rnd.uniform(-60, 60), r.right(), yy + rnd.uniform(-30, 30))
            c.drawPath(w, paint((14, 8, 5), rnd.uniform(0.10, 0.34), stroke=rnd.uniform(5, 16)))


class Course(Case):
    """Un terrain dessiné à la craie : le ballon court, les joueurs dépassés s'effacent. pts en fraction du panneau, tps = heure de passage."""

    def __init__(self, at, pts, tps, sol=(118, 84, 52), joueurs=()):
        super().__init__(at)
        self.pts, self.tps, self.sol, self.joueurs = pts, tps, sol, joueurs
        P = [(self.x + (a - .5) * PW, self.y + (b - .5) * PH) for a, b in pts]
        self.p = skia.Path(); self.p.moveTo(*P[0])
        for i in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            self.p.cubicTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)

    def u(self, t):
        T = self.tps
        if t <= T[0]:
            return 0.0
        for i in range(len(T) - 1):
            if t < T[i + 1]:
                return (i + (t - T[i]) / (T[i + 1] - T[i])) / (len(T) - 1)
        return 1.0

    def fond(self, c, res, t, r):
        g = skia.GradientShader.MakeRadial(skia.Point(self.x, self.y), 2600, [skia.Color(*self.sol), skia.Color(*[int(v * 0.32) for v in self.sol])])
        p = skia.Paint(); p.setShader(g); c.drawRect(r, p)
        rnd = random.Random(5)
        for _ in range(420):
            c.drawCircle(rnd.uniform(r.left(), r.right()), rnd.uniform(r.top(), r.bottom()), rnd.uniform(3, 11), paint((240, 226, 200) if rnd.random() < .5 else (20, 14, 8), rnd.uniform(0.05, 0.22)))
        k = paint((246, 240, 226), 0.55, stroke=16)
        q = r.makeInset(150, 190)
        c.drawRect(q, k); c.drawLine(self.x, q.top(), self.x, q.bottom(), k); c.drawCircle(self.x, self.y, 330, k)
        for s in (-1, 1):
            e = self.x + s * (PW / 2 - 150)
            c.drawRect(skia.Rect.MakeLTRB(min(e, e - s * 560), self.y - 560, max(e, e - s * 560), self.y + 560), k)
            c.drawRect(skia.Rect.MakeLTRB(min(e, e - s * 210), self.y - 270, max(e, e - s * 210), self.y + 270), k)
        u = self.u(t)
        for (a, b), ti in self.joueurs:
            v = ease_out_cubic(ramp(t, ti, 0.35))
            x, y = self.x + (a - .5) * PW + 60 * v, self.y + (b - .5) * PH + 90 * v
            c.drawCircle(x + 10, y + 22, 92, paint((0, 0, 0), 0.45 * (1 - .6 * v), blur=18))
            c.drawCircle(x, y, 88 - 14 * v, paint((214, 190, 150), 1 - 0.68 * v))
            c.drawCircle(x, y, 88 - 14 * v, paint((60, 40, 24), 0.7 * (1 - .7 * v), stroke=9))
        if u > 0:
            m = skia.PathMeasure(self.p, False)
            pos = m.getPosTan(m.getLength() * u)
            c.drawPath(partial_path(self.p, u), paint(GOLD, 0.95, stroke=30))
            x, y = pos[0].x(), pos[0].y()
        else:
            x, y = self.x + (self.pts[0][0] - .5) * PW, self.y + (self.pts[0][1] - .5) * PH
        c.drawCircle(x + 10, y + 20, 66, paint((0, 0, 0), 0.5, blur=16)); c.drawCircle(x, y, 60, paint((252, 250, 245))); c.drawCircle(x, y, 60, paint((40, 36, 32), .6, stroke=8))


class Tableau(Case):
    """Un tableau d'affichage : une ligne par résultat. lignes = [(gauche, milieu, droite, heure, couleur)]."""

    def __init__(self, at, titre, lignes, pas=250, taille=210):
        super().__init__(at)
        self.titre, self.lignes, self.pas, self.taille = titre, lignes, pas, taille

    def fond(self, c, res, t, r):
        g = skia.GradientShader.MakeLinear([skia.Point(0, r.top()), skia.Point(0, r.bottom())], [skia.Color(26, 40, 44), skia.Color(10, 16, 19)])
        p = skia.Paint(); p.setShader(g); c.drawRect(r, p)
        draw_text(c, res, self.titre, self.x, r.top() + 330, 150, "cond", (214, 196, 164), 0.95, 0.10, "center")
        for i, (a, m, b, ti, rgb) in enumerate(self.lignes):
            u = ease_out_cubic(ramp(t, ti, 0.28))
            if u <= 0:
                continue
            y = r.top() + 400 + (i + 1) * self.pas
            c.drawRect(skia.Rect.MakeXYWH(self.x - 1560 * u, y - self.pas * .76, 3120 * u, self.pas * .92), paint((255, 255, 255), 0.055 * u))
            draw_text(c, res, a, self.x - 300, y, self.taille, "cond", CREAM, u, 0.03, "right")
            draw_text(c, res, m, self.x, y, self.taille * 1.08, "cond", rgb, u, 0.03, "center")
            draw_text(c, res, b, self.x + 300, y, self.taille, "cond", CREAM, u, 0.03, "left")


class Lettre(Case):
    """Une feuille sur la table : les phrases s'écrivent à la main. Reconstitution, signalée comme telle."""

    def __init__(self, at, lignes):
        super().__init__(at)
        self.lignes = lignes                                       # [(texte, y, taille, heure, durée)]

    def fond(self, c, res, t, r):
        Bois.fond(self, c, res, t, r)
        c.save(); c.translate(self.x, self.y - 60); c.rotate(-1.6)
        q = skia.Rect.MakeXYWH(-1560, -960, 3120, 1920)
        c.drawRect(q.makeOffset(30, 60), paint((0, 0, 0), 0.6, blur=60)); c.drawRect(q, paint((243, 235, 214)))
        c.drawLine(-1560, 0, 1560, 0, paint((150, 134, 104), 0.25, stroke=20, blur=10))
        for i in range(9):
            c.drawLine(-1400, -700 + i * 190, 1400, -700 + i * 190, paint((120, 140, 170), 0.18, stroke=5))
        for txt, y, size, t0, dur in self.lignes:
            u = ramp(t, t0, dur)
            if u > 0:
                size = min(size, size * 2700 / res.font("hand", size).measureText(txt))
                draw_text(c, res, txt, -1340, y, size, "hand", INK, 0.95, 0.0, "left", reveal=len(txt) * u + 0.999)
        c.restore()
        draw_text(c, res, "RECONSTITUTION", r.left() + 334, r.top() + 245, 70, "cond", (240, 234, 222), 0.85, 0.05, "left")


class Poussiere(Item):
    """Poussière dans la lumière ; en or, des confettis qui tombent."""
    z = 8

    def __init__(self, at, seed, n=30, or_=False, t_in=-1):
        super().__init__(t_in, sfx=False)
        (self.x, self.y), self.or_ = at, or_
        r = random.Random(seed)
        self.p = [(r.uniform(-0.5, 0.5), r.random(), r.uniform(5, 14), r.uniform(0.012, 0.036), r.uniform(0, 6.3), r.uniform(0.2, 0.7)) for _ in range(n)]

    def bounds(self, res):
        return cadre((self.x, self.y))

    def draw(self, c, res, t):
        if res.screen_scale < 0.12:
            return
        c.save(); c.clipRect(self.bounds(res))
        for x, y, r, v, ph, a in self.p:
            yy = (y + (3 * v if self.or_ else -v) * t) % 1.0
            px = self.x + (x + 0.018 * math.sin(t * 0.5 + ph)) * PW
            k = a * (0.55 + 0.45 * math.sin(t * 1.3 + ph * 2)) * min(1, yy * 6, (1 - yy) * 6)
            if k > 0.02:
                c.drawCircle(px, self.y + (yy - 0.5) * PH, r * (1.7 if self.or_ else 1), paint((255, 214, 120) if self.or_ else (255, 236, 206), k, blur=r * 0.55))
        c.restore()


class Tirage(Print):
    """Vraie photo, entière et sans retouche, sur un tirage à bord blanc : année, auteur, licence."""
    z = 12

    def __init__(self, key, x, y, w, rot, t_in, annee, credit, fs=84):
        super().__init__(key, x, y, w, rot, t_in, pin=False)
        self.annee, self.credit, self.fs = annee, credit, fs

    def cues(self):
        return [("pop", self.t_in, 0.9, {}), ("impact", self.t_in + 0.02, 0.30, {})]

    def draw(self, c, res, t):
        s, a, lift = drop_anim(t, self.t_in, 0.32)
        if a <= 0:
            return
        w, h = self.size(res)
        m, foot = 46, self.fs * 1.95
        c.save(); c.translate(self.x, self.y); c.rotate(self.rot + 4 * lift); c.scale(s, s)
        card = skia.Rect.MakeLTRB(-w / 2 - m, -h / 2 - m, w / 2 + m, h / 2 + foot)
        c.drawRect(card.makeOffset(22, 34 + 60 * lift), paint((0, 0, 0), 0.6 * a, blur=36 + 36 * lift)); c.drawRect(card, paint((248, 245, 238), a))
        ip = skia.Paint(AntiAlias=True); ip.setAlphaf(a)
        c.drawImageRect(res.image(self.key, px=1500), skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), SAMPLING, ip)
        base = h / 2 + foot * 0.70
        draw_text(c, res, self.annee, -w / 2, base, self.fs * 1.5, "cond", (24, 22, 20), a, 0.02, "left")
        if not CREDITS_A_L_IMAGE:
            c.restore(); return
        x = -w / 2 + res.font("cond", self.fs * 1.5).measureText(self.annee) + self.fs * 0.8
        fs = min(self.fs * .8, self.fs * .8 * (w / 2 - x) / max(1, res.font("cond", self.fs * .8).measureText(self.credit) * 1.06))
        draw_text(c, res, self.credit, x, base, fs, "cond", (70, 66, 60), a, 0.03, "left")
        c.restore()


class Titre(BigText):
    """Titre net, avec une ombre douce pour rester lisible sur une image."""

    def __init__(self, text, x, y, size, t_in, t_out=None, **kw):
        kw.setdefault("rgb", CREAM); kw.setdefault("grunge", False)
        super().__init__(text, x, y, size, t_in, t_out, **kw)

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, 0.35) * self.fade(t)
        if a > 0 and self.bar is None:
            f = res.font(self.font, self.size)
            c.drawString(self.text, self.x - f.measureText(self.text) * 1.08 / 2, self.y + 12, f, paint((0, 0, 0), 0.8 * a, blur=46))
        super().draw(c, res, t)


class Compteur(Counter):
    def __init__(self, *a, cap=170, **k):
        super().__init__(*a, **k); self.cap = cap

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, 0.2) * self.fade(t)
        if a <= 0:
            return
        v = int(round(self.value * ease_out_cubic(ramp(t, self.t_in, self.dur))))
        txt = f"{self.prefix}{v:,}{self.suffix}".replace(",", " ")
        f = res.font("cond", self.size)
        c.drawString(txt, self.x - f.measureText(txt) * 1.06 / 2, self.y + 16, f, paint((0, 0, 0), 0.8 * a, blur=60))
        draw_text(c, res, txt, self.x, self.y, self.size, "cond", self.rgb, a, 0.02, "center")
        if self.caption:
            ca = ramp(t, self.t_in + self.dur * 0.5, 0.3) * self.fade(t)
            draw_text(c, res, self.caption, self.x, self.y + self.cap * 1.35, self.cap, "cond", CREAM, 0.95 * ca, 0.06, "center")


class Carton(Item):
    """Le carton rouge qui se lève."""
    z = 20

    def __init__(self, x, y, h, t_in):
        super().__init__(t_in); self.x, self.y, self.h = x, y, h

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - self.h, self.y - self.h, 2 * self.h, 2.4 * self.h)

    def cues(self):
        return [("impact", self.t_in, 0.8, {})]

    def draw(self, c, res, t):
        u = ease_out_cubic(ramp(t, self.t_in, 0.35))
        if u <= 0:
            return
        c.save(); c.translate(self.x, self.y + (1 - u) * self.h * 1.1); c.rotate(9 - 14 * (1 - u))
        r = skia.Rect.MakeXYWH(-self.h * .34, -self.h / 2, self.h * .68, self.h)
        c.drawRoundRect(r.makeOffset(26, 50), 50, 50, paint((0, 0, 0), 0.6 * u, blur=50)); c.drawRoundRect(r, 50, 50, paint((214, 30, 28), u))
        c.drawRoundRect(r.makeInset(26, 26), 34, 34, paint((255, 120, 100), 0.35 * u, stroke=10)); c.restore()


class Voile(Item):
    """La lumière baisse sur un panneau."""
    z = 60

    def __init__(self, at, t0, dur, a, t_out=None):
        super().__init__(t0, t_out, sfx=False); self.at, self.dur, self.a = at, dur, a

    def bounds(self, res):
        return cadre(self.at)

    def draw(self, c, res, t):
        c.drawRect(cadre(self.at), paint((4, 5, 9), self.a * ease_in_out(ramp(t, self.t_in, self.dur)) * self.fade(t)))


class Etoile(Item):
    """Une lumière dorée qui respire."""
    z = 66

    def __init__(self, x, y, r, t_in, t_out=None, ph=0.0, dans=None):
        super().__init__(t_in, t_out, sfx=False); self.x, self.y, self.r, self.ph, self.dans = x, y, r, ph, dans

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - 9 * self.r, self.y - 9 * self.r, 18 * self.r, 18 * self.r)

    def draw(self, c, res, t):
        a = ease_in_out(ramp(t, self.t_in, 0.9)) * self.fade(t)
        k = 0.88 + 0.12 * math.sin(t * 2.1 + self.ph)
        g = skia.GradientShader.MakeRadial(skia.Point(self.x, self.y), self.r * 8, [skia.Color(255, 206, 110, int(150 * a * k)), skia.Color(255, 190, 90, int(36 * a * k)), skia.Color(255, 180, 80, 0)], [0, .4, 1])
        p = skia.Paint(AntiAlias=True); p.setShader(g); c.drawCircle(self.x, self.y, self.r * 8, p)
        s = skia.Path()
        for i in range(10):
            R = self.r * (1.0 if i % 2 == 0 else 0.44); b = -math.pi / 2 + i * math.pi / 5
            (s.moveTo if i == 0 else s.lineTo)(self.x + R * math.cos(b), self.y + R * math.sin(b))
        s.close(); c.drawPath(s, paint((255, 236, 190), a))


class Pays(RegionFill):
    """Un pays coloré, coupé au bord de la carte."""

    def draw(self, c, res, t):
        c.save(); c.clipRect(self.m.sheet().makeInset(70, 70)); super().draw(c, res, t); c.restore()
