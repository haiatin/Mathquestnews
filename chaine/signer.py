#!/usr/bin/env python3
"""Ajoute la signature discrète de la chaîne sur une vidéo, sans toucher au son.
  signer.py entree.mp4 sortie.mp4 [--max 68] [--crf 18]      --max : taille maximale en Mo, réduit aussi en 720p (envoi TikTok depuis un téléphone)
Verticale : le long du bord gauche, dans l'image. Horizontale : en bas à gauche."""
import json, pathlib, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
NOM, POLICE = "AVANT LA GLOIRE", pathlib.Path(__file__).resolve().parents[1] / "films/messi-le-doigt-vers-le-ciel/fonts/cond.ttf"


def marque(taille):
    f = ImageFont.truetype(str(POLICE), taille); w = sum(f.getlength(c) + taille * .12 for c in NOM); im = Image.new("RGBA", (int(w) + 16, int(taille * 1.5)), (0, 0, 0, 0)); x = 6
    d = ImageDraw.Draw(im)
    for c in NOM:
        d.text((x + 2, taille * .12 + 2), c, font=f, fill=(0, 0, 0, 110)); d.text((x, taille * .12), c, font=f, fill=(255, 255, 255, 165)); x += f.getlength(c) + taille * .12
    return im


def main():
    a = sys.argv[1:]; mx = float(a[a.index("--max") + 1]) if "--max" in a else None; q = a[a.index("--crf") + 1] if "--crf" in a else "18"; src, out = a[:2]
    i = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "json", src], capture_output=True, text=True, check=True).stdout)
    w, h, s = i["streams"][0]["width"], i["streams"][0]["height"], float(i["format"]["duration"]); r = i["streams"][0]["r_frame_rate"]      # images remises à un rythme régulier
    if h > w: m = marque(int(h * .02)).rotate(90, expand=True); pos = (int(w * .022), int(h * .485 - m.height / 2))
    else: m = marque(int(h * .026)); pos = (int(w * .02), int(h * .945))
    with tempfile.TemporaryDirectory() as t:
        m.save(f"{t}/m.png"); v = f"[0:v]setpts=N/({r}*TB)[f];[f][1:v]overlay={pos[0]}:{pos[1]}" + (",scale=1280:720:flags=lanczos" if mx and w > 1280 else "") + ",format=yuv420p[v]"
        base = ["ffmpeg", "-v", "error", "-y", "-i", src, "-i", f"{t}/m.png", "-filter_complex", v, "-map", "[v]", "-r", r, "-c:v", "libx264", "-preset", "medium"]
        if mx:
            k = int(mx * 8e6 / s / 1000 - 135); deux = ["-b:v", f"{k}k", "-maxrate", f"{k * 3}k", "-bufsize", f"{k * 4}k", "-passlogfile", f"{t}/p"]
            subprocess.run(base + deux + ["-pass", "1", "-an", "-f", "null", "/dev/null"], check=True)
            subprocess.run(base + deux + ["-pass", "2", "-map", "0:a", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
        else: subprocess.run(base + ["-crf", q, "-map", "0:a", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    print(out, f"{pathlib.Path(out).stat().st_size / 1e6:.1f} Mo", f"{s:.2f} s", flush=True)


main()
