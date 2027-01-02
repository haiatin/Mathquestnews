"""Le décor du film : 56 panneaux posés comme les briques d'un mur, une rangée sur deux décalée, dans l'ordre du récit.

Pendant le film on passe d'une brique à l'autre sans s'en rendre compte ; à la fin la caméra recule et toute sa vie forme un mur.
Les outils communs (Image, Tirage, Titre, Compteur, Tableau…) viennent du film de Messi.
"""
import importlib.util, math, pathlib, random
import skia
from engine import Item, SAMPLING, Stamp, XMarker, draw_text, ease_in_out, ease_out_back, ease_out_cubic, paint, partial_path, ramp, text_width

_s = importlib.util.spec_from_file_location("decor_messi", pathlib.Path(__file__).resolve().parent.parent / "messi-le-doigt-vers-le-ciel/decor.py")
_m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
CARTE, CREAM, GOLD, RED, SKY, PW, PH = _m.CARTE, _m.CREAM, _m.GOLD, _m.RED, _m.SKY, _m.PW, _m.PH
Bois, Case, Compteur, Image, Poussiere, Tableau, Tirage, Titre, Voile, cadre = _m.Bois, _m.Case, _m.Compteur, _m.Image, _m.Poussiere, _m.Tableau, _m.Tirage, _m.Titre, _m.Voile, _m.cadre
LOOK = dict(board="charcoal.png", bg=(12, 10, 9), grade=(1.012, 1.0, 0.98), grain=0.016, glow=0.20, vignette=0.40, curve=0.18)
JOINT = 260                                            # l'épaisseur du mortier entre deux briques
COLS, RANGS = 8, 7
NOMS = """entree carte rg23 podium23 mur balkans pizzeria grillage
jelena sac objets famille tele coupe miroir lecon
piscine fond immeuble rue chaise gateau ruines billet
dettes europe depart monde nadal16 plie salon herbe_vraie
wimbledon11 herbe quatre appel couloir lampe vestiaire score13
coeur stade passeport etreinte newyork23 genou duel or
soir ao26 suisse26 or_paris herbes troue frappe deux""".split()
assert len(NOMS) == COLS * RANGS and len(set(NOMS)) == len(NOMS), len(NOMS)


def brique(c, r):
    """Centre de la brique de colonne c et de rangée r."""
    return (c - (COLS - 1) / 2 + (.25 if r % 2 else -.25)) * (PW + JOINT), (r - (RANGS - 1) / 2) * (PH + JOINT)


CASES = {n: brique(i % COLS if (i // COLS) % 2 == 0 else COLS - 1 - i % COLS, i // COLS) for i, n in enumerate(NOMS)}      # aller, puis retour


class Suite(Image):
    """Un panneau dont l'image change : plages = [(instant, source, première image, joue, durée du fondu)].

    source = « @nom » pour une image fixe, sinon une suite d'images de assets/prep/video/<source>/."""

    def __init__(self, at, plages, cy=0.5, voile=170):
        super().__init__(None, at, cy, voile)
        self.plages, self.nb, self.vues = sorted(plages), {}, {}

    def cle(self, res, q, t):
        t0, src, i0, joue, _ = q
        if src[0] == "@": return src[1:]
        d = res.prep / "video" / src
        if src not in self.nb: self.nb[src] = len(list(d.glob("*.jpg")))
        k = 1 + max(0, min(self.nb[src] - 1, i0 + (max(0, int(round((t - t0) * 30))) if joue else 0)))
        key = f"video {src}"
        if self.vues.get(src) != k:                               # une seule image gardée en mémoire par clip
            res.imgs[key] = skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(str(d / f"{k:04d}.jpg"))).withDefaultMipmaps(); self.vues[src] = k
        return key

    def fond(self, c, res, t, r):
        i = max([k for k, q in enumerate(self.plages) if q[0] <= t + 1e-6] or [0]); q = self.plages[i]
        u = ramp(t, q[0], q[4]) if i and q[4] else 1
        if u < 1:
            self.key = self.cle(res, self.plages[i - 1], t); super().fond(c, res, t, r)
            c.saveLayerAlpha(r, int(255 * u)); self.key = self.cle(res, q, t); super().fond(c, res, t, r); c.restore()
        else:
            self.key = self.cle(res, q, t); super().fond(c, res, t, r)


class Rideau(Item):
    """Une ombre douce posée sur un objet, qui se lève quand la voix le nomme."""
    z = 9

    def __init__(self, at, box, t_out):
        super().__init__(-1, None, sfx=False)
        x, y = at; (a, b, w, h) = box
        self.r, self.t = skia.Rect.MakeXYWH(x + (a - .5) * PW, y + (b - .5) * PH, w * PW, h * PH), t_out

    def bounds(self, res):
        return self.r.makeOutset(300, 300)

    def draw(self, c, res, t):
        u = ease_out_cubic(ramp(t, self.t, .4))
        if u < 1:
            c.drawRoundRect(self.r, 90, 90, paint((13, 8, 5), .93 * (1 - u), blur=60))


SURFACES = {"dur": (34, 92, 156), "gazon": (58, 118, 62), "terre": (188, 88, 46), "nuit": (30, 60, 118)}


class Vitrine(Case):
    """Les quatre grands tournois vus du ciel, quatre petits courts : celui qu'il a gagné s'allume, avec l'année. Puis l'or olympique."""

    def __init__(self, at, courts, or_):
        super().__init__(at); self.courts, self.or_ = courts, or_

    def court(self, c, res, t, cx, cy, w, h, sol, nom, annee, t0, t1):
        a = ease_out_cubic(ramp(t, t0, .4))
        if a <= 0: return
        u = ease_out_cubic(ramp(t, t1, .35)) if t1 is not None else 0
        coul = tuple(int((18 + .16 * v) * (1 - u) + v * u) for v in SURFACES[sol]); r = skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h)
        if u > 0:
            e = max(0, 1 - ramp(t, t1, .9)); c.drawRect(r.makeOutset(60, 60), paint(GOLD, (.30 + .5 * e) * u, blur=90))
        c.drawRect(r.makeOffset(18, 34), paint((0, 0, 0), .5 * a, blur=30)); c.drawRect(r, paint(coul, a))
        k = paint(tuple(int(110 * (1 - u) + 244 * u) for _ in range(3)), .55 * a + .3 * u, stroke=12); m = r.makeInset(w * .11, h * .10); c.drawRect(m, k)
        if h > w:
            s = m.makeInset(m.width() * .13, 0); c.drawLine(s.left(), s.top(), s.left(), s.bottom(), k); c.drawLine(s.right(), s.top(), s.right(), s.bottom(), k)
            for f in (.24, .76): c.drawLine(s.left(), m.top() + m.height() * f, s.right(), m.top() + m.height() * f, k)
            c.drawLine(cx, m.top() + m.height() * .24, cx, m.top() + m.height() * .76, k); c.drawLine(r.left() + w * .05, cy, r.right() - w * .05, cy, paint((240, 240, 235), (.35 + .5 * u) * a, stroke=20))
        c.drawRect(r, paint(GOLD if u > .5 else (120, 110, 92), a, stroke=16))
        if u > 0:
            z = 1 + .35 * (1 - ease_out_back(ramp(t, t1, .35))); c.save(); c.translate(cx, cy); c.scale(z, z)
            c.drawRect(skia.Rect.MakeXYWH(-w * .46, -190, w * .92, 340), paint((0, 0, 0), .45 * u, blur=70)); draw_text(c, res, annee, 0, 110, 330, "cond", GOLD, u, .02, "center"); c.restore()
        else:
            p = .55 + .45 * math.sin(t * 4.2) if t1 is not None and t > t0 + .8 else .5
            draw_text(c, res, "?", cx, cy + 120, 360, "cond", (200, 190, 170), a * (.35 + .4 * p), 0, "center")
        draw_text(c, res, nom, cx, r.bottom() + 150, 118, "cond", CREAM, a, .03, "center")

    def fond(self, c, res, t, r):
        g = skia.GradientShader.MakeRadial(skia.Point(self.x, self.y - 200), 2500, [skia.Color(58, 44, 34), skia.Color(24, 18, 16), skia.Color(10, 8, 9)], [0, .55, 1])
        p = skia.Paint(); p.setShader(g); c.drawRect(r, p)
        for i, (nom, sol, annee, t0, t1) in enumerate(self.courts):
            self.court(c, res, t, self.x + (i - 1.5) * 880, self.y - 330, 640, 1020, sol, nom, annee, t0, t1)
        nom, sol, annee, t0, t1 = self.or_; self.court(c, res, t, self.x, self.y + 565, 1500, 330, sol, nom, annee, t0, t1)


class Coeur(Item):
    """Un trait de lumière suit le cœur dessiné dans la terre."""
    z = 9
    P = [(.503, .425), (.468, .372), (.405, .392), (.386, .470), (.392, .570), (.440, .690), (.502, .788), (.560, .700), (.612, .575), (.622, .470), (.600, .392), (.540, .372), (.503, .425)]

    def __init__(self, at, t_in, dur, t_out=None):
        super().__init__(t_in, t_out, sfx=False); self.dur = dur; x, y = at; self.at = at
        Q = [(x + (a - .5) * PW, y + (b - .5) * PH) for a, b in self.P]; self.p = skia.Path(); self.p.moveTo(*Q[0]); n = len(Q)
        for i in range(n - 1):
            a, b, d, e = Q[i - 1] if i else Q[0], Q[i], Q[i + 1], Q[min(n - 1, i + 2)]
            self.p.cubicTo(b[0] + (d[0] - a[0]) / 6, b[1] + (d[1] - a[1]) / 6, d[0] - (e[0] - b[0]) / 6, d[1] - (e[1] - b[1]) / 6, *d)

    def bounds(self, res):
        return cadre(self.at)

    def draw(self, c, res, t):
        u, a = ease_in_out(ramp(t, self.t_in, self.dur)), self.fade(t)
        if u <= 0 or a <= 0: return
        s = partial_path(self.p, u); c.drawPath(s, paint(GOLD, .55 * a, stroke=70, blur=40)); c.drawPath(s, paint((255, 232, 170), .9 * a, stroke=16))


class Balles(Item):
    """Les balles de match : deux balles jaunes, qui s'éteignent quand il les sauve."""
    z = 20

    def __init__(self, x, y, r, t_in, sauvees, t_out=None):
        super().__init__(t_in, t_out, sfx=False); self.x, self.y, self.r, self.s = x, y, r, sauvees

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - 6 * self.r, self.y - 2 * self.r, 12 * self.r, 4 * self.r)

    def cues(self):
        return []

    def draw(self, c, res, t):
        for i, ts in enumerate(self.s):
            k = ease_out_back(ramp(t, self.t_in + .22 * i, .3)); a = min(1, k) * self.fade(t); m = ease_out_cubic(ramp(t, ts, .3))
            if a <= 0: continue
            x, R = self.x + (i - .5) * self.r * 3.2, self.r * max(.01, k) * (1 + .25 * max(0, 1 - ramp(t, ts, .3)) * (t >= ts))
            c.drawCircle(x, self.y, R * 1.5, paint((226, 240, 60), .35 * a * (1 - m), blur=60)); c.drawCircle(x + 8, self.y + 20, R, paint((0, 0, 0), .5 * a, blur=20))
            c.drawCircle(x, self.y, R, paint(tuple(int(v * (1 - m) + w * m) for v, w in zip((214, 232, 60), (70, 72, 66))), a))
            c.save(); q = skia.Path(); q.addCircle(x, self.y, R); c.clipPath(q, skia.ClipOp.kIntersect, True)
            for s in (-1, 1): c.drawCircle(x + s * R * 1.25, self.y, R * .95, paint((250, 250, 244), .8 * a * (1 - .6 * m), stroke=R * .11))
            c.restore()
            if m > 0:
                for s in (-1, 1): c.drawLine(x - R * .95 * m, self.y - s * R * .95 * m, x + R * .95 * m, self.y + s * R * .95 * m, paint(GOLD, a, stroke=R * .2))


class Cri(Item):
    """Le stade crie un nom, partout à la fois ; lui en entend un autre."""
    z = 21

    def __init__(self, at, t_in, t_flip, t_out, pts, un="ROGER !", deux="NOVAK !"):
        super().__init__(t_in, t_out, sfx=False); self.at, self.f, self.pts, self.un, self.deux = at, t_flip, pts, un, deux

    def bounds(self, res):
        return cadre(self.at)

    def draw(self, c, res, t):
        x0, y0 = self.at; o = self.fade(t); c.save(); c.clipRect(cadre(self.at))
        for i, (dx, dy, s, rot) in enumerate(self.pts):
            k = ramp(t, self.t_in + .13 * i, .16)
            if k <= 0: continue
            v = ramp(t, self.f + .045 * i, .30); echelle = abs(math.cos(math.pi * v)) if 0 < v < 1 else 1; pouls = 1 + .05 * math.sin(t * 9 + i)
            txt, rgb = (self.deux, GOLD) if v >= .5 else (self.un, CREAM); f = res.font("cond", s); w = f.measureText(txt)
            c.save(); c.translate(x0 + dx, y0 + dy); c.rotate(rot); c.scale(pouls * (1 + .5 * (1 - k)), pouls * max(.02, echelle) * (1 + .5 * (1 - k)))
            c.drawString(txt, -w / 2 + 6, s * .36 + 14, f, paint((0, 0, 0), .8 * o * k, blur=30)); c.drawString(txt, -w / 2, s * .36, f, paint(rgb, o * k * (.96 if i < 3 else .78))); c.restore()
        c.restore()


class Chrono(Compteur):
    """Une durée qui défile : 0 h 00 -> 4 h 57."""

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, .2) * self.fade(t)
        if a <= 0: return
        v = int(round(self.value * ease_out_cubic(ramp(t, self.t_in, self.dur)))); txt = f"{v // 60} H {v % 60:02d}"; f = res.font("cond", self.size)
        c.drawString(txt, self.x - f.measureText(txt) * 1.06 / 2, self.y + 16, f, paint((0, 0, 0), .85 * a, blur=60)); draw_text(c, res, txt, self.x, self.y, self.size, "cond", self.rgb, a, .02, "center")
        draw_text(c, res, self.caption, self.x, self.y + self.cap * 1.35, self.cap, "cond", CREAM, .95 * a * ramp(t, self.t_in + self.dur * .5, .3), .06, "center")


class Beton(Item):
    """Une brique de béton nue, au bord du mur : la matière du vrai mur, avec ses trous."""
    z = 2

    def __init__(self, c, r):
        super().__init__(-1, sfx=False); self.at = brique(c, r); self.g = random.Random(c * 31 + r * 7)
        self.sx, self.sy, self.miroir, self.l = self.g.uniform(.31, .40), self.g.uniform(.20, .27), self.g.random() < .5, self.g.uniform(.42, .62)

    def bounds(self, res):
        return cadre(self.at).makeOutset(60, 60)

    def draw(self, c, res, t):
        r = cadre(self.at).makeOutset(34, 34); im = res.image("troue", px=1500); w, h = im.width(), im.height(); sw = w * .36
        c.save()
        if self.miroir: c.translate(2 * self.at[0], 0); c.scale(-1, 1)
        c.drawImageRect(im, skia.Rect.MakeXYWH(w * self.sx, h * self.sy, sw, sw * r.height() / r.width()), r, SAMPLING, skia.Paint(AntiAlias=True)); c.restore()
        c.drawRect(r, paint((8, 8, 12), self.l))


class Rayons(Item):
    """À la fin, la lumière traverse le mur par ses trous."""
    z = 70

    def __init__(self, pts, t_in, t_out=None):
        super().__init__(t_in, t_out, sfx=False); self.pts = pts

    def bounds(self, res):
        return skia.Rect.MakeLTRB(-40000, -30000, 40000, 30000)

    def draw(self, c, res, t):
        for i, (x, y, L) in enumerate(self.pts):
            a = ease_in_out(ramp(t, self.t_in + .09 * i, 1.0)) * (.85 + .15 * math.sin(t * 1.7 + i)) * self.fade(t)
            if a <= 0: continue
            d = (-.86, .51); n = (-d[1], d[0]); p = skia.Path(); fin = (x + d[0] * L, y + d[1] * L)
            p.moveTo(x + n[0] * 120, y + n[1] * 120); p.lineTo(fin[0] + n[0] * 620, fin[1] + n[1] * 620); p.lineTo(fin[0] - n[0] * 620, fin[1] - n[1] * 620); p.lineTo(x - n[0] * 120, y - n[1] * 120); p.close()
            k = paint((255, 226, 160), 1, blur=140); k.setShader(skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(*fin)], [skia.Color(255, 222, 150, int(120 * a)), skia.Color(255, 214, 140, 0)])); c.drawPath(p, k)
            c.drawCircle(x, y, 330, paint((255, 214, 130), .45 * a, blur=160)); c.drawCircle(x, y, 135, paint((255, 246, 216), a, blur=14))


class Repere(XMarker):
    """Repère de carte dont le nom est écrit plus haut que le point : pour une ville en bas de l'image, là où passent les sous-titres."""
    haut = 300

    def bounds(self, res):
        r = super().bounds(res); r.outset(0, self.haut); return r

    def draw(self, c, res, t):
        nom, self.label = self.label, None
        super().draw(c, res, t); self.label = nom
        a = ramp(t, self.t_in, .35) * self.fade(t)
        if a <= 0: return
        k, s = self.k, 1 if self.side == "right" else -1; x0, y0 = self.x + s * 22 * k, self.y - 28 * k; tx, ty = self.x + s * 110 * k, self.y - self.haut
        p = skia.Path(); p.moveTo(x0, y0); p.quadTo(x0 + s * 30 * k, ty + 90 * k, tx - s * 10 * k, ty + 14 * k)
        c.drawPath(partial_path(p, ease_out_cubic(ramp(t, self.t_in + .15, .35))), paint(self.lrgb, .9 * a, stroke=5 * k))
        n = len(nom) * ramp(t, self.t_in + .3, .05 * len(nom) + .1) + .999; cote = "left" if s > 0 else "right"; y = ty + self.ls * k * .36
        draw_text(c, res, nom, tx + 4 * k, y + 7 * k, self.ls * k, "label", (0, 0, 0), .5 * a, .04, cote, reveal=n)
        draw_text(c, res, nom, tx, y, self.ls * k, "label", self.lrgb, a, .04, cote, reveal=n)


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
