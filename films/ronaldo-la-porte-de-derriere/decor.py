"""Le décor du film : une grande façade de briques, la nuit. Chaque scène est derrière une double porte ; en bas, une petite porte jaune.

Pendant le film on passe d'une porte à l'autre ; à la fin la caméra recule, les portes se ferment une à une, et seule la petite porte reste allumée.
Les outils communs (Image, Tirage, Titre, Compteur, Tableau…) viennent du film de Messi, et Suite du film de Djokovic.
"""
import bisect, importlib.util, math, pathlib, random
import skia
from engine import Item, SAMPLING, draw_text, ease_in_out, ease_out_back, ease_out_cubic, paint, ramp, text_width

FILMS = pathlib.Path(__file__).resolve().parent.parent


def _charge(nom, chemin):
    s = importlib.util.spec_from_file_location(nom, FILMS / chemin); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


_m = _charge("decor_messi", "messi-le-doigt-vers-le-ciel/decor.py")
_d = _charge("decor_djoko", "djokovic-le-mur/decor.py")
CARTE, CREAM, GOLD, RED, SKY, PW, PH = _m.CARTE, _m.CREAM, _m.GOLD, _m.RED, _m.SKY, _m.PW, _m.PH
Bois, Case, Compteur, Image, Poussiere, Tableau, Voile, cadre = _m.Bois, _m.Case, _m.Compteur, _m.Image, _m.Poussiere, _m.Tableau, _m.Voile, _m.cadre
Suite = _d.Suite
LOOK = dict(board="charcoal.png", bg=(7, 9, 13), grade=(1.012, 1.0, 0.98), grain=0.016, glow=0.20, vignette=0.40, curve=0.18)
JX, JY = 900, 760                                      # la brique entre deux portes
COLS, RANGS = 8, 9
NOMS = """visage bras maison porte timide ouverte paquet barriere
atlantique metiers chambre materiel chaussures touche gradins ruelle
lunettes larme hublot dortoir calendrier ombre lampadaire poches
poing radio eteinte ecg hopital evanouie score03 europe
maillot united09 camera euro04 pleurs chaises vide match90
coupfranc vitrine celtic08 chelsea07 langue08 madrid09 ballonor
ligue18 papillons papillon civiere main but109 coupe statue
aeroport ecran table bougies orient nassr23 mille seul26
score26 banc26 vestiaire plie hall duo etreinte rage""".split()
assert len(NOMS) <= COLS * RANGS and len(set(NOMS)) == len(NOMS), len(NOMS)


def case(c, r):
    """Centre de la porte de colonne c et de rangée r."""
    return (c - (COLS - 1) / 2) * (PW + JX), (r - (RANGS - 1) / 2) * (PH + JY)


CASES = {n: case(i % COLS if (i // COLS) % 2 == 0 else COLS - 1 - i % COLS, i // COLS) for i, n in enumerate(NOMS)}      # aller, puis retour
VIDES = [case(c, r) for r in range(RANGS) for c in range(COLS) if case(c, r) not in CASES.values()]
GAUCHE, HAUT = case(0, 0)[0] - PW / 2 - JX, case(0, 0)[1] - PH / 2 - JY - 200
SOL = case(0, RANGS - 1)[1] + PH / 2 + 1500                                # le trottoir
SEUIL = (0, SOL + 250)                                 # la petite porte jaune, au pied de la façade
OUVERT = 103.0                                         # angle d'une porte grande ouverte


class Facade(Item):
    """Le mur de briques et le trottoir mouillé."""
    z = -50
    L, H = 620, 236

    def __init__(self):
        super().__init__(-1, sfx=False); self.tuile = None
        self.r = skia.Rect.MakeLTRB(GAUCHE, HAUT, -GAUCHE, SOL)

    def brique(self):
        """16 rangées de 8 briques, dessinées une fois."""
        n, m = 8, 16; e = .22; s = skia.Surface.MakeRaster(skia.ImageInfo.MakeN32Premul(int(n * self.L * e), int(m * self.H * e))); g = random.Random(7)
        with s as c:
            c.clear(skia.Color(12, 13, 17)); c.scale(e, e)
            for j in range(m):
                for i in range(-1, n + 1):
                    k = random.Random((i % n) * 91 + j * 17); v = k.uniform(.62, 1.12); x = (i + (.5 if j % 2 else 0)) * self.L
                    r = skia.Rect.MakeXYWH(x + 16, j * self.H + 14, self.L - 32, self.H - 28); b = k.choice([(52, 40, 37), (46, 38, 40), (40, 39, 45), (58, 43, 37)])
                    c.drawRoundRect(r, 14, 14, paint(tuple(int(q * v) for q in b))); c.drawLine(r.left() + 20, r.top() + 8, r.right() - 20, r.top() + 8, paint((120, 104, 92), .16, stroke=9))
                    for _ in range(5): c.drawCircle(k.uniform(r.left(), r.right()), k.uniform(r.top(), r.bottom()), k.uniform(5, 17), paint((8, 8, 11), .35))
        return s.makeImageSnapshot().withDefaultMipmaps()

    def bounds(self, res):
        return skia.Rect.MakeLTRB(-90000, HAUT - 900, 90000, SOL + 30000)

    def draw(self, c, res, t):
        self.tuile = self.tuile or self.brique(); w, h = 8 * self.L, 16 * self.H; v = res.view.makeOffset(0, 0); q = skia.Paint(AntiAlias=True)
        c.drawRect(self.bounds(res), paint((7, 9, 15))); c.drawRect(skia.Rect.MakeLTRB(-90000, SOL, 90000, SOL + 30000), paint((15, 15, 18)))      # la nuit, le trottoir
        if v.intersect(self.r):
            c.save(); c.clipRect(v); y = HAUT + math.floor((v.top() - HAUT) / h) * h
            while y < v.bottom():
                x = GAUCHE + math.floor((v.left() - GAUCHE) / w) * w
                while x < v.right(): c.drawImageRect(self.tuile, skia.Rect.MakeXYWH(x, y, w + 1, h + 1), SAMPLING, q); x += w
                y += h
            c.restore()
        c.drawRect(skia.Rect.MakeLTRB(GAUCHE - 300, HAUT - 620, -GAUCHE + 300, HAUT), paint((30, 27, 29))); c.drawRect(skia.Rect.MakeLTRB(GAUCHE - 300, HAUT - 60, -GAUCHE + 300, HAUT + 90), paint((0, 0, 0), .55, blur=80))
        c.drawRect(skia.Rect.MakeLTRB(GAUCHE - 100, SOL - 420, -GAUCHE + 100, SOL), paint((21, 20, 23)))


class Titre(_m.Titre):
    """Le titre du film de Messi ; plaque = opacité d'un fond sombre derrière les lettres (cartes, images claires)."""

    def __init__(self, *a, plaque=0, **k):
        super().__init__(*a, **k); self.plaque = plaque

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, .25) * self.fade(t)
        if self.plaque and a > 0:
            w, s = text_width(res, self.text, self.size, self.font, self.track + .02), self.size; c.drawRoundRect(skia.Rect.MakeXYWH(self.x - w / 2 - .22 * s, self.y - .86 * s, w + .44 * s, 1.04 * s), 16, 16, paint((9, 9, 12), self.plaque * a))
        super().draw(c, res, t)


class Ville(Item):
    """Un point sur la carte et son nom, dans la police des titres. dx, dy : où écrire le nom par rapport au point."""
    z = 32

    def __init__(self, x, y, nom, t_in, t_out=None, dx=0, dy=-150, taille=150):
        super().__init__(t_in, t_out); self.x, self.y, self.text, self.dx, self.dy, self.size = x, y, nom, dx, dy, taille

    def cues(self):
        return [("pop", self.t_in, .6, {})]

    def boite(self, res):
        w = text_width(res, self.text, self.size, "cond", .05); return self.x + self.dx - w / 2 - .2 * self.size, self.y + self.dy - .84 * self.size, self.x + self.dx + w / 2 + .2 * self.size, self.y + self.dy + .18 * self.size

    def bounds(self, res):
        b = self.boite(res); return skia.Rect.MakeLTRB(min(b[0], self.x - 120), min(b[1], self.y - 120), max(b[2], self.x + 120), max(b[3], self.y + 120))

    def draw(self, c, res, t):
        u = ramp(t, self.t_in, .3); a = u * self.fade(t)
        if a <= 0: return
        e = ease_out_back(u); c.drawCircle(self.x + 5, self.y + 9, 62 * e, paint((0, 0, 0), .4 * a, blur=12)); c.drawCircle(self.x, self.y, 50 * e, paint(CREAM, a)); c.drawCircle(self.x, self.y, 31 * e, paint((204, 34, 26), a)); k = (t - self.t_in) % 1.6 / 1.6; c.drawCircle(self.x, self.y, 50 + 130 * k, paint(CREAM, .5 * a * (1 - k), stroke=9))
        b = self.boite(res); c.drawRoundRect(skia.Rect.MakeLTRB(*b), 14, 14, paint((9, 9, 12), .74 * a)); draw_text(c, res, self.text, self.x + self.dx, self.y + self.dy, self.size, "cond", CREAM, a, .05, "center")


class Etiquette(Item):
    """Où et quand une vraie photo a été prise : lettres noires sur une bande jaune, en haut à gauche."""
    z = 40

    def __init__(self, x, y, txt, t_in, t_out=None, taille=100):
        super().__init__(t_in, t_out, sfx=False); self.x, self.y, self.text, self.size = x, y, txt, taille

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - 40, self.y - 40, 3200, 2.4 * self.size)

    def draw(self, c, res, t):
        u, s = ease_out_cubic(ramp(t, self.t_in, .28)), self.size; a = self.fade(t)
        if u <= 0 or a <= 0: return
        w = text_width(res, self.text, s, "cond", .04) + .6 * s; c.save(); c.clipRect(skia.Rect.MakeXYWH(self.x - 30, self.y - 30, (w + 60) * u, 1.3 * s + 60)); b = skia.Rect.MakeXYWH(self.x, self.y, w, 1.3 * s); c.drawRect(b.makeOffset(8, 14), paint((0, 0, 0), .5 * a, blur=16)); c.drawRect(b, paint(GOLD, .96 * a)); draw_text(c, res, self.text, self.x + .3 * s, self.y + .99 * s, s, "cond", (20, 17, 12), a, .04); c.restore()


class Photo(Case):
    """Une vraie photo plein cadre, sans retouche : on n'en montre qu'une zone (gauche, haut, droite, bas, en fraction), au format du panneau."""

    def __init__(self, key, at, zone=(0, 0, 1, 1), voile=90):
        super().__init__(at); self.key, self.zone, self.voile = key, zone, voile

    def fond(self, c, res, t, r):
        im = res.image(self.key, px=2048); w, h = im.width(), im.height(); a, b, d, e = self.zone; x, y, l, k = a * w, b * h, (d - a) * w, (e - b) * h
        if l / k > PW / PH: x, l = x + (l - k * PW / PH) / 2, k * PW / PH
        else: y, k = y + (k - l * PH / PW) / 2, l * PH / PW
        c.drawImageRect(im, skia.Rect.MakeXYWH(x, y, l, k), r, SAMPLING, skia.Paint(AntiAlias=True)); q = skia.Paint(); q.setShader(skia.GradientShader.MakeLinear([skia.Point(0, r.top()), skia.Point(0, r.top() + PH * .36)], [skia.Color(8, 7, 10, self.voile), skia.Color(8, 7, 10, 0)])); c.drawRect(r, q)


class Cliche(Case):
    """Une vraie photo en hauteur, entière, à bord blanc, devant la même photo floue. fx = son centre (fraction du panneau)."""

    def __init__(self, key, at, fx=.3, haut=.86, rot=-1.2, zone=None, sombre=.58):
        super().__init__(at); self.key, self.fx, self.haut, self.rot, self.zone, self.sombre, self.flou = key, fx, haut, rot, zone or (0, 0, 1, 1), sombre, None

    def fond(self, c, res, t, r):
        im = res.image(self.key, px=2048); w, h = im.width(), im.height(); a, b, d, e = self.zone; s = skia.Rect.MakeXYWH(a * w, b * h, (d - a) * w, (e - b) * h)
        if self.flou is None:
            z = skia.Surface.MakeRasterN32Premul(200, 112); k = max(200 / s.width(), 112 / s.height()); u, v = 200 / k, 112 / k; p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(6, 6, skia.TileMode.kClamp)); z.getCanvas().drawImageRect(im, skia.Rect.MakeXYWH(s.left() + (s.width() - u) / 2, s.top() + (s.height() - v) * .3, u, v), skia.Rect.MakeXYWH(-12, -7, 224, 126), SAMPLING, p); self.flou = z.makeImageSnapshot()
        c.drawImageRect(self.flou, skia.Rect.MakeXYWH(8, 5, 184, 102), r, SAMPLING, skia.Paint(AntiAlias=True)); c.drawRect(r, paint((8, 8, 11), self.sombre)); H = PH * self.haut; W = H * s.width() / s.height(); c.save(); c.translate(r.left() + self.fx * PW, self.y - 30); c.rotate(self.rot); b = skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H)
        c.drawRect(b.makeOutset(34, 34).makeOffset(24, 40), paint((0, 0, 0), .65, blur=50)); c.drawRect(b.makeOutset(34, 34), paint((248, 245, 238))); c.drawImageRect(im, s, b, SAMPLING, skia.Paint(AntiAlias=True)); c.restore()


class Bouton(Item):
    """Le bouton jaune « ABONNEZ-VOUS » : il apparaît, puis s'enfonce comme si on appuyait (à tap)."""
    z = 71

    def __init__(self, x, y, txt, taille, t_in, tap=None, t_out=None):
        super().__init__(t_in, t_out); self.x, self.y, self.text, self.size, self.tap = x, y, txt, taille, tap

    def cues(self):
        return [("pop", self.t_in, .8, {})] + ([("pop", self.tap, 1.0, {})] if self.tap else [])

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - 1500, self.y - 2 * self.size, 3000, 4 * self.size)

    def draw(self, c, res, t):
        u = ramp(t, self.t_in, .35); a = min(1, 3 * u) * self.fade(t)
        if a <= 0: return
        s = self.size; w = text_width(res, self.text, s, "cond", .05) + 1.3 * s; k = ease_out_back(u) * (1 + .014 * math.sin(t * 4.4)); d = t - self.tap if self.tap else -1; k *= 1 - .09 * math.exp(-((d - .1) / .09) ** 2); c.save(); c.translate(self.x, self.y); c.scale(k, k); b = skia.Rect.MakeXYWH(-w / 2, -.86 * s, w, 1.72 * s)
        c.drawRoundRect(b.makeOffset(0, 22), .5 * s, .5 * s, paint((0, 0, 0), .6 * a, blur=30)); c.drawRoundRect(b, .5 * s, .5 * s, paint(GOLD, a)); draw_text(c, res, self.text, 0, .35 * s, s, "cond", (20, 17, 12), a, .05, "center")
        if 0 < d < .6: c.drawRoundRect(b.makeOutset(190 * d, 190 * d), .5 * s + 190 * d, .5 * s + 190 * d, paint(GOLD, .8 * a * (1 - d / .6), stroke=12))
        c.restore()


class Battants(Item):
    """Les deux battants gris d'une scène. cles = [(instant, angle)] : 0 = fermé, 103 = grand ouvert. Une ligne de lumière jaune passe quand c'est fermé."""
    z = 62
    _image = None

    def __init__(self, at, cles=(), lumiere=((-1, 1.0),), eteint=None):
        super().__init__(-1, sfx=False); self.at, self.cles, self.lum, self.eteint = at, sorted(cles) or [(-1, OUVERT)], sorted(lumiere), eteint

    @staticmethod
    def val(L, t):
        """Valeur entre deux clés, avec départ et arrivée en douceur."""
        T = [k[0] for k in L]; i = bisect.bisect_right(T, t) - 1
        if i < 0: return L[0][1]
        if i >= len(L) - 1: return L[-1][1]
        return L[i][1] + (L[i + 1][1] - L[i][1]) * ease_in_out((t - T[i]) / max(1e-6, T[i + 1] - T[i]))

    @classmethod
    def battant(cls):
        """Un battant de bois peint en gris, dessiné une fois (1000 x 1125)."""
        if cls._image is None:
            s = skia.Surface.MakeRaster(skia.ImageInfo.MakeN32Premul(1000, 1125)); g = random.Random(3)
            with s as c:
                c.clear(skia.Color(66, 70, 74))
                for i in range(5):
                    x = i * 200; v = g.randint(-7, 7); c.drawRect(skia.Rect.MakeXYWH(x, 0, 200, 1125), paint((68 + v, 72 + v, 76 + v)))
                    for _ in range(26):
                        xx, y, l = x + g.uniform(6, 194), g.uniform(-60, 1080), g.uniform(60, 420); c.drawLine(xx, y, xx + g.uniform(-3, 3), y + l, paint((30, 32, 35) if g.random() < .6 else (120, 122, 122), g.uniform(.05, .20), stroke=g.uniform(1, 3)))
                    c.drawLine(x, 0, x, 1125, paint((18, 19, 22), .9, stroke=6)); c.drawLine(x + 5, 0, x + 5, 1125, paint((128, 130, 130), .25, stroke=2))
                for y in (150, 975):
                    c.drawRect(skia.Rect.MakeXYWH(0, y - 52 + 10, 1000, 104), paint((0, 0, 0), .4, blur=10)); c.drawRect(skia.Rect.MakeXYWH(0, y - 52, 1000, 104), paint((74, 78, 81))); c.drawLine(0, y - 50, 1000, y - 50, paint((150, 152, 150), .3, stroke=3))
                    for x in range(60, 1000, 176): c.drawCircle(x, y, 8, paint((28, 29, 31))); c.drawCircle(x - 2, y - 2, 4, paint((140, 140, 138), .6))
                c.drawRoundRect(skia.Rect.MakeXYWH(888, 500, 44, 150), 20, 20, paint((34, 33, 32))); c.drawRoundRect(skia.Rect.MakeXYWH(800, 548, 124, 26), 13, 13, paint((0, 0, 0), .5, blur=6)); c.drawRoundRect(skia.Rect.MakeXYWH(800, 540, 124, 26), 13, 13, paint((176, 150, 96)))
                g2 = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 1125)], [skia.Color(20, 24, 34, 120), skia.Color(0, 0, 0, 0), skia.Color(8, 8, 10, 130)], [0, .45, 1]); p = skia.Paint(); p.setShader(g2); c.drawRect(skia.Rect.MakeWH(1000, 1125), p)
            cls._image = s.makeImageSnapshot().withDefaultMipmaps()
        return cls._image

    def bounds(self, res):
        return cadre(self.at).makeOutset(JX, JY)

    def draw(self, c, res, t):
        a = self.val(self.cles, t); x0, y0 = self.at; th = math.radians(a); lu = self.val(self.lum, t); r = cadre(self.at)
        ferme = max(0, 1 - a / 14)                                       # 1 quand la porte est close
        c.drawRect(r.makeOutset(70, 70), paint((20, 19, 21), 1, stroke=140)); c.drawRect(r.makeOutset(126, 126), paint((74, 66, 58), .9, stroke=12)); c.drawRect(r.makeOutset(8, 8), paint((6, 6, 8), .9, stroke=16))      # le cadre de bois
        if a < 88: c.drawRect(r.makeOutset(40, 40), paint((6, 6, 8), .78 * (1 - a / 88)))
        im = self.battant(); l = PW / 2; co, si = math.cos(th), math.sin(th); f = 1 / (1 - .30 * si); ombre = .10 + .52 * si if a < 90 else .46
        for s in (-1, 1):
            xh = x0 + s * l; xl = xh - s * l * co * (1 + .10 * si); hh, hl = PH / 2, PH / 2 * f
            src = [skia.Point(0, 0), skia.Point(1000, 0), skia.Point(1000, 1125), skia.Point(0, 1125)]; dst = [skia.Point(xh, y0 - hh), skia.Point(xl, y0 - hl), skia.Point(xl, y0 + hl), skia.Point(xh, y0 + hh)]
            m = skia.Matrix(); m.setPolyToPoly(src, dst); c.save(); c.concat(m)
            k = skia.Paint(AntiAlias=True); v = int(255 * (1 - ombre)); k.setColorFilter(skia.ColorFilters.Blend(skia.Color(v, v, min(255, v + 6)), skia.BlendMode.kModulate)); c.drawImageRect(im, skia.Rect.MakeWH(1000, 1125), SAMPLING, k)
            if a >= 90: c.drawRect(skia.Rect.MakeWH(1000, 1125), paint((255, 196, 110), .20 * lu))
            c.restore()
            if 2 < a < 88: c.drawLine(xl, y0 - hl, xl, y0 + hl, paint((255, 214, 140), .7 * lu * min(1, a / 20), stroke=20))
        if ferme > 0 and lu > 0:
            for w, al, b in ((240, .22, 90), (70, .5, 26), (20, .95, 0)):
                k = paint((255, 196, 84) if b else (255, 236, 180), al * lu * ferme, stroke=w, blur=b or None)
                c.drawLine(x0, r.top(), x0, r.bottom(), paint((255, 196, 84), al * .55 * lu * ferme, stroke=w * .45, blur=b or None)); c.drawLine(r.left() + 30, r.bottom() - 6, r.right() - 30, r.bottom() - 6, k)
        if a >= 88:
            for s in (-1, 1): c.drawRect(skia.Rect.MakeXYWH(x0 + s * (l + JX / 4) - JX / 4, y0 - PH / 2, JX / 2, PH), paint((255, 186, 96), .05 * lu, blur=160))


class Nuit(Item):
    """Toute la façade s'assombrit, sauf le bas, autour de la petite porte."""
    z = 63

    def __init__(self, t0, dur, a):
        super().__init__(t0, sfx=False); self.dur, self.a = dur, a

    def bounds(self, res):
        return skia.Rect.MakeLTRB(-90000, HAUT - 20000, 90000, SOL)

    def draw(self, c, res, t):
        k = self.a * ease_in_out(ramp(t, self.t_in, self.dur)); n = lambda a: skia.Color(4, 5, 9, int(255 * a * k)); p = skia.Paint()
        p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, SOL - 2600), skia.Point(0, SOL - 300)], [n(1), n(0)])); c.drawRect(self.bounds(res), p)


class Seuil(Suite):
    """La petite porte jaune : l'image se fond dans la nuit sur ses bords."""
    z = 6
    K = 1.52

    def __init__(self, at, plages):
        super().__init__(at, plages, voile=0)

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - PW * self.K / 2, self.y - PH * self.K / 2, PW * self.K, PH * self.K)

    def draw(self, c, res, t):
        r = self.bounds(res); c.saveLayer(r, None); c.save(); c.translate(self.x, self.y); c.scale(self.K, self.K); c.translate(-self.x, -self.y); self.fond(c, res, t, cadre((self.x, self.y))); c.restore()
        g = skia.GradientShader.MakeRadial(skia.Point(0, 0), 1, [skia.Color(0, 0, 0, 255), skia.Color(0, 0, 0, 255), skia.Color(0, 0, 0, 0)], [0, .62, 1], skia.TileMode.kClamp, 0, skia.Matrix.Translate(self.x, self.y + PH * .05).preScale(r.width() * .5, r.height() * .5))
        p = skia.Paint(); p.setShader(g); p.setBlendMode(skia.BlendMode.kDstIn); c.drawRect(r, p); c.restore()


class Halo(Item):
    """Le reste du panneau s'assombrit : la lumière ne garde qu'un personnage. (fx, fy) et r en fraction du panneau."""
    z = 9

    def __init__(self, at, fx, fy, r, t_in, t_out=None, a=.72, dur=.7):
        super().__init__(t_in, t_out, sfx=False); self.at, self.a, self.dur, self.r = at, a, dur, r * PW; self.c = (at[0] + (fx - .5) * PW, at[1] + (fy - .5) * PH)

    def bounds(self, res):
        return cadre(self.at)

    def draw(self, c, res, t):
        u = ease_in_out(ramp(t, self.t_in, self.dur)) * self.fade(t) * self.a
        if u <= 0: return
        p = skia.Paint(); p.setShader(skia.GradientShader.MakeRadial(skia.Point(*self.c), self.r * 2.2, [skia.Color(0, 0, 0, 0), skia.Color(3, 4, 8, int(150 * u)), skia.Color(3, 4, 8, int(255 * u))], [.28, .58, 1])); c.drawRect(cadre(self.at), p)


class Larme(Item):
    """Une larme naît sous les lunettes, hésite, puis coule."""
    z = 9

    def __init__(self, at, pts, t_in, dur=2.6):
        super().__init__(t_in, sfx=False); self.at, self.dur = at, dur; self.P = [(at[0] + (a - .5) * PW, at[1] + (b - .5) * PH) for a, b in pts]

    def bounds(self, res):
        return cadre(self.at)

    def pos(self, u):
        u = max(0, min(.9999, u)) * (len(self.P) - 1); i = int(u); f = u - i; a, b = self.P[i], self.P[i + 1]; return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f

    def draw(self, c, res, t):
        n = ease_out_cubic(ramp(t, self.t_in, .7))
        if n <= 0: return
        v = ramp(t, self.t_in + .9, self.dur); v = v * v * (1.5 - .5 * v) if v < 1 else 1; x, y = self.pos(v); q = skia.Path(); q.moveTo(*self.P[0])
        for i in range(1, 41): q.lineTo(*self.pos(v * i / 40))
        c.drawPath(q, paint((255, 244, 226), .26 * n, stroke=15, blur=3)); c.drawPath(q, paint((255, 255, 255), .30 * n, stroke=5))
        s = 30 * n; d = skia.Path(); d.moveTo(x, y - 2.3 * s); d.cubicTo(x + .5 * s, y - 1.1 * s, x + s, y - .5 * s, x + s, y + .25 * s); d.arcTo(skia.Rect.MakeLTRB(x - s, y - .75 * s, x + s, y + 1.25 * s), 0, 180, False); d.cubicTo(x - s, y - .5 * s, x - .5 * s, y - 1.1 * s, x, y - 2.3 * s); d.close()
        c.save(); c.translate(7, 11); c.drawPath(d, paint((40, 18, 8), .45 * n, blur=9)); c.restore(); c.drawPath(d, paint((214, 226, 236), .55 * n)); c.drawPath(d, paint((255, 255, 255), .7 * n, stroke=4)); c.drawCircle(x - .35 * s, y - .05 * s, .26 * s, paint((255, 255, 255), .95 * n)); c.drawCircle(x + .3 * s, y + .6 * s, .36 * s, paint((255, 214, 150), .55 * n, blur=5))


class Nuee(Item):
    """Des papillons de nuit qui volent dans la lumière."""
    z = 10

    def __init__(self, at, n, t_in, seed=4, t_out=None, taille=(26, 60)):
        super().__init__(t_in, t_out, sfx=False); self.at = at; g = random.Random(seed)
        self.p = [(g.uniform(-.5, .5), g.uniform(-.48, .30), g.uniform(*taille), g.uniform(0, 6.3), g.uniform(.5, 1.3), g.uniform(7, 13), g.uniform(0, 1.6), g.uniform(140, 420)) for _ in range(n)]

    def bounds(self, res):
        return cadre(self.at)

    def draw(self, c, res, t):
        o = self.fade(t)
        if o <= 0 or res.screen_scale < .1: return
        c.save(); c.clipRect(cadre(self.at))
        for fx, fy, s, ph, v, bat, d, amp in self.p:
            a = ramp(t, self.t_in + d, .5) * o
            if a <= 0: continue
            k = lambda q: (self.at[0] + fx * PW + amp * math.sin(q * v + ph) + amp * .45 * math.sin(q * v * 2.3 + 2 * ph), self.at[1] + fy * PH + amp * .6 * math.cos(q * v * 1.2 + ph) + 50 * math.sin(q * v * 3.1 + ph))
            (x, y), (x2, y2) = k(t), k(t + .05); ouv = .25 + .75 * abs(math.sin(t * bat + ph)); c.save(); c.translate(x, y); c.rotate(math.degrees(math.atan2(y2 - y, x2 - x)) + 90)
            c.drawCircle(0, 0, s * 1.3, paint((255, 232, 190), .10 * a, blur=s * .8))
            for q in (-1, 1):
                w = skia.Path(); w.moveTo(0, -.15 * s); w.cubicTo(q * s * ouv * .7, -1.05 * s, q * s * 1.35 * ouv, -.75 * s, q * s * 1.15 * ouv, -.05 * s); w.cubicTo(q * s * .95 * ouv, .25 * s, q * s * .75 * ouv, .75 * s, 0, .35 * s); w.close(); c.drawPath(w, paint((206, 200, 188), .88 * a)); c.drawPath(w, paint((120, 112, 102), .55 * a, stroke=s * .05))
            c.drawLine(0, -.35 * s, 0, .5 * s, paint((92, 84, 76), .95 * a, stroke=s * .17)); c.restore()
        c.restore()


class Terrain(Tableau):
    """Un terrain vu de haut, à la craie : le joueur jaune passe les adversaires un par un et finit au but (t0 -> t1)."""
    FOND, PAS = (17, 46, 38), [(-1500, 260), (-1060, 40), (-760, -250), (-430, -60), (-120, 230), (230, 20), (540, -270), (880, -60), (1180, 150), (1440, 10), (1760, -40)]
    ROUGES = [(-760, -60), (-400, -290), (-110, 20), (240, 250), (560, -60), (900, 180), (1210, -60)]

    def __init__(self, at, titre, t0, t1, pas=None, rouges=None):
        super().__init__(at, titre, []); self.t0, self.t1 = t0, t1; self.PAS, self.ROUGES = pas or self.PAS, rouges or self.ROUGES
        p = skia.Path(); P = self.PAS; p.moveTo(*P[0])
        for i in range(1, len(P) - 1): p.quadTo(*P[i], (P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2)
        p.lineTo(*P[-1]); self.chemin = p

    def fond(self, c, res, t, r):
        super().fond(c, res, t, r); c.save(); c.translate(self.x, self.y)
        l = lambda a=.34: paint((226, 232, 222), a, stroke=13)
        c.drawRect(skia.Rect.MakeLTRB(-1760, -470, 1760, 430), paint(self.FOND, .75)); c.drawRect(skia.Rect.MakeLTRB(-1760, -470, 1760, 430), l()); c.drawLine(0, -470, 0, 430, l()); c.drawCircle(0, -20, 170, l())
        for s in (-1, 1):
            a, b, e = sorted((s * 1760, s * 1380)), sorted((s * 1760, s * 1600)), sorted((s * 1760, s * 1840)); c.drawRect(skia.Rect.MakeLTRB(a[0], -260, a[1], 220), l()); c.drawRect(skia.Rect.MakeLTRB(b[0], -140, b[1], 100), l()); c.drawRect(skia.Rect.MakeLTRB(e[0], -90, e[1], 50), l(.7))
        u = ease_in_out(ramp(t, self.t0, self.t1 - self.t0)); fin = 1 - .65 * ramp(t, self.t1, .35)
        if t >= self.t0 - .2:
            m = skia.PathMeasure(self.chemin, False); L = m.getLength(); pos, _ = m.getPosTan(L * u); q = skia.Path(); m.getSegment(0, L * u, q, True)
            for k, (x, y) in enumerate(self.ROUGES):
                d = max(0, 1 - abs(x - pos.fX) / 260); c.drawCircle(x + 46 * d, y + (60 if y > pos.fY else -60) * d, 48, paint((214, 62, 52), .9 * fin))
            c.drawPath(q, paint(GOLD, .55 * fin, stroke=34, blur=22)); c.drawPath(q, paint(GOLD, .95 * fin, stroke=15)); c.drawCircle(pos.fX, pos.fY, 76, paint(GOLD, .5 * fin, blur=34)); c.drawCircle(pos.fX, pos.fY, 50, paint(GOLD, fin))
        c.restore()


class Cardio(Case):
    """Le tracé du cœur : affolé, puis le laser, puis calme. phases = [(instant, battements par minute)]."""

    def __init__(self, at, phases, laser):
        super().__init__(at); self.ph, self.laser = phases, laser

    def phase(self, t):
        s = 0
        for i, (a, b) in enumerate(self.ph):
            f = self.ph[i + 1][0] if i + 1 < len(self.ph) else 1e9
            if t > a: s += (min(t, f) - a) * b / 60
        return s

    def rythme(self, t):
        return [b for a, b in self.ph if a <= t][-1] if t >= self.ph[0][0] else self.ph[0][1]

    def fond(self, c, res, t, r):
        g = skia.GradientShader.MakeRadial(skia.Point(self.x, self.y), 2600, [skia.Color(17, 32, 34), skia.Color(7, 12, 14)]); p = skia.Paint(); p.setShader(g); c.drawRect(r, p)
        for i in range(41): c.drawLine(r.left() + i * 100, r.top(), r.left() + i * 100, r.bottom(), paint((120, 190, 170), .13 if i % 5 == 0 else .05, stroke=5))
        for i in range(24): c.drawLine(r.left(), r.top() + i * 100, r.right(), r.top() + i * 100, paint((120, 190, 170), .13 if i % 5 == 0 else .05, stroke=5))
        f = lambda u: .11 * math.exp(-((u - .18) / .035) ** 2) - .14 * math.exp(-((u - .345) / .012) ** 2) + 1.0 * math.exp(-((u - .375) / .014) ** 2) - .30 * math.exp(-((u - .41) / .014) ** 2) + .20 * math.exp(-((u - .62) / .055) ** 2)
        x1 = self.x + 900; q = skia.Path(); n = 620; D = 4.2; calme = self.rythme(t) < 100
        for i in range(n + 1):
            tt = t - D * (1 - i / n); y = self.y + 60 - 640 * f(self.phase(tt) % 1) + (26 * math.sin(tt * 47) * (self.rythme(tt) > 100)); (q.lineTo if i else q.moveTo)(r.left() + (x1 - r.left()) * i / n, y)
        rgb = (126, 240, 178) if calme else (255, 92, 74)
        c.drawPath(q, paint(rgb, .45, stroke=46, blur=30)); c.drawPath(q, paint(rgb, 1, stroke=17)); y = self.y + 60 - 640 * f(self.phase(t) % 1); c.drawCircle(x1, y, 62, paint(rgb, .6, blur=40)); c.drawCircle(x1, y, 26, paint((255, 255, 255)))
        a, b = self.laser
        if a <= t < b + .5:
            k = ease_out_cubic(ramp(t, a, .25)) * (1 - ramp(t, b, .5)); yy = self.y + 60; c.drawLine(r.right(), r.top() + 100, x1, yy, paint((255, 40, 30), .5 * k, stroke=54, blur=30)); c.drawLine(r.right(), r.top() + 100, x1, yy, paint((255, 190, 170), k, stroke=12)); c.drawCircle(x1, yy, 120 + 22 * math.sin(t * 38), paint((255, 90, 60), .8 * k, blur=50))


class Calendrier(Case):
    """Douze mois épinglés ; sa famille vient une fois sur quatre."""
    MOIS = "JAN FÉV MAR AVR MAI JUIN JUIL AOÛT SEP OCT NOV DÉC".split()

    def __init__(self, at, t0, t1):
        super().__init__(at); self.t0, self.t1 = t0, t1

    def fond(self, c, res, t, r):
        Bois.fond(self, c, res, t, r)
        for i, m in enumerate(self.MOIS):
            x, y = self.x + (i % 4 - 1.5) * 860, self.y - 130 + (i // 4 - 1) * 600; oui = i % 4 == 3; g = random.Random(i); q = ease_out_cubic(ramp(t, self.t0 + .07 * i, .3)); c.save(); c.translate(x, y); c.rotate(g.uniform(-2.2, 2.2)); z = .8 + .2 * q; c.scale(z, z); b = skia.Rect.MakeXYWH(-370, -255, 740, 510)
            if q > 0:
                c.drawRect(b.makeOffset(18, 30), paint((0, 0, 0), .55 * q, blur=30)); v = ease_out_back(ramp(t, self.t1 + .32 * (i // 4), .3)) if oui else 0; gris = ramp(t, self.t1 + .1, .6) * (not oui)
                c.drawRect(b, paint(tuple(int(w * (1 - .55 * gris)) for w in (243, 235, 214)), q)); c.drawRect(skia.Rect.MakeXYWH(-370, -255, 740, 130), paint((170, 52, 40) if oui or gris < .5 else (92, 50, 44), q)); draw_text(c, res, m, 0, -148, 118, "cond", CREAM, q, .04, "center")
                for k in range(28): c.drawRect(skia.Rect.MakeXYWH(-322 + (k % 7) * 94, -92 + (k // 7) * 82, 66, 52), paint((120, 110, 96), .28 * q))
                if v > 0:
                    c.scale(v, v); h = skia.Path(); h.moveTo(-170, 60); h.lineTo(-40, 180); h.lineTo(210, -90); c.drawPath(h, paint((0, 0, 0), .35, stroke=64, blur=14)); c.drawPath(h, paint(GOLD, 1, stroke=58))
            c.restore()


class Dossard(Item):
    """Un numéro imprimé sur le maillot : le 28 qu'il demande, barré, puis le 7 qu'on lui donne."""
    z = 9

    def __init__(self, x, y, size, t28, tbarre, t7):
        super().__init__(t28, sfx=False); self.x, self.y, self.s, self.b, self.t7 = x, y, size, tbarre, t7

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - self.s, self.y - self.s, 2 * self.s, 2 * self.s)

    def draw(self, c, res, t):
        s = self.s; a, o = ramp(t, self.t_in, .3), 1 - ramp(t, self.t7 - .12, .12)
        if a * o > 0:
            draw_text(c, res, "28", self.x + 6, self.y + .36 * s + 10, s, "cond", (60, 6, 8), .6 * a * o, .02, "center"); draw_text(c, res, "28", self.x, self.y + .36 * s, s, "cond", (246, 240, 228), .9 * a * o, .02, "center"); u = ease_out_cubic(ramp(t, self.b, .22))
            if u > 0: c.drawLine(self.x - .62 * s, self.y + .34 * s, self.x - .62 * s + 1.24 * s * u, self.y + .34 * s - .68 * s * u, paint((20, 10, 10), .5 * o, stroke=.11 * s, blur=12)); c.drawLine(self.x - .62 * s, self.y + .34 * s, self.x - .62 * s + 1.24 * s * u, self.y + .34 * s - .68 * s * u, paint(GOLD, o, stroke=.085 * s))
        k = ramp(t, self.t7, .28)
        if k > 0:
            z = 1 + .9 * (1 - ease_out_back(k)); c.save(); c.translate(self.x, self.y); c.scale(z, z); draw_text(c, res, "7", 8, .44 * s + 12, 1.22 * s, "cond", (60, 6, 8), .6 * min(1, k * 2), 0, "center"); draw_text(c, res, "7", 0, .44 * s, 1.22 * s, "cond", (252, 247, 236), min(1, k * 2), 0, "center"); c.restore()


class Ecran(Item):
    """La vieille vidéo joue sur le téléviseur de la maquette : le clip du père, posé en perspective sur l'écran."""
    z = 7

    def __init__(self, at, coins, suite, t_in, zone=(.10, .02, .98, .99)):
        super().__init__(-1, sfx=False); self.at, self.suite, self.t0, self.zone = at, suite, t_in, zone; self.q = [skia.Point(at[0] + (a - .5) * PW, at[1] + (b - .5) * PH) for a, b in coins]; self.nb, self.vu = None, None

    def bounds(self, res):
        return cadre(self.at)

    def draw(self, c, res, t):
        d = res.prep / "video" / self.suite; self.nb = self.nb or len(list(d.glob("*.jpg"))); k = 1 + max(0, min(self.nb - 1, int((t - self.t0) * 30)))
        if self.vu is None or self.vu[0] != k: self.vu = (k, skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(str(d / f"{k:04d}.jpg"))).withDefaultMipmaps())
        im = self.vu[1]; w, h = im.width(), im.height(); z = self.zone; s = skia.Rect.MakeLTRB(z[0] * w, z[1] * h, z[2] * w, z[3] * h); m = skia.Matrix(); m.setPolyToPoly([skia.Point(0, 0), skia.Point(1600, 0), skia.Point(1600, 1000), skia.Point(0, 1000)], self.q); c.save(); c.concat(m); b = skia.Rect.MakeWH(1600, 1000)
        p = skia.Paint(AntiAlias=True); p.setColorFilter(skia.ColorFilters.Matrix([.98, .22, .05, 0, .05, .12, .92, .06, 0, .035, .05, .16, .66, 0, .01, 0, 0, 0, 1, 0])); c.drawImageRect(im, s, b, SAMPLING, p)
        for y in range(0, 1000, 14): c.drawRect(skia.Rect.MakeXYWH(0, y, 1600, 5), paint((10, 6, 4), .17))
        y = (t * 210) % 1300 - 150; c.drawRect(skia.Rect.MakeXYWH(0, y, 1600, 130), paint((255, 236, 200), .07, blur=30)); c.drawRect(b, paint((255, 226, 180), .05 + .03 * math.sin(t * 23)))
        g = skia.GradientShader.MakeRadial(skia.Point(800, 500), 1050, [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 0), skia.Color(8, 4, 2, 170)], [0, .6, 1]); q = skia.Paint(); q.setShader(g); c.drawRect(b, q); c.restore()


class Mille(Case):
    """Mille ballons, vingt rangées de cinquante : ceux qu'il a marqués s'allument. etapes = [(instant, durée, total)]."""

    def __init__(self, at, etapes):
        super().__init__(at); self.e = etapes; self.P = [(self.x - 1730 + (i % 50) * 70.6, self.y - 190 + (i // 50) * 47) for i in range(1000)]

    def total(self, t):
        v = 0
        for a, d, n in self.e: v = v + (n - v) * ease_in_out(ramp(t, a, d))
        return v

    def fond(self, c, res, t, r):
        g = skia.GradientShader.MakeRadial(skia.Point(self.x, self.y), 2600, [skia.Color(38, 30, 27), skia.Color(10, 9, 12)]); p = skia.Paint(); p.setShader(g); c.drawRect(r, p); v = self.total(t); n = int(v + .01)
        pts = [skia.Point(*q) for q in self.P]
        if n: c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode, pts[:n], paint(GOLD, .30, stroke=56, blur=12)); c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode, pts[:n], paint((255, 210, 104), 1, stroke=32)); c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode, [skia.Point(q.x() - 4, q.y() - 5) for q in pts[:n]], paint((255, 246, 214), .9, stroke=11))
        k = .55 + .45 * math.sin(t * 4)
        for q in pts[n:]: c.drawCircle(q, 15, paint((190, 176, 150), .30 + (.45 * k if len(pts) - n < 20 else 0), stroke=5))


class Duo(Case):
    """Lui devant la porte, seul à l'écran ; puis elle devant la barrière arrive de droite et prend la moitié. vues = [(image, fx, fy, largeur, instant)]."""

    def __init__(self, at, vues):
        super().__init__(at); self.v = vues

    def fond(self, c, res, t, r):
        c.drawRect(r, paint((6, 7, 10)))
        u = ease_out_cubic(ramp(t, self.v[1][4], .5)); x = PW * (1 - u / 2)
        for (n, fx, fy, l, _), (a, b) in zip(self.v, ((0, x), (x, x + PW / 2))):
            if a >= PW - 1: continue
            im = res.image(n, px=int(PW * res.scale * 1.6)); w, h = im.width(), im.height(); sh = l * w * PH / (PW / 2); sw = sh * (b - a) / PH; q = fx * w - sw / 2; c.drawImageRect(im, skia.Rect.MakeXYWH(min(w - sw, max(0, q)), min(h - sh, max(0, fy * h - sh / 2)), sw, sh), skia.Rect.MakeXYWH(r.left() + a, r.top(), b - a, PH), SAMPLING, skia.Paint(AntiAlias=True))
        g = skia.GradientShader.MakeLinear([skia.Point(0, r.top()), skia.Point(0, r.top() + PH * .36)], [skia.Color(6, 6, 9, 190), skia.Color(6, 6, 9, 0)]); p = skia.Paint(); p.setShader(g); c.drawRect(r, p); k = ease_out_cubic(ramp(t, self.v[1][4], .5))
        for w, a, b in ((170, .30, 60), (26, 1, 0)): c.drawLine(r.left() + x, self.y - PH / 2 * k, r.left() + x, self.y + PH / 2 * k, paint((255, 206, 104), a * (k > 0), stroke=w, blur=b or None))


class Minutes(Compteur):
    """Le chronomètre d'un match : 00:00 -> 90:00."""

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, .2) * self.fade(t)
        if a <= 0: return
        v = self.value * 60 * ease_in_out(ramp(t, self.t_in, self.dur)); txt = f"{int(v // 60):02d}:{int(v % 60):02d}"; f = res.font("cond", self.size); w = f.measureText("00:00") * 1.06; c.drawRoundRect(skia.Rect.MakeXYWH(self.x - w / 2 - 160, self.y - self.size * .86, w + 320, self.size * 1.04), 60, 60, paint((4, 6, 8), .8 * a)); x = self.x - w / 2
        for ch in txt: c.drawString(ch, x, self.y, f, paint(self.rgb, a)); x += f.measureText("0" if ch != ":" else ":") * 1.06
        if self.caption: draw_text(c, res, self.caption, self.x, self.y + self.cap * 1.9, self.cap, "cond", CREAM, .95 * a, .06, "center")
