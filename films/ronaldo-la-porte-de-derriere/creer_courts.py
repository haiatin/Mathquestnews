#!/usr/bin/env python3
"""Les trois formats verticaux (1080x1920) de Ronaldo, avec leur propre voix (decouper_courts.py), les maquettes animées et les vraies photos.
  creer_courts.py son 1         voix + musique + ambiances -> courts/1/audio/mix.m4a
  creer_courts.py planche 1     -> out/planche_1.jpg       creer_courts.py image 1 -> out/court_1.mp4"""
import json, pathlib, subprocess, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; MESSI = HERE.parent / "messi-le-doigt-vers-le-ciel"; S = HERE.parents[1] / ".claude/skills/cinematic-film/scripts"; sys.path.insert(0, str(S))
SR, FPS, W, H = 48000, 30, 1080, 1920
# plans : (phrase, mot de départ, genre, nom, (cx, cy, hauteur) début -> fin, (gros texte, son mot[, hauteur du texte dans l'image]))      genres : v = animé, s = maquette, p = vraie photo
C = {
    1: dict(titre=("IL ATTENDAIT DERRIÈRE", "UN McDONALD'S POUR MANGER"), plans=[
        (101, None, "s", "porte", (.5, .62, .62), (.5, .6, .8), None), (101, "des enfants", "v", "frappe", (.48, .6, .74), (.48, .58, .62), ("LISBONNE", "Lisbonne")), (102, None, "s", "poing", (.45, .5, .95), (.45, .5, .78), ("« DES HAMBURGERS ? »", "des hamburgers", 1000)),
        (103, None, "s", "timide", (.6, .5, 1), (.7, .46, .74), ("12 ANS", "douze")), (103, "Il vient", "s", "hublot", (.58, .5, 1), (.62, .46, .78), None), (103, "et il n'a", "s", "poches", (.5, .5, 1), (.5, .48, .84), None),
        (104, None, "v", "ouvre", (.49, .55, .9), (.5, .55, .74), None), (104, "Il y a", "s", "ouverte", (.48, .5, .84), (.48, .48, .64), ("EDNA", "Edna")), (104, "Elles donnent", "s", "paquet", (.46, .5, 1), (.5, .48, .78), None), (105, None, "s", "eteinte", (.5, .5, 1), (.49, .5, .72), None),
        (106, None, "p", "langue08", (.52, .5, .74), (.52, .46, .6), ("CRISTIANO RONALDO", "Cristiano", 1060)), (107, None, "s", "ecran", (.5, .5, 1), (.42, .5, .84), ("2019", "deux mille", 1000)), (107, "Je veux les retrouver", "s", "table", (.48, .55, .9), (.47, .55, .74), ("« LES INVITER À DÎNER »", "inviter", 1000)),
        (108, None, "s", "radio", (.48, .52, .95), (.52, .52, .82), None), (108, "Son propre", "s", "radio", (.78, .52, .8), (.8, .5, .66), None), (109, None, "s", "hall", (.5, .55, 1), (.49, .55, .76), ("2025", "deux mille", 1010)), (109, "Elle y", "s", "barriere", (.45, .55, .62), (.44, .55, .52), None),
        (110, None, "s", "barriere", (.48, .57, .6), (.48, .57, .5), None), (110, "À chaque fois, on", "s", "barriere", (.49, .56, .6), (.49, .54, 1), None), (111, None, "s", "hall", (.47, .55, .62), (.47, .53, .52), None), (111, "Et il la", "v", "etreinte", (.5, .55, 1), (.48, .46, .66), None),
        (112, None, "s", "timide", (.68, .48, .92), (.7, .46, .8), ("AVANT", "Avant")), (112, "Des années", "s", "barriere", (.45, .57, .7), (.44, .56, .56), ("MAINTENANT", "c'était elle")), (112, "Et vous", "v", "seuil", (.49, .5, 1), (.49, .52, .84), ("QUI VOUS A OUVERT ?", "ouvert", 1060)), (112, "Le film", "s", "facade", (.5, .5, 1), (.5, .58, .9), ("LE FILM COMPLET", "film"))]),
    2: dict(titre=("SON PÈRE N'A JAMAIS VU", "CE QU'IL EST DEVENU"), plans=[
        (201, None, "s", "touche", (.652, .5, .46), (.65, .5, .62), None), (201, "Et son fils", "s", "touche", (.68, .6, .9), (.68, .6, 1), None), (201, "l'un des", "p", "portugal11", (.5, .44, .95), (.5, .4, .72), ("SON FILS", "l'un", 1060)), (202, None, "s", "chambre", (.5, .5, 1), (.5, .5, .84), ("MADÈRE", "Madère")), (202, "Cristiano", "s", "chaussures", (.5, .5, 1), (.5, .56, .78), ("7 ANS", "sept ans")),
        (203, None, "s", "touche", (.72, .72, .55), (.66, .48, .5), None), (203, "À chaque", "s", "touche", (.652, .48, .42), (.652, .47, .34), None), (204, None, "s", "metiers", (.76, .55, .95), (.75, .56, .8), None), (204, "Il s'occupe", "s", "materiel", (.5, .5, 1), (.47, .48, .8), None), (204, "Mais il a", "s", "vide", (.53, .6, .8), (.53, .74, .5), ("ANGOLA", "Angola")),
        (205, None, "v", "camera", (.52, .55, 1), (.5, .56, .78), ("2004", "deux mille")), (205, "Il dit", "v", "camera:60", (.48, .57, .6), (.475, .56, .5), ("FIER DE SON FILS", "fier", 1060)), (206, None, "s", "vide", (.53, .78, .5), (.53, .7, .74), ("52 ANS", "cinquante")),
        (207, None, "s", "chaises", (.55, .5, 1), (.57, .52, .8), ("MOSCOU", "Moscou")), (207, "Demain", "s", "chaises", (.62, .52, .7), (.62, .52, .6), ("« DEMAIN, JE JOUE »", "Demain", 1000)), (207, "Et il joue", "s", "maillot", (.5, .5, .9), (.49, .5, .66), None), (208, None, "p", "ballonor14", (.49, .4, .8), (.49, .36, .62), ("5 BALLONS D'OR", "cinq", 1000)), (208, "Son père", "s", "vide", (.53, .6, .9), (.53, .72, .6), None),
        (209, None, "s", "ecran", (.48, .5, 1), (.44, .5, .86), ("2019", "deux mille")), (209, "Il ne", "s", "ecran", (.66, .4, .6), (.66, .38, .5), None), (210, None, "v", "camera:90", (.5, .56, .7), (.48, .56, .5), None), (210, "Et il fond", "s", "ecran", (.4, .48, .66), (.395, .44, .46), None),
        (211, None, "v", "gradins", (.49, .52, 1), (.48, .54, .74), ("« JE SUIS FIER DE TOI »", "fier", 1000)), (211, "Le film", "s", "facade", (.5, .5, 1), (.5, .58, .9), ("LE FILM COMPLET", "film"))]),
    3: dict(titre=("LE PAPILLON QUI S'EST POSÉ", "SUR SES LARMES"), plans=[
        (301, None, "v", "papillon", (.5, .5, 1), (.53, .42, .66), None), (301, "Et un pap", "v", "papillon:75", (.545, .36, .5), (.54, .34, .38), None), (302, None, "s", "papillons", (.5, .3, .62), (.5, .42, 1), None), (303, None, "s", "papillons", (.5, .6, .9), (.5, .58, .74), ("10 JUILLET 2016", "Dix juillet")), (303, "Cristiano", "p", "portugal11", (.5, .42, 1), (.5, .4, .8), ("12 ANS D'ATTENTE", "douze", 1040)),
        (304, None, "s", "pleurs", (.52, .5, 1), (.51, .55, .72), ("2004", "deux mille")), (304, "Il avait dix", "s", "pleurs", (.51, .56, .62), (.51, .56, .48), ("19 ANS", "dix-neuf")), (305, None, "s", "papillons", (.5, .64, .7), (.5, .64, .5), ("MINUTE 8", "huitième")), (305, "un choc", "v", "papillon:10", (.4, .69, .6), (.4, .69, .46), None),
        (306, None, "v", "civiere", (.48, .52, 1), (.49, .56, .76), ("MINUTE 25", "Vingt")), (307, None, "s", "main", (.52, .5, .95), (.53, .48, .8), None), (307, "Il s'appelle", "s", "main", (.56, .46, .7), (.575, .42, .52), ("EDER", "Édère")), (308, None, "s", "main", (.52, .44, .6), (.54, .42, .5), ("IL VA MARQUER", "marquer", 1000)),
        (309, None, "s", "papillons", (.5, .66, .62), (.5, .62, .8), ("0 – 0", "Zéro")), (310, None, "s", "papillons", (.33, .62, .6), (.31, .6, .44), ("MINUTE 109", "Cent")), (310, "But", "s", "coupe", (.5, .55, 1), (.5, .5, .84), ("BUT !", "But")), (311, None, "s", "coupe", (.5, .5, .8), (.5, .36, .6), ("CHAMPIONS", "premier")), (311, "Et Ronaldo", "s", "coupe", (.5, .4, .55), (.5, .42, .46), None),
        (312, None, "v", "civiere:40", (.5, .55, .85), (.5, .56, .7), ("25 MINUTES", "vingt-cinq")), (312, "À qui", "s", "main", (.52, .46, .8), (.53, .44, .64), ("« TU VAS Y ARRIVER »", "Tu vas", 1000)), (312, "Le film", "s", "facade", (.5, .5, 1), (.5, .58, .9), ("LE FILM COMPLET", "film"))]),
}


def appel(n, i):
    """Les deux derniers plans, les mêmes dans toutes les verticales : le bouton « Abonnez-vous », puis la question à écrire en commentaire (i = la phrase d'appel)."""
    return [(i, None, "s", "facade", (.5, .58, .9), (.5, .6, .74), ("@ABONNEZ-VOUS", "Abonnez", 620)),
            (i, "Et dites", "v", "seuil", (.49, .5, 1), (.49, .5, .9), [("QUEL SPORTIF ?", "quel sportif", 905), ("QUELLE SPORTIVE ?", "quelle", 1065), ("_ÉCRIVEZ SON NOM EN COMMENTAIRE", "pour le", 165)])]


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
