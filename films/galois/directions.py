#!/usr/bin/env python3
"""Quatre directions créatives pour la série « Génies des maths », épisode pilote Évariste Galois.

Une image d'ouverture par direction, en vertical 1080x1920, entièrement dessinée par code :
  A  Le mensonge            l'enquête : une légende, un tampon
  B  Vingt ans              une bougie graduée, une vie
  C  L'équation interdite   cinq solutions qui s'échangent
  D  Tout ce gâchis         un gribouillis qui devient une forme parfaite

  python directions.py A B C D        -> out/direction_A.png ...
"""
import math
import pathlib
import random
import sys

import numpy as np
import skia

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
W, H = 1080, 1920
_tf = {}


def tf(name, wght=None):
    k = (name, wght)
    if k not in _tf:
        t = skia.Typeface.MakeFromFile(str(HERE / "fonts" / f"{name}.ttf"))
        if wght:
            pos = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(
                int.from_bytes(b"wght", "big"), wght)])
            args = skia.FontArguments()
            args.setVariationDesignPosition(skia.FontArguments.VariationPosition(pos))
            t = t.makeClone(args)
        _tf[k] = t
    return _tf[k]


def font(name, size):
    f = skia.Font(tf(name), size)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f


def col(rgb, a=1.0):
    return skia.Color4f(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, a)


def P(rgb, a=1.0, stroke=None, blur=None, mode=None, shader=None):
    p = skia.Paint(AntiAlias=True)
    p.setColor4f(col(rgb, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if mode:
        p.setBlendMode(mode)
    if shader:
        p.setShader(shader)
    return p


def width(s, f, track=0):
    return f.measureText(s) + track * max(0, len(s) - 1)


def text(c, s, x, y, f, p, align="left", track=0):
    w = width(s, f, track)
    x -= {"left": 0, "center": w / 2, "right": w}[align]
    if not track:
        c.drawString(s, x, y, f, p)
        return
    for ch in s:
        c.drawString(ch, x, y, f, p)
        x += f.measureText(ch) + track


def fit(s, name, maxw, size, track=0):
    f = font(name, size)
    while width(s, f, track) > maxw:
        size -= 2
        f = font(name, size)
    return f


def radial(cx, cy, r, stops):
    return skia.GradientShader.MakeRadial((cx, cy), r, [col(s[1], s[2]).toColor() for s in stops], [s[0] for s in stops])


def linear(p0, p1, stops):
    return skia.GradientShader.MakeLinear([p0, p1], [col(s[1], s[2]).toColor() for s in stops], [s[0] for s in stops])


def noise_image(seed, scale, w=W, h=H):
    """Bruit doux (plusieurs octaves), entre 0 et 1."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32)
    tot = 0
    for o, s in enumerate(scale):
        gw, gh = max(2, int(w / s) + 2), max(2, int(h / s) + 2)
        g = (rng.random((gh, gw)) * 255).astype(np.uint8)
        im = skia.Image.fromarray(np.dstack([g, g, g, np.full_like(g, 255)]), colorType=skia.kRGBA_8888_ColorType)
        im = im.resize(w, h, skia.SamplingOptions(skia.CubicResampler.Mitchell()))
        a = im.toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255
        k = 0.6 ** o
        acc += a * k
        tot += k
    return acc / tot


def finish(surface, seed=1, grain=0.045, vignette=0.55):
    """Vignette et grain communs aux quatre images."""
    a = surface.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((xx - W / 2) / (W * 0.80), (yy - H / 2) / (H * 0.66))
    a *= (1 - vignette * np.clip(d - 0.42, 0, 1) ** 1.5)[..., None]
    a += (np.random.default_rng(seed).normal(0, grain, (H, W, 1)) * (0.35 + 0.65 * (1 - a.mean(2, keepdims=True)))).astype(np.float32)
    a = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    return skia.Image.fromarray(np.dstack([a, np.full((H, W), 255, np.uint8)]), colorType=skia.kRGBA_8888_ColorType)


def fill_array(c, a):
    a = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    c.drawImage(skia.Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]), colorType=skia.kRGBA_8888_ColorType), 0, 0)


def shade(base, n, k):
    return np.array(base, np.float32)[None, None] / 255 * (1 + (n[..., None] - 0.5) * k)


# ---------------------------------------------------------------- A. Le mensonge
def direction_a(c):
    fill_array(c, shade((38, 30, 27), noise_image(3, (420, 90, 9, 3)), 0.75))
    c.drawPaint(P((255, 214, 150), 1, shader=radial(500, 760, 900, [(0, (255, 205, 140), 0.30), (1, (255, 205, 140), 0)])))

    def sheet(cx, cy, w, h, rot, rgb=(236, 226, 204), seed=5):
        c.save()
        c.translate(cx, cy)
        c.rotate(rot)
        c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 14, -h / 2 + 22, w, h), P((0, 0, 0), 0.6, blur=22))
        r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
        c.drawRect(r, P(rgb))
        c.save()
        c.clipRect(r)
        n = noise_image(seed, (160, 30, 5), 540, 540)
        a = (np.clip(n, 0, 1) * 255).astype(np.uint8)
        im = skia.Image.fromarray(np.dstack([a, a, a, np.full_like(a, 255)]), colorType=skia.kRGBA_8888_ColorType)
        c.drawImageRect(im, r, skia.SamplingOptions(skia.FilterMode.kLinear), P((255, 255, 255), 0.30, mode=skia.BlendMode.kSoftLight))
        c.restore()

    def pin(x, y):
        c.drawCircle(x + 9, y + 15, 17, P((0, 0, 0), 0.5, blur=8))
        c.drawCircle(x, y, 17, P((176, 30, 26)))
        c.drawCircle(x - 5, y - 6, 5.5, P((255, 190, 180), 0.75))

    # la légende, tapée à la machine
    sheet(480, 700, 780, 800, -2.2)
    ink = P((44, 34, 30))
    text(c, "LA LÉGENDE", -325, -300, font("cond", 62), P((150, 40, 30)), track=5)
    c.drawLine(-325, -272, 325, -272, P((44, 34, 30), 0.55, stroke=3))
    for i, l in enumerate(("À 20 ans,", "la nuit avant", "son duel,", "il invente", "une théorie", "entière.")):
        text(c, l, -325, -178 + i * 100, font("machine", 88), ink)
    # tampon
    c.save()
    c.translate(40, 262)
    c.rotate(-11)
    f = font("cond", 290)
    w = width("FAUX", f, 14)
    red = (196, 28, 24)
    c.saveLayer(None, None)
    c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 - 46, -236, w + 92, 290), 18, 18, P(red, 0.95, stroke=17))
    text(c, "FAUX", 0, 0, f, P(red, 0.95), "center", 14)
    n = noise_image(11, (26, 7, 3), 700, 420)
    m = np.clip((n - 0.30) * 10, 0.45, 1)
    m = (m * 255).astype(np.uint8)
    c.drawImage(skia.Image.fromarray(np.dstack([m, m, m, m]), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType),
                -350, -280, skia.SamplingOptions(), P((255, 255, 255), 1, mode=skia.BlendMode.kDstIn))
    c.restore()
    c.restore()
    c.restore()

    # la preuve : le mémoire déposé seize mois plus tôt
    sheet(640, 1335, 610, 300, 3.0, (226, 212, 184), 9)
    text(c, "17 JANVIER 1831", 0, -34, font("cond", 104), ink, "center", 3)
    text(c, "le mémoire est déjà", 0, 42, font("machine", 45), ink, "center")
    text(c, "à l'Académie", 0, 98, font("machine", 45), ink, "center")
    c.restore()

    s = skia.Path()
    s.moveTo(806, 338)
    s.cubicTo(1010, 620, 1010, 960, 846, 1222)
    c.save()
    c.translate(10, 16)
    c.drawPath(s, P((0, 0, 0), 0.5, stroke=7, blur=6))
    c.restore()
    c.drawPath(s, P((186, 26, 24), stroke=6.5))
    pin(806, 338)
    pin(846, 1222)


# ---------------------------------------------------------------- B. Vingt ans
def direction_b(c):
    c.clear(skia.Color4f(0.020, 0.016, 0.018, 1))
    cx, top, bot, hw = 430, 830, 1920, 128
    c.drawPaint(P((255, 255, 255), 1, shader=radial(cx, top - 150, 1150, [
        (0, (255, 170, 70), 0.62), (0.22, (214, 104, 30), 0.34), (0.6, (110, 44, 14), 0.13), (1, (0, 0, 0), 0)])))

    # cire
    wax = skia.Path()
    wax.moveTo(cx - hw, top + 26)
    wax.cubicTo(cx - hw + 20, top - 10, cx - 52, top + 32, cx, top + 26)
    wax.cubicTo(cx + 46, top + 18, cx + hw - 26, top - 16, cx + hw, top + 12)
    wax.lineTo(cx + hw, bot)
    wax.lineTo(cx - hw, bot)
    wax.close()
    c.drawPath(wax, P((255, 255, 255), 1, shader=linear((cx - hw, 0), (cx + hw, 0), [
        (0, (120, 84, 54), 1), (0.22, (232, 200, 150), 1), (0.5, (250, 228, 184), 1), (0.8, (206, 164, 112), 1), (1, (92, 58, 36), 1)])))
    c.save()
    c.clipPath(wax, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(cx - hw, top - 20, 2 * hw, 520), P((255, 255, 255), 1, mode=skia.BlendMode.kPlus,
               shader=linear((0, top - 20), (0, top + 500), [(0, (255, 150, 50), 0.60), (0.35, (220, 90, 24), 0.24), (1, (0, 0, 0), 0)])))
    c.drawRect(skia.Rect.MakeXYWH(cx - hw, top, 2 * hw, bot - top), P((0, 0, 0), 1, shader=linear((0, top + 250), (0, bot), [
        (0, (18, 8, 4), 0), (1, (18, 8, 4), 0.74)])))
    c.restore()
    rnd = random.Random(4)
    for x, l, r in ((cx - hw + 10, 330, 19), (cx - 62, 150, 15), (cx + 78, 235, 18), (cx + hw - 4, 120, 14)):
        d = skia.Path()
        d.moveTo(x - r, top + 14)
        d.cubicTo(x - r, top + l * 0.6, x - r * 0.7, top + l * 0.7, x - r, top + l)
        d.arcTo(skia.Rect.MakeXYWH(x - r, top + l - r, 2 * r, 2 * r), 180, -180, False)
        d.cubicTo(x + r * 0.7, top + l * 0.7, x + r, top + l * 0.5, x + r, top + 14)
        d.close()
        c.drawPath(d, P((60, 28, 12), 0.45, blur=8))
        c.drawPath(d, P((255, 255, 255), 1, shader=linear((x - r, 0), (x + r, 0), [
            (0, (196, 146, 92), 1), (0.45, (255, 232, 190), 1), (1, (170, 116, 68), 1)])))
    c.drawOval(skia.Rect.MakeXYWH(cx - hw + 26, top + 8, 2 * hw - 52, 40), P((255, 196, 96), 0.55, blur=9))

    # mèche et flamme
    m = skia.Path()
    m.moveTo(cx, top + 30)
    m.cubicTo(cx - 3, top - 10, cx + 9, top - 36, cx + 3, top - 66)
    c.drawPath(m, P((34, 20, 14), stroke=10))
    c.drawCircle(cx, top - 190, 190, P((255, 150, 40), 0.36, blur=80, mode=skia.BlendMode.kPlus))

    def flame(w, h, y0, lean):
        p = skia.Path()
        p.moveTo(cx + lean, y0 - h)
        p.cubicTo(cx + lean * 0.4 + w * 0.36, y0 - h * 0.66, cx + w, y0 - h * 0.40, cx + w * 0.86, y0 - h * 0.17)
        p.cubicTo(cx + w * 0.66, y0 + h * 0.03, cx - w * 0.66, y0 + h * 0.03, cx - w * 0.86, y0 - h * 0.17)
        p.cubicTo(cx - w, y0 - h * 0.42, cx + lean * 0.4 - w * 0.30, y0 - h * 0.64, cx + lean, y0 - h)
        p.close()
        return p
    y0 = top - 14
    c.drawPath(flame(84, 400, y0, 16), P((255, 128, 24), 0.75, blur=20, mode=skia.BlendMode.kPlus))
    c.drawPath(flame(74, 372, y0, 15), P((255, 255, 255), 1, blur=5, shader=linear((0, y0 - 372), (0, y0), [
        (0, (255, 150, 40), 0.85), (0.35, (255, 204, 96), 1), (0.75, (255, 240, 190), 1), (1, (110, 130, 220), 0.55)])))
    c.drawPath(flame(43, 232, y0 - 26, 7), P((255, 252, 232), 0.95, blur=10))

    # la vie, graduée sur la cire : 1811 en haut, 1832 en bas
    y1, y2 = top + 165, 1505
    for yr in range(1811, 1833):
        y = y1 + (yr - 1811) / 21 * (y2 - y1)
        big = yr in (1811, 1823, 1827, 1832)
        rgb = (255, 214, 150) if yr < 1832 else (255, 92, 62)
        c.drawLine(cx + hw + 22, y, cx + hw + (96 if big else 52), y, P(rgb, 0.95 if big else 0.42, stroke=5 if big else 3))
    for yr, lab in ((1811, "naissance"), (1823, "le lycée"), (1827, "les maths"), (1832, "le duel")):
        y = y1 + (yr - 1811) / 21 * (y2 - y1)
        rgb = (255, 226, 178) if yr < 1832 else (255, 104, 74)
        text(c, str(yr), cx + hw + 116, y + 25, font("cond", 74), P(rgb), track=2)
        text(c, lab, cx + hw + 254, y + 15, font("italic", 46), P(rgb, 0.85))

    text(c, "IL A 20 ANS", 90, 262, font("cond", 158), P((255, 240, 214)), track=4)
    text(c, "À VIVRE.", 90, 412, font("cond", 158), P((255, 176, 84)), track=4)


# ---------------------------------------------------------------- C. L'équation interdite
def direction_c(c):
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    n = noise_image(21, (500, 200))
    base = np.array((9, 14, 36), np.float32) * (1 - yy[..., None]) + np.array((24, 12, 44), np.float32) * yy[..., None]
    fill_array(c, np.broadcast_to(base, (H, W, 3)) / 255 * (0.55 + 0.9 * n[..., None]))
    for i in range(0, W, 60):
        c.drawLine(i, 0, i, H, P((120, 150, 255), 0.05, stroke=1.5))
    for i in range(0, H, 60):
        c.drawLine(0, i, W, i, P((120, 150, 255), 0.05, stroke=1.5))

    cols = [(255, 92, 92), (255, 190, 64), (92, 226, 160), (84, 176, 255), (206, 124, 255)]
    xs = [150 + i * 172 for i in range(5)]
    # tresse : la suite des positions de chaque solution, un échange à la fois
    order = [0, 1, 2, 3, 4]
    steps = [order[:]]
    for a in (1, 3, 0, 2, 1, 3, 2):
        order[a], order[a + 1] = order[a + 1], order[a]
        steps.append(order[:])
    y0, dy = 905, 98
    segs = []
    for s in range(len(steps) - 1):
        for k in range(5):
            segs.append((s, k, steps[s].index(k), steps[s + 1].index(k)))
    def strand(k, s0, s1, p):
        for s in range(s0, s1):
            i, j = steps[s].index(k), steps[s + 1].index(k)
            a, b = y0 + s * dy, y0 + (s + 1) * dy
            p.cubicTo(xs[i], a + dy * 0.55, xs[j], b - dy * 0.55, xs[j], b)
        return p

    def rope(p, k, glow=True):
        if glow:
            c.drawPath(p, P(cols[k], 0.55, stroke=26, blur=16, mode=skia.BlendMode.kPlus))
        c.drawPath(p, P(cols[k], 1, stroke=17))
        c.save()
        c.translate(-3.5, 0)
        c.drawPath(p, P((255, 255, 255), 0.42, stroke=3.5))
        c.restore()
    for k in range(5):
        p = skia.Path()
        p.moveTo(xs[steps[0].index(k)], y0 - 60)
        p.lineTo(xs[steps[0].index(k)], y0)
        rope(strand(k, 0, len(steps) - 1, p), k)
    for s, k, i, j in segs:                        # le fil qui part vers la droite passe devant
        if j > i:
            p = skia.Path()
            p.moveTo(xs[i], y0 + s * dy)
            strand(k, s, s + 1, p)
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(xs[i] + 50, 0, xs[j] - 50, H))
            c.drawPath(p, P((17, 18, 50), 1, stroke=31))
            rope(p, k, glow=False)
            c.restore()
    yb = y0 + (len(steps) - 1) * dy
    for ordr, y in ((steps[0], y0 - 78), (steps[-1], yb + 18)):
        for i, k in enumerate(ordr):
            c.drawCircle(xs[i], y, 66, P(cols[k], 0.55, blur=30, mode=skia.BlendMode.kPlus))
            c.drawCircle(xs[i], y, 45, P((255, 255, 255), 1, shader=radial(xs[i] - 14, y - 16, 70, [
                (0, (255, 255, 255), 1), (0.35, cols[k], 1), (1, tuple(int(v * 0.42) for v in cols[k]), 1)])))

    # l'équation
    f, fs = font("italic", 172), font("serif", 104)
    parts = [("x", f, 0), ("5", fs, -74), (" − ", f, 0), ("x", f, 0), (" − 1 = 0", font("serif", 172), 0)]
    tw = sum(q[1].measureText(q[0]) for q in parts)
    x = 495 - tw / 2
    for s, ff, dyy in parts:
        c.drawString(s, x, 420 + dyy, ff, P((130, 160, 255), 0.8, blur=22, mode=skia.BlendMode.kPlus))
        c.drawString(s, x, 420 + dyy, ff, P((255, 255, 255)))
        x += ff.measureText(s)
    text(c, "ELLE A CINQ SOLUTIONS.", 495, 575, fit("ELLE A CINQ SOLUTIONS.", "cond", 850, 112, 2), P((255, 255, 255)), "center", 2)
    text(c, "AUCUNE FORMULE NE LES DONNE.", 495, 682, fit("AUCUNE FORMULE NE LES DONNE.", "cond", 850, 112, 2), P((255, 190, 64)), "center", 2)


# ---------------------------------------------------------------- D. Tout ce gâchis
def soccer():
    """Icosaèdre tronqué : 60 sommets, autant que les permutations paires de 5 objets (groupe A5)."""
    phi = (1 + 5 ** 0.5) / 2
    ico = []
    for a in (-1, 1):
        for b in (-phi, phi):
            ico += [(0, a, b), (a, b, 0), (b, 0, a)]
    ico = np.array(ico, float)
    v = []
    for i in range(12):
        for j in range(12):
            if i != j and abs(np.linalg.norm(ico[i] - ico[j]) - 2) < 1e-6:
                v.append((2 * ico[i] + ico[j]) / 3)
    v = np.array(v)
    e = [(i, j) for i in range(60) for j in range(i) if abs(np.linalg.norm(v[i] - v[j]) - 2 / 3) < 1e-6]
    pent = []
    for i in range(12):
        idx = [q for q in range(60) if np.linalg.norm(v[q] - ico[i]) < 0.70]
        n = ico[i] / np.linalg.norm(ico[i])
        u = np.cross(n, (0.3, 0.5, 0.8))
        u /= np.linalg.norm(u)
        w = np.cross(n, u)
        idx.sort(key=lambda q: math.atan2(np.dot(v[q] - ico[i], w), np.dot(v[q] - ico[i], u)))
        pent.append((n, idx))
    assert len(v) == 60 and len(e) == 90 and all(len(p[1]) == 5 for p in pent)
    return v / np.linalg.norm(v[0]), e, pent


def direction_d(c):
    n = noise_image(31, (520, 120, 14, 4))
    paper = shade((233, 220, 192), n, 0.34)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    paper *= (1 - 0.22 * np.clip(np.hypot((xx - 540) / 760, (yy - 960) / 1240) - 0.62, 0, 1) ** 1.2)[..., None]
    fill_array(c, paper)
    ink = (30, 26, 44)

    # derniers mots de la lettre du 29 mai 1832 (recomposés, pas un fac-similé)
    y = 250
    for l in ("Il y aura, j'espère, des gens", "qui trouveront leur profit", "à déchiffrer"):
        text(c, l, 88, y, fit(l, "main", 850, 88), P(ink, 0.88))
        y += 112
    text(c, "tout ce gâchis.", 88, y + 56, font("main", 158), P(ink))
    u = skia.Path()
    u.moveTo(92, y + 92)
    u.cubicTo(330, y + 74, 560, y + 112, 850, y + 82)
    c.drawPath(u, P((188, 32, 26), 0.92, stroke=9))

    # le gribouillis se déroule de gauche à droite et devient une forme parfaite
    v, e, pent = soccer()
    ax, ay = math.radians(20), math.radians(-17)
    R = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]]) @ \
        np.array([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]])
    q = v @ R.T
    cx, cy, rad = 535, 1200, 385
    pts = np.stack([cx + q[:, 0] * rad, cy + q[:, 1] * rad], 1)
    rnd = random.Random(8)

    def order(x):                                  # 0 à gauche (chaos) -> 1 à droite (ordre)
        t = min(1, max(0, (x - 300) / 430))
        return t * t * (3 - 2 * t)

    def arc(i, j, m=9):                            # arête courbe, posée sur la sphère
        g = q[i][None] + (q[j] - q[i])[None] * np.linspace(0, 1, m)[:, None]
        return g / np.linalg.norm(g, axis=1, keepdims=True)

    ball = skia.Path()
    ball.addCircle(cx, cy, rad)
    c.save()
    c.clipPath(ball, doAntiAlias=True)
    for nrm, idx in pent:
        z = (R @ nrm)[2]
        if z < -0.25:
            continue
        o = order(pts[idx][:, 0].mean())
        p = skia.Path()
        ring = [arc(idx[m], idx[(m + 1) % 5]) for m in range(5)]
        p.addPoly([skia.Point(cx + g[0] * rad, cy + g[1] * rad) for r in ring for g in r], True)
        if min(q[idx][:, 2]) > -0.02 or o > 0.9:
            c.drawPath(p, P(ink, 0.93 * max(0, o - 0.12) / 0.88))
    c.restore()
    rim = P(ink, 1, stroke=7.5)
    rim.setShader(linear((cx - 60, 0), (cx + 190, 0), [(0, ink, 0), (1, ink, 0.95)]))
    c.drawCircle(cx, cy, rad, rim)
    for i, j in e:
        z = (q[i, 2] + q[j, 2]) / 2
        a, b = pts[i], pts[j]
        o = order((a[0] + b[0]) / 2)
        if o > 0.8:
            g = [t for t in arc(i, j, 17) if t[2] > 0]
            if len(g) > 1:
                p = skia.Path()
                p.addPoly([skia.Point(cx + t[0] * rad, cy + t[1] * rad) for t in g], False)
                c.drawPath(p, P(ink, 0.92, stroke=6.5))
            continue
        if z < -0.03:
            continue
        for rep in range(1 if o > 0.8 else 4 if o < 0.3 else 2):
            amp = (1 - o) * 78
            p = skia.Path()
            off = lambda: rnd.uniform(-amp, amp)
            p.moveTo(a[0] + off() * 0.5, a[1] + off() * 0.5)
            p.cubicTo(a[0] + (b[0] - a[0]) / 3 + off() * 1.6, a[1] + (b[1] - a[1]) / 3 + off() * 1.6,
                      a[0] + (b[0] - a[0]) * 2 / 3 + off() * 1.6, a[1] + (b[1] - a[1]) * 2 / 3 + off() * 1.6,
                      b[0] + off() * 0.5, b[1] + off() * 0.5)
            c.drawPath(p, P(ink, 0.90 if o > 0.6 else 0.72, stroke=6.5 if o > 0.8 else rnd.uniform(3, 6)))
    # boucles d'encre et taches à gauche
    for s in range(7):
        p = skia.Path()
        x, yy0 = rnd.uniform(130, 330), rnd.uniform(960, 1440)
        p.moveTo(x, yy0)
        for _ in range(7):
            nx = min(470, max(90, x + rnd.uniform(-120, 130)))
            ny = min(1520, max(880, yy0 + rnd.uniform(-150, 150)))
            p.cubicTo(x + rnd.uniform(-150, 150), yy0 + rnd.uniform(-170, 170), nx + rnd.uniform(-150, 150), ny + rnd.uniform(-170, 170), nx, ny)
            x, yy0 = nx, ny
        c.drawPath(p, P(ink, 0.62, stroke=rnd.uniform(2.5, 5)))
    for _ in range(26):
        x, yb = rnd.gauss(215, 85), rnd.gauss(1210, 210)
        c.drawCircle(max(60, x), yb, abs(rnd.gauss(0, 9)) + 2, P(ink, 0.85))


NAMES = {"A": direction_a, "B": direction_b, "C": direction_c, "D": direction_d}


def main():
    OUT.mkdir(exist_ok=True)
    for k in sys.argv[1:] or "ABCD":
        s = skia.Surface(W, H)
        NAMES[k](s.getCanvas())
        finish(s, seed=ord(k), grain=0.028 if k == "D" else 0.045, vignette=0.30 if k == "D" else 0.55).save(
            str(OUT / f"direction_{k}.png"), skia.kPNG)
        print("ecrit", OUT / f"direction_{k}.png")


if __name__ == "__main__":
    main()
