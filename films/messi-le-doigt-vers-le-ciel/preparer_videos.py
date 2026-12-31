#!/usr/bin/env python3
"""Vidéos -> suites d'images 1920x1080 à 30 images par seconde, dans assets/prep/video/<nom>/. Les ralentis sont interpolés.

  python preparer_videos.py [noms]
"""
import pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; V, OUT = HERE / "assets/videos", HERE / "assets/prep/video"
SUITES = {   # nom : (fichier, début, durée, vitesse)
    "mamie": ("mamie_a.mp4", 0, 7, .85), "banc": ("banc_a.mp4", 0, 5, .70), "jongle": ("jongle_a.mp4", 0, 5, .75), "ocean": ("ocean_a.mp4", 0, 4, 1), "ocean_lent": ("ocean_a.mp4", 0, 4, .55),
    "ciel": ("ciel_a.mp4", 0, 6, 1), "ciel_lent": ("ciel_a.mp4", 0, 6, .5), "tireur": ("tireur_a.mp4", 0, 3, 1), "tireur_lent": ("tireur_a.mp4", 0, 1.25, .40), "coupe": ("coupe_a.mp4", 0, 5, 1), "deux": ("deux_a.mp4", 1, 4, .75),
    "campnou": ("campnou.ogv", 0, 5.6, 1),
}


def fait(n):
    f, a, d, v = SUITES[n]; s = OUT / n
    if not (V / f).exists(): return f"{n} : {f} absent"
    s.mkdir(parents=True, exist_ok=True); [x.unlink() for x in s.glob("*.jpg")]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(d), "-i", str(V / f), "-an", "-threads", "1", "-vf",
                    f"setpts=PTS/{v},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1920:1080:flags=lanczos,unsharp=5:5:0.45", "-q:v", "3", str(s / "%04d.jpg")], check=True)
    return f"{n} : {len(list(s.glob('*.jpg')))} images"


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(fait, sys.argv[1:] or SUITES): print(r, flush=True)
