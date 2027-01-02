#!/usr/bin/env python3
"""Les trois formats verticaux (1080x1920) de Djokovic, avec leur propre voix (decouper_courts.py), les maquettes animées et les vraies photos.
  creer_courts.py son 1         voix + musique + ambiances -> courts/1/audio/mix.m4a
  creer_courts.py planche 1     -> out/planche_1.jpg       creer_courts.py image 1 -> out/court_1.mp4"""
import json, pathlib, subprocess, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; MESSI = HERE.parent / "messi-le-doigt-vers-le-ciel"; S = HERE.parents[1] / ".claude/skills/cinematic-film/scripts"; sys.path.insert(0, str(S))
SR, FPS, W, H = 48000, 30, 1080, 1920
# plans : (phrase, mot de départ, genre, nom, (cx, cy, hauteur) début -> fin, (gros texte, son mot[, hauteur du texte dans l'image]))      genres : v = animé, s = maquette, p = vraie photo
C = {
    1: dict(titre=("IL JOUAIT LÀ OÙ", "LES BOMBES TOMBAIENT"), plans=[
        (101, None, "s", "bombe", (.5, .56, .9), (.5, .6, .66), None), (101, "Et ce matin", "v", "entree", (.5, .55, 1), (.5, .62, .74), ("11 ANS", "onze")),
        (102, None, "s", "immeuble", (.5, .5, 1), (.46, .42, .62), ("BELGRADE, 1999", "Belgrade")), (103, None, "s", "rue", (.5, .62, .85), (.5, .74, .5), None), (103, "Le jour", "s", "mur", (.47, .5, 1), (.47, .55, .84), ("5 H PAR JOUR", "cinq")),
        (104, None, "s", "carte", (.44, .5, 1), (.52, .5, .85), None), (104, "Et elle choisit", "s", "carte", (.62, .55, .6), (.63, .55, .42), None), (105, None, "s", "carte", (.55, .5, .62), (.6, .53, .46), ("PAS AUJOURD'HUI ?", "aujourd", 1000)),
        (106, None, "s", "chaise", (.42, .55, .9), (.4, .58, .68), None), (107, None, "v", "gateau_fete", (.5, .5, 1), (.5, .52, .86), None), (107, "Un raid", "v", "gateau_noir", (.5, .52, .86), (.5, .52, .74), ("12 ANS", "douze")),
        (108, None, "s", "depart", (.52, .52, 1), (.53, .58, .7), ("SEUL", "seul")), (109, None, "s", "coupe_or", (.5, .45, .95), (.5, .42, .75), ("20 ANS", "vingt")), (110, None, "p", "podium23", (.42, .52, .62), (.42, .5, .5), ("24", "vingt-quatre", 1010)),
        (111, None, "p", "or_paris", (.57, .42, .95), (.57, .38, .78), ("NOVAK DJOKOVIC", "Novak", 1060)), (112, None, "s", "mur", (.47, .5, 1), (.47, .52, .9), None), (112, "En deux", "s", "troue", (.5, .5, 1), (.5, .48, .74), ("2016", "deux mille")),
        (112, "Son histoire", "s", "deux", (.5, .55, 1), (.5, .58, .88), ("LE FILM COMPLET", "film"))]),
    2: dict(titre=("LE SAC D'UN ENFANT DE 6 ANS", "A TOUT CHANGÉ"), plans=[
        (201, None, "s", "objets", (.74, .5, .95), (.74, .5, .74), None), (201, "Et il va", "s", "sac", (.42, .55, .82), (.44, .52, .6), None), (202, None, "v", "grillage", (.5, .55, 1), (.5, .6, .74), ("1993", "mille")),
        (203, None, "s", "jelena", (.52, .5, .95), (.5, .5, .72), None), (203, "Le lendemain", "s", "sac", (.47, .55, .9), (.45, .56, .66), None),
        (204, None, "s", "objets", (.42, .4, .86), (.42, .38, .78), None), (204, "une banane", "s", "objets", (.36, .64, .66), (.38, .62, .58), None), (204, "un bandeau", "s", "objets", (.54, .58, .5), (.55, .58, .42), None),
        (205, None, "s", "sac", (.5, .5, 1), (.47, .5, .8), None), (205, "C'est moi", "s", "sac", (.49, .42, .62), (.49, .4, .48), ("« PAS MA MÈRE »", "pas ma", 1000)), (206, None, "s", "famille", (.45, .55, 1), (.55, .58, .74), ("« UN ENFANT EN OR »", "enfant")),
        (207, None, "s", "lecon", (.5, .5, 1), (.47, .42, .74), ("JELENA GENČIĆ", "Yéléna", 1040)), (207, "Même pendant", "s", "carte", (.46, .5, 1), (.54, .5, .8), None), (208, None, "v", "appel", (.45, .5, 1), (.42, .46, .74), ("2013", "deux mille", 1000)),
        (209, None, "s", "couloir", (.5, .5, 1), (.5, .5, .72), None), (209, "Yéléna est", "s", "lampe", (.58, .52, .95), (.58, .54, .8), None), (210, None, "s", "vestiaire", (.52, .5, .95), (.52, .5, .75), None), (210, "Mais trois", "s", "coeur", (.5, .5, .95), (.5, .5, .66), ("2016", "trois")),
        (210, "Et en deux", "v", "or", (.5, .55, 1), (.52, .6, .68), ("OR OLYMPIQUE", "l'or")), (211, None, "s", "lecon", (.47, .45, .85), (.47, .42, .66), ("QUI A CRU EN VOUS ?", "cru", 1040))]),
    3: dict(titre=("ILS CRIENT « ROGER ».", "IL ENTEND « NOVAK »."), plans=[
        (301, None, "s", "stade", (.5, .5, 1), (.5, .55, .8), None), (301, "Et son", "s", "stade", (.54, .45, .55), (.545, .45, .4), ("2 BALLES DE MATCH", "deux balles")), (302, None, "s", "stade", (.4, .3, .6), (.55, .4, .5), ("2019", "deux mille")),
        (302, "De l'autre", "p", "newyork23", (.56, .56, .56), (.6, .565, .48), ("NOVAK DJOKOVIC", "Novak", 190)), (303, None, "s", "stade", (.2, .42, .55), (.22, .4, .42), ("ROGER ! ROGER !", "Rodgeur")), (304, None, "s", "stade", (.42, .7, .56), (.42, .72, .42), ("NOVAK !", "j'entends")),
        (305, None, "s", "bombe", (.5, .58, .9), (.5, .6, .72), None), (305, "Lui, à", "v", "entree", (.5, .55, 1), (.5, .62, .76), ("11 ANS", "onze")), (306, None, "s", "billet", (.5, .5, 1), (.5, .5, .62), ("10 MARKS", "dix marks")), (307, None, "s", "coupe", (.5, .48, 1), (.5, .44, .74), None),
        (308, None, "s", "stade", (.54, .45, .5), (.545, .46, .4), ("SAUVÉE", "Sauvée")), (309, None, "s", "stade", (.42, .7, .5), (.42, .72, .4), ("SAUVÉE", "Sauvée")), (310, None, "s", "herbe", (.52, .55, 1), (.52, .55, .74), ("4 H 57", "quatre")), (311, None, "s", "coupe_or", (.5, .46, .95), (.5, .43, .72), None),
        (312, None, "v", "miroir", (.4, .5, 1), (.42, .47, .84), ("VOTRE PRÉNOM", "votre prénom", 1040)), (312, "Le film", "s", "deux", (.5, .55, 1), (.5, .58, .88), ("LE FILM COMPLET", "film"))]),
}


def appel(n, i):
    """Les deux derniers plans, les mêmes dans toutes les verticales : le bouton « Abonnez-vous », puis la question à écrire en commentaire (i = la phrase d'appel)."""
    return [(i, None, "s", "deux", (.5, .58, .88), (.5, .6, .76), ("@ABONNEZ-VOUS", "Abonnez", 215)),
            (i, "Et dites", "v", "frappe", (.48, .52, .9), (.5, .55, 1), [("QUEL SPORTIF ?", "quel sportif", 215), ("QUELLE SPORTIVE ?", "quelle", 375), ("_ÉCRIVEZ SON NOM EN COMMENTAIRE", "pour le", 1055)])]


def temps(n):
    """Moments de chaque phrase dans le format court."""
    d = json.loads((HERE / f"courts/{n}/audio/timing.json").read_text()); return d, {s["id"]: s for s in d["segments"]}


def mot(seg, m):
    from engine import spoken_time
    i = seg["vo"].index(m); L = lambda s: sum(c.isalpha() for c in s); return spoken_time(seg, L(seg["vo"][:i]) / max(1, L(seg["vo"])))


def son(n):
    """Mêmes sons et même musique que le film (outils de sons/placer.py), posés sur cette voix."""
    from scipy.io import wavfile
    import son_courts
    D = HERE / f"courts/{n}"; d, Q = temps(n); fin = d["total_duration"]; wavfile.write(D / "audio/fond.wav", SR, son_courts.fond(n, Q, fin, mot))
    subprocess.run([sys.executable, str(S / "mix_soundtrack.py"), "--project", str(D), "--voice", "audio/narration.m4a", "--sfx", "audio/rien.wav", "--music", "audio/fond.wav", "--music-db", "-3", "--duck-ratio", "3", "--duck-threshold", "0.04", "--music-eq-dip", "4", "--fade-in", "0.01", "--fade-out", "0.7", "--lufs", "-14", "--out", "audio/mix.m4a"], check=True); print(n, "durée", round(fin, 2))


def image(n, planche=False, debut=None, plan=0):
    import skia
    from PIL import Image, ImageFilter
    from captions import Captions
    d, Q = temps(n); c = C[n]; fin = d["total_duration"]; F = int(fin * FPS); Y0, HF = 345, 1215
    police = skia.Typeface.MakeFromFile(str(HERE / "fonts/cond.ttf")); cap = Captions("highlighter", W, H, d, str(HERE / "fonts") if (HERE / "fonts").exists() else None); P = []
    for (i, m, g, nom, z0, z1, gros) in c["plans"] + appel(n, max(Q)):
        L = gros if isinstance(gros, list) else [gros] if gros else []; suite = bool(P) and P[-1]["nom"] == nom and P[-1]["z1"] == z0      # même image, même cadrage : pas d'éclair
        P.append(dict(t=0 if not P else (mot(Q[i], m) if m else Q[i]["start"]) - .1, g=g, nom=nom, z0=z0, z1=z1, suite=suite, gros=[(x[0], mot(Q[i], x[1]) - .05, x[2] if len(x) > 2 else 235) for x in L]))
    for a, b in zip(P, P[1:] + [dict(t=fin)]): a["fin"] = b["t"]
    cache = {}

    def source(p, t):
        g, nom = p["g"], p["nom"]
        if g == "v":
            s, _, k0 = nom.partition(":"); D = HERE / f"assets/prep/video/{s}"; L = cache.setdefault(s, sorted(D.glob("*.jpg"))); k = int(k0 or 0) + int((t - p["t"]) * FPS)
            return skia.Image.open(str(L[min(max(k, 0), len(L) - 1)])), f"{s}{k0}{max(0, k) // 6}"
        if nom not in cache: cache[nom] = skia.Image.open(str(HERE / (f"assets/photos/reelles/{nom}.jpg" if g == "p" else f"assets/photos/{nom}.jpg")))
        return cache[nom], nom
    fonds = {}

    def fond(im, cle, p):
        if cle not in fonds:
            if len(fonds) > 8: fonds.clear()
            k = p["z1"]; w, h = im.width(), im.height(); a = skia.Surface(27, 48); a.getCanvas().drawImageRect(im, skia.Rect.MakeXYWH(max(0, min(w - h * .5625, k[0] * w - h * .28)), 0, min(w, h * .5625), h), skia.Rect.MakeWH(27, 48), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); q = Image.fromarray(a.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)).convert("RGB").filter(ImageFilter.GaussianBlur(2.2)).resize((270, 480), Image.BICUBIC).convert("RGBA")
            fonds[cle] = skia.Image.fromarray(np.array(q), colorType=skia.ColorType.kRGBA_8888_ColorType)
        return fonds[cle]

    def texte(cv, s, x, y, taille, coul, a=1.0, large=W - 90, ombre=True):
        f = skia.Font(police, taille); w = f.measureText(s)
        if w > large: f = skia.Font(police, taille * large / w); w = large
        if ombre: q = skia.Paint(Color4f=skia.Color4f(0, 0, 0, .85 * a), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)); cv.drawString(s, x - w / 2 + 3, y + 6, f, q)
        cv.drawString(s, x - w / 2, y, f, skia.Paint(Color4f=skia.Color4f(*coul, a), AntiAlias=True))
    OR, BL = (1, .79, .25), (.97, .95, .9); surf = skia.Surface(W, H); lisse = skia.SamplingOptions(skia.CubicResampler.Mitchell())

    def bouton(cv, s, d, a):
        """Le bouton jaune : il s'enfonce une seconde après son arrivée, comme si on appuyait."""
        f = skia.Font(police, 128); w = f.measureText(s); k = 1 - .08 * np.exp(-((d - 1.0) / .09) ** 2) + .012 * np.sin(d * 4.4); cv.scale(k, k); r = skia.Rect.MakeXYWH(-w / 2 - 74, -106, w + 148, 212)
        cv.drawRoundRect(r.makeOffset(0, 14), 58, 58, skia.Paint(Color4f=skia.Color4f(0, 0, 0, .6 * a), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))); cv.drawRoundRect(r, 58, 58, skia.Paint(Color4f=skia.Color4f(*OR, a), AntiAlias=True)); cv.drawString(s, -w / 2, 46, f, skia.Paint(Color4f=skia.Color4f(.08, .07, .05, a), AntiAlias=True))
        if .95 < d < 1.55: u = (d - .95) / .6; cv.drawRoundRect(r.makeOutset(60 * u, 60 * u), 58 + 60 * u, 58 + 60 * u, skia.Paint(Color4f=skia.Color4f(*OR, .8 * (1 - u)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7))

    def dessine(t):
        p = [q for q in P if q["t"] <= t + 1e-6][-1]; u = (t - p["t"]) / max(.1, p["fin"] - p["t"]); e = u * u * (3 - 2 * u); z = [a + (b - a) * e for a, b in zip(p["z0"], p["z1"])]; im, cle = source(p, t); w, h = im.width(), im.height(); cv = surf.getCanvas(); cv.clear(skia.ColorBLACK)
        cv.drawImageRect(fond(im, cle, p), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear)); cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color4f=skia.Color4f(.02, .02, .03, .62)))
        choc = max(0, 1 - (t - p["t"]) / .28) if p["t"] > 0 and not p["suite"] else 0; r = z[2] * (1 - .13 * choc ** 2); ch = h * r; cw = ch * W / HF
        if cw > w: cw = w * (1 - .13 * choc ** 2); ch = cw * HF / W
        x = min(max(z[0] * w - cw / 2, 0), w - cw); y = min(max(z[1] * h - ch / 2, 0), h - ch); D = skia.Rect.MakeXYWH(0, Y0, W, HF); cv.save(); cv.clipRect(D); cv.drawImageRect(im, skia.Rect.MakeXYWH(x, y, cw, ch), D, lisse)
        q = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, Y0 + HF - 430), skia.Point(0, Y0 + HF)], [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 190)])); cv.drawRect(D, q)
        if choc: cv.drawRect(D, skia.Paint(Color4f=skia.Color4f(1, .97, .9, .32 * choc ** 2)))
        for L, tm, haut in p["gros"]:
            if t < tm: continue
            k = min(1, (t - tm) / .16); s = 1 + .35 * (1 - k) ** 2; 
            if len(p["gros"]) > 1: cv.drawRect(skia.Rect.MakeXYWH(0, Y0 + haut - (150 if L[0] != "_" else 105), W, 185 if L[0] != "_" else 150), skia.Paint(Color4f=skia.Color4f(.03, .03, .04, .55 * k)))      # un bandeau sombre, pour lire sur n'importe quelle image
            cv.save(); cv.translate(W / 2, Y0 + haut); cv.scale(s, s)
            if L[0] == "@": bouton(cv, L[1:], t - tm, k)
            else: texte(cv, L.lstrip("_"), 0, 0, 250 if len(L) < 7 else 165, BL if L[0] == "_" else OR, k, W - 120)
            cv.restore()
        cv.restore(); cv.drawRect(skia.Rect.MakeXYWH(0, Y0 + HF, W * t / fin, 9), skia.Paint(Color4f=skia.Color4f(*OR, 1))); cv.drawRect(skia.Rect.MakeXYWH(0, Y0 - 5, W, 5), skia.Paint(Color4f=skia.Color4f(*OR, 1)))
        k = 1 + .06 * max(0, 1 - t / .35); cv.save(); cv.translate(W / 2, 250); cv.scale(k, k); texte(cv, c["titre"][0], 0, -62, 108, BL, 1, W - 100); texte(cv, c["titre"][1], 0, 52, 112, OR, 1, W - 100); cv.restore(); a = surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)[..., :3].astype(np.float32); s = cap.layer(t)
        if s is not None: a = a * (1 - s[..., 3:4] / 255.0) + s[..., :3]
        return np.clip(a, 0, 255).astype(np.uint8)
    (HERE / "out").mkdir(exist_ok=True)
    if planche:
        T = [min(fin - .05, (p["t"] + p["fin"]) / 2 + .2) for p in P] + [0.02, fin - .6]; G = Image.new("RGB", (7 * 274, -(-len(T) // 7) * 486))
        for k, t in enumerate(sorted(T)): G.paste(Image.fromarray(dessine(t)).resize((270, 480)), (k % 7 * 274, k // 7 * 486))
        G.save(HERE / f"out/planche_{n}.jpg", quality=88); return print("planche", n, f"{fin:.1f} s")
    if debut:                                        # ne refait qu'un plan, rangé sous le numéro de sa première image
        A, K = int(np.ceil(P[plan]["t"] * FPS)), int(np.ceil(P[plan]["fin"] * FPS)); pathlib.Path(debut).mkdir(parents=True, exist_ok=True)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p", f"{debut}/{A:05d}.mp4"], stdin=subprocess.PIPE)
        for k in range(A, K): ff.stdin.write(dessine(k / FPS).tobytes())
        ff.stdin.close(); ff.wait()
        return print(A, K)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(HERE / f"courts/{n}/audio/mix.m4a"), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(HERE / f"out/court_{n}.mp4")], stdin=subprocess.PIPE)
    for k in range(F): ff.stdin.write(dessine(k / FPS).tobytes())
    ff.stdin.close(); ff.wait(); print("court", n, F, "images")


if __name__ == "__main__":
    a = sys.argv[1]; son(int(sys.argv[2])) if a == "son" else image(int(sys.argv[2]), a == "planche", sys.argv[3] if len(sys.argv) > 3 else None, int(sys.argv[4]) if len(sys.argv) > 4 else 0)
