#!/usr/bin/env python3
"""Trois formats verticaux (1080x1920) d'accroche, avec les voix, maquettes animées et photos du film.
  creer_courts.py voix          enregistre les deux phrases en plus (même voix)
  creer_courts.py son 1         voix montée + musique + ambiances -> courts/1/audio/
  creer_courts.py image 1       -> out/court_1.mp4       creer_courts.py planche 1 -> out/planche_1.jpg"""
import json, pathlib, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; S = HERE.parents[1] / ".claude/skills/cinematic-film/scripts"; sys.path.insert(0, str(S))
SR, FPS, W, H = 48000, 30, 1080, 1920
CREDITS_A_L_IMAGE = False      # auteurs et licences : dans la description (publication.md)
PLUS = {201: "Messi a perdu quatre finales avec l'Argentine. Et il a tout arrêté.", 202: "Toute l'histoire est dans le film complet, sur la chaîne."}
TIM = {s["id"]: s for s in json.loads((HERE / "audio/timing.json").read_text())["segments"]}
C = {   # titre, phrases, silence avant certaines phrases, plans (phrase, mot de départ, genre, nom, (cx, cy, hauteur) début -> fin, gros texte, son mot)
    1: dict(titre=("À QUI PARLE-T-IL", "AVANT LE PENALTY ?"), ids=[101, 102, 103, 49, 4, 50, 2, 70, 202], avant={50: .7, 103: .4, 202: .55}, plans=[
        (101, None, "v", "tireur_lent", (.46, .5, 1), (.44, .52, .9), None), (102, None, "v", "ciel_lent", (.5, .5, .95), (.5, .45, .72), None), (103, None, "p", "geste", (.45, .36, .8), (.47, .35, .68), None),
        (49, None, "v", "ciel", (.5, .45, .7), (.5, .42, .6), ("« ... MAMIE »", "mamie")), (4, None, "v", "mamie", (.5, .55, .9), (.5, .55, .74), ("CELIA", "Celia")),
        (50, None, "v", "tireur:36", (.46, .5, .95), (.48, .5, .85), None), (50, "L'Argentine", "v", "coupe", (.5, .5, 1), (.5, .48, .86), ("CHAMPIONNE", "championne")),
        (2, None, "p", "egypte", (.5, .27, .7), (.5, .25, .6), None), (2, "il lève", "p", "geste", (.44, .38, .9), (.47, .35, .68), None), (70, None, "p", "portrait", (.5, .24, .6), (.5, .2, .4), None), (202, None, "v", "deux", (.5, .5, 1), (.5, .5, .9), ("LE FILM COMPLET", "film"))]),
    2: dict(titre=("DEUX MOTS DE SA GRAND-MÈRE", "ONT TOUT CHANGÉ"), ids=[5, 104, 9, 10, 11, 12, 13, 14, 15, 2, 202], avant={15: .5, 2: .9, 202: .55}, plans=[
        (5, None, "p", "portrait", (.5, .26, .64), (.5, .22, .46), None), (104, None, "s", "terrain", (.46, .5, .9), (.45, .5, .72), ("2 MOTS", "deux mots")), (9, None, "v", "mamie", (.5, .52, 1), (.5, .56, .74), ("4 ANS", "quatre ans")),
        (10, None, "s", "terrain", (.5, .5, 1), (.45, .5, .7), ("« METS-LE »", "Mets")), (11, None, "s", "terrain", (.62, .48, .75), (.62, .46, .6), ("« TROP PETIT »", "trop petit")), (12, None, "s", "terrain", (.5, .62, .62), (.53, .66, .45), None),
        (13, None, "s", "terrain", (.3, .5, .6), (.3, .5, .56), ("1", "joueur")), (13, "Puis deux", "s", "terrain", (.55, .5, .55), (.55, .5, .5), ("2", "deux")), (13, "Puis trois", "s", "terrain", (.72, .5, .5), (.72, .5, .45), ("3", "trois")),
        (14, None, "s", "terrain", (.62, .45, .6), (.62, .42, .45), None), (15, None, "v", "banc", (.56, .55, .95), (.57, .58, .66), ("1998", "quatre-vingt-dix-huit")), (2, None, "p", "egypte", (.5, .27, .7), (.5, .25, .6), None), (2, "il lève", "p", "geste", (.44, .38, .9), (.47, .35, .68), None),
        (202, None, "v", "deux", (.5, .5, 1), (.5, .5, .9), ("LE FILM COMPLET", "film"))]),
    3: dict(titre=("4 FINALES PERDUES.", "IL A TOUT ARRÊTÉ."), ids=[201, 31, 33, 34, 35, 36, 37, 38, 50, 202], avant={35: .6, 36: .7, 50: .6, 202: .55}, plans=[
        (201, None, "p", "larmes", (.42, .45, 1), (.4, .42, .8), ("2007 · 2014 · 2015 · 2016", "quatre")),
        (31, None, "p", "finale14", (.6, .42, .84), (.6, .42, .7), ("2014", "quatorze")), (33, None, "s", "penalty", (.5, .55, .8), (.5, .6, .6), ("2015", "quinze")), (34, None, "s", "penalty", (.5, .6, .62), (.5, .68, .4), ("2016", "seize")),
        (35, None, "p", "larmes", (.4, .35, .6), (.4, .32, .48), None), (36, None, "p", "retour", (.66, .5, .95), (.7, .48, .75), None), (37, None, "s", "genoux", (.5, .5, 1), (.5, .55, .86), ("2021", "vingt et un")), (38, None, "s", "genoux", (.5, .58, .8), (.5, .62, .56), ("ENFIN", "enfin")),
        (50, None, "v", "tireur:36", (.46, .5, .95), (.48, .5, .85), ("2022", "Montiel")), (50, "L'Argentine", "v", "coupe", (.5, .5, 1), (.5, .48, .86), ("CHAMPIONNE", "championne")), (202, None, "v", "deux", (.5, .5, 1), (.5, .5, .9), ("LE FILM COMPLET", "film"))]),
}
SONS = dict(coeur=2, deception=1, explosion=2, fete=2, frappe=2, grave=1, match=2, nuit=2, quartier=1, sifflet=1, sifflet_final=2, tension=1, vent=1)


def lire(f, a=0, d=None, ch=2):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.4f}", *(["-t", f"{d:.4f}"] if d else []), "-i", str(f), "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch).copy()


def voix():
    def go(j):
        k, n = j; f = HERE / f"audio/takes/court_{k}_{n}.mp3"
        if not f.exists():
            q = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/5l4ttmr4SKNgi0HnOelT?output_format=mp3_44100_128", headers={"Content-Type": "application/json"}, data=json.dumps({"text": PLUS[k], "model_id": "eleven_v4", "language_code": "fr"}).encode())
            f.write_bytes(urllib.request.urlopen(q, timeout=120).read())
        return f.name, len(lire(f)) / SR
    with ThreadPoolExecutor(3) as e: print(*e.map(go, [(k, n) for k in PLUS for n in "ab"]), sep="\n")


def phrase(i):
    """(voix mono, durée) d'une phrase, sans les blancs."""
    if i in PLUS:
        x = lire(HERE / f"audio/takes/court_{i}_{PRISE[i]}.mp3", ch=1)[:, 0]; e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); k = np.where(e > .008)[0]; x = x[max(0, k[0] - 1500):k[-1] + 4000]
        return x * NIVEAU / np.sqrt((x[np.abs(x) > .02] ** 2).mean()), len(x) / SR
    s = TIM[i]; a = max(0, s["start"] - .06); return lire(HERE / "audio/narration.m4a", a, s["end"] - a + .12, 1)[:, 0], s["end"] - a + .12


PRISE, NIVEAU = {201: "a", 202: "a"}, .16


def temps(n):
    """Moments de chaque phrase dans le format court."""
    from engine import Doc
    d = json.loads((HERE / f"courts/{n}/audio/timing.json").read_text()); return d, {s["id"]: s for s in d["segments"]}


def mot(seg, m):
    from engine import spoken_time
    i = seg["vo"].index(m); L = lambda s: sum(c.isalpha() for c in s); return spoken_time(seg, L(seg["vo"][:i]) / max(1, L(seg["vo"])))


def son(n):
    from scipy.io import wavfile
    c, D = C[n], HERE / f"courts/{n}"; (D / "audio").mkdir(parents=True, exist_ok=True); t, seg, bouts = .12, [], []
    for k, i in enumerate(c["ids"]):
        x, d = phrase(i); t += c["avant"].get(i, .16 if k else 0); bouts.append((t, x)); b = TIM.get(i, dict(vo=PLUS.get(i, ""), caption=PLUS.get(i, "")))
        r = {k2: v for k2, v in b.items() if k2 not in ("start", "end")}; dt = t + .06 - b.get("start", 0)
        if "knots" in r: r["knots"] = [[q[0], q[1] + dt, q[2] + dt] for q in r["knots"]]      # les pauses suivent le déplacement
        seg.append({**r, "id": i, "start": t + .06, "end": t + d - .06}); t += d
    fin = t + 1.0; N = int(fin * SR); v = np.zeros(N, np.float32)
    for a, x in bouts: k = int(a * SR); v[k:k + len(x)] += x[:N - k]
    json.dump({"segments": seg, "total_duration": round(fin, 4)}, open(D / "audio/timing.json", "w"), ensure_ascii=False, indent=1); wavfile.write(D / "audio/voix.wav", SR, v)
    Q = {s["id"]: s for s in seg}; L = lambda i: Q[i]["start"]; E = lambda i: Q[i]["end"]; A = np.zeros((N, 2), np.float32); M = np.zeros((N, 2), np.float32)

    def pose(nom, a, b, db, saut=0., fi=.3, fo=.6, piste=None, f=None, brut=False):
        x = lire(f or HERE / f"audio/sons/{nom}_{SONS[nom]}.mp3", saut, max(.05, b - a)); s = np.arange(len(x)) / SR; g = 10 ** (db / 20)
        if not brut: e = np.sqrt((x ** 2).mean(1).reshape(-1)[:len(x) // 2400 * 2400].reshape(-1, 2400).mean(1)); g /= np.sqrt((e[e > e.max() * .15] ** 2).mean())
        x *= (g * np.clip(s / fi, 0, 1) * np.clip((len(x) / SR - s) / fo, 0, 1))[:, None]; k = max(0, int(a * SR)); x = x[:N - k]; (A if piste is None else piste)[k:k + len(x)] += x
    mus = HERE / "musique"; full = TIM; hit_f = full[50]["start"] - .05; fin2 = hit_f - full[36]["start"] + .2; d2 = full[6]["start"] - 22.03; m = lambda nom, a, b, saut, db, fi=.4, fo=.4: pose(None, a, b, db, max(0, saut), fi, fo, M, mus / nom)
    if 50 in Q: hit = L(50) - .05; pose("frappe", hit - .1, hit + .85, -21, 1.0, .005, .2); pose("explosion", hit + .42, E(50) + 4.0, -21, 0, .5, 3.2); m("explosion.mp3", hit, hit + 6.5, 0, -22, .01, 2.5); m("m3.mp3", hit + 4, fin, 0, -21, 2, .8)
    if n == 1:
        q = L(103); m("m2.mp3", 0, q - .12, fin2 - q, -19, .02, .06); m("m2.mp3", L(49) - .3, hit, fin2 - (hit - L(49) + .3), -19, .6, .1); pose("tension", 0, q - .15, -26, 2.6, .02, .06); pose("coeur", .3, q - .12, -21, 0, .2, .05); pose("coeur", L(4), hit - .15, -21, 0, .5, .05); pose("grave", E(103), E(103) + 2.5, -20, 0, .01, 1.2)
    if n == 2:
        m("m1.mp3", 0, L(15) - .1, 21, -20, .05, .8); m("m1.mp3", L(15) - .6, fin, full[15]["start"] - d2 + .6, -21, .8, .8); pose("quartier", L(9) - .3, L(15) - .6, -25, 0, .8, .8); pose("vent", mot(Q[15], "elle meurt") - .6, L(2) + .3, -23, 0, .8, .8); pose("grave", 0, 2.5, -20, 0, .01, 1.2); pose("fete", mot(Q[13], "trois"), E(13) + 1.8, -27, 0, .2, 1.2)
    if n == 3:
        m("m1.mp3", 0, E(34) + .1, full[31]["start"] - d2 - 4, -20, .05, .15); m("m2.mp3", L(36) - .2, hit - 5, 0, -20, .5, 1.0); m("m2.mp3", hit - 6, hit, fin2 - 6, -18, 1.0, .1); pose("grave", 0, 2.5, -20, 0, .01, 1.2); pose("match", L(37) - .3, L(38) + .3, -26, 0, .5, .8); pose("sifflet_final", L(38) - .2, L(38) + 2.6, -29, 0, .02, .6)
        pose("deception", mot(Q[31], "marque"), L(33) + .4, -23, 0, .1, 1); pose("deception", mot(Q[34], "rate"), L(35) - .1, -21, 0, .05, .5); pose("grave", mot(Q[35], "fini"), mot(Q[35], "fini") + 2.5, -22, 0, .01, 1.2); pose("fete", mot(Q[38], "il gagne") - .2, E(38) + .8, -22, 0, .3, .8)
    wavfile.write(D / "audio/fond.wav", SR, np.tanh(A + M))
    subprocess.run([sys.executable, str(S / "mix_soundtrack.py"), "--project", str(D), "--voice", "audio/voix.wav", "--sfx", "audio/rien.wav", "--music", "audio/fond.wav", "--music-db", "-3", "--duck-ratio", "3", "--duck-threshold", "0.04", "--music-eq-dip", "4", "--fade-in", "0.01", "--fade-out", "0.7", "--lufs", "-14", "--out", "audio/mix.m4a"], check=True); print(n, "durée", round(fin, 2))


def image(n, planche=False, debut=None, plan=0):
    import skia
    from PIL import Image, ImageFilter
    from captions import Captions
    d, Q = temps(n); c = C[n]; fin = d["total_duration"]; F = int(fin * FPS); R = {r["id"]: r for r in json.loads((HERE / "reelles.json").read_text())}; Y0, HF = 345, 1215
    police = skia.Typeface.MakeFromFile(str(HERE / "fonts/cond.ttf")); cap = Captions("highlighter", W, H, d, str(HERE / "fonts") if (HERE / "fonts").exists() else None); P = []
    for (i, m, g, nom, z0, z1, gros) in c["plans"]: P.append(dict(t=0 if not P else (mot(Q[i], m) if m else Q[i]["start"]) - .1, g=g, nom=nom, z0=z0, z1=z1, gros=gros and (gros[0], mot(Q[i], gros[1]) - .05)))
    for a, b in zip(P, P[1:] + [dict(t=fin)]): a["fin"] = b["t"]
    cache = {}

    def source(p, t):
        g, nom = p["g"], p["nom"]
        if g == "v":
            s, _, k0 = nom.partition(":"); D = HERE / f"assets/prep/video/{s}"; L = cache.setdefault(s, sorted(D.glob("*.jpg"))); k = int(k0 or 0) + int((t - p["t"]) * FPS)
            if s == "tireur_lent": k = len(L) - 1 - int((p["fin"] - t) * FPS)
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

    def dessine(t):
        p = [q for q in P if q["t"] <= t + 1e-6][-1]; u = (t - p["t"]) / max(.1, p["fin"] - p["t"]); e = u * u * (3 - 2 * u); z = [a + (b - a) * e for a, b in zip(p["z0"], p["z1"])]; im, cle = source(p, t); w, h = im.width(), im.height(); cv = surf.getCanvas(); cv.clear(skia.ColorBLACK)
        cv.drawImageRect(fond(im, cle, p), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear)); cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color4f=skia.Color4f(.02, .02, .03, .62)))
        choc = max(0, 1 - (t - p["t"]) / .28) if p["t"] > 0 else 0; r = z[2] * (1 - .13 * choc ** 2); ch = h * r; cw = ch * W / HF
        if cw > w: cw = w * (1 - .13 * choc ** 2); ch = cw * HF / W
        x = min(max(z[0] * w - cw / 2, 0), w - cw); y = min(max(z[1] * h - ch / 2, 0), h - ch); D = skia.Rect.MakeXYWH(0, Y0, W, HF); cv.save(); cv.clipRect(D); cv.drawImageRect(im, skia.Rect.MakeXYWH(x, y, cw, ch), D, lisse)
        if p["g"] == "c":
            cv.drawRect(D, skia.Paint(Color4f=skia.Color4f(0, 0, 0, .5))); k = min(1, (t - p["t"]) / .22); k = 1 - (1 - k) ** 3; cv.save(); cv.translate(W / 2, Y0 + 430 + (1 - k) * 500); cv.rotate(-8 + 22 * (1 - k)); cv.drawRoundRect(skia.Rect.MakeXYWH(-165, -235, 330, 470), 22, 22, skia.Paint(Color4f=skia.Color4f(0, 0, 0, .6), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 24))); cv.drawRoundRect(skia.Rect.MakeXYWH(-165, -245, 330, 470), 22, 22, skia.Paint(Color4f=skia.Color4f(.84, .09, .11, 1), AntiAlias=True)); cv.restore()
        q = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, Y0 + HF - 430), skia.Point(0, Y0 + HF)], [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 190)])); cv.drawRect(D, q)
        if choc: cv.drawRect(D, skia.Paint(Color4f=skia.Color4f(1, .97, .9, .32 * choc ** 2)))
        if p["gros"] and t >= p["gros"][1]:
            k = min(1, (t - p["gros"][1]) / .16); s = 1 + .35 * (1 - k) ** 2; gx, gy = W / 2, Y0 + (1010 if p["g"] == "c" else 610 if p["nom"] == "deux" else 1010 if p["nom"] == "larmes" else 235); cv.save(); cv.translate(gx, gy); cv.scale(s, s); L = p["gros"][0]; texte(cv, L, 0, 0, 250 if len(L) < 7 else 165, OR, k, W - 120); cv.restore()
        if p["g"] == "p" and CREDITS_A_L_IMAGE: f = skia.Font(police, 25); cv.drawString(f"PHOTO {R[p['nom']]['court']} · {R[p['nom']]['license']} · {R[p['nom']]['annee']}".upper(), 26, Y0 + 40, f, skia.Paint(Color4f=skia.Color4f(1, 1, 1, .85), AntiAlias=True))
        cv.restore(); cv.drawRect(skia.Rect.MakeXYWH(0, Y0 + HF, W * t / fin, 9), skia.Paint(Color4f=skia.Color4f(*OR, 1))); cv.drawRect(skia.Rect.MakeXYWH(0, Y0 - 5, W, 5), skia.Paint(Color4f=skia.Color4f(*OR, 1)))
        k = 1 + .06 * max(0, 1 - t / .35); cv.save(); cv.translate(W / 2, 250); cv.scale(k, k); texte(cv, c["titre"][0], 0, -62, 108, BL, 1, W - 100); texte(cv, c["titre"][1], 0, 52, 112, OR, 1, W - 100); cv.restore(); a = surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)[..., :3].astype(np.float32); s = cap.layer(t)
        if s is not None: a = a * (1 - s[..., 3:4] / 255.0) + s[..., :3]
        return np.clip(a, 0, 255).astype(np.uint8)
    (HERE / "out").mkdir(exist_ok=True)
    if planche:
        T = [min(fin - .05, (p["t"] + p["fin"]) / 2 + .2) for p in P] + [0.02]; G = Image.new("RGB", (7 * 274, -(-len(T) // 7) * 486))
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
    a = sys.argv[1]; voix() if a == "voix" else son(int(sys.argv[2])) if a == "son" else image(int(sys.argv[2]), a == "planche", sys.argv[3] if len(sys.argv) > 3 else None, int(sys.argv[4]) if len(sys.argv) > 4 else 0)
