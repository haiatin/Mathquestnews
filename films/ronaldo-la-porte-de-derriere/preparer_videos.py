#!/usr/bin/env python3
"""Clips -> suites d'images 1920x1080 à 30 images par seconde (assets/prep/video/<nom>/), ralentis interpolés. Même outil que pour Messi."""
import importlib.util, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
HERE = pathlib.Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location("prep_messi", HERE.parent / "messi-le-doigt-vers-le-ciel/preparer_videos.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.V, m.OUT = HERE / "assets/videos", HERE / "assets/prep/video"
m.SUITES = {   # nom : (fichier, début, durée, vitesse). Fins écartées : un objet naît au-dessus de la porte de « seuil » après 1,5 s, la veste s'efface dans « etreinte » après 3 s.
    "frappe": ("porte_a.mp4", 0, 2.2, 1), "ouvre": ("porte_a.mp4", 2.2, 2.8, .7), "gradins": ("gradins_a.mp4", 0, 4, .6), "lampadaire": ("lampadaire_a.mp4", 0, 5, .85), "camera": ("camera_a.mp4", 0, 5, .65),
    "papillon": ("papillon_a.mp4", 0, 5, .6), "civiere": ("civiere_a.mp4", 0, 4, .8), "etreinte": ("etreinte_a.mp4", 0, 3, .42), "seuil": ("seuil_a.mp4", 0, 1.53, .5),
}


def sans_fumee(dossier):
    """La volute de fumée naît à droite de la porte : hors de la porte et du sol, on garde la première image."""
    L = sorted(dossier.glob("*.jpg")); base = np.asarray(Image.open(L[0]).convert("RGB"), np.float32); h, w = base.shape[:2]
    q = Image.new("L", (w, h), 0); q.paste(255, (int(.415 * w), int(.22 * h), int(.566 * w), int(.70 * h))); q.paste(255, (0, int(.615 * h), w, h)); k = (np.asarray(q.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255)[..., None]
    for f in L[1:]: Image.fromarray((np.asarray(Image.open(f).convert("RGB"), np.float32) * k + base * (1 - k)).astype(np.uint8)).save(f, quality=93)


if __name__ == "__main__":
    noms = sys.argv[1:] or list(m.SUITES)
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(m.fait, noms): print(r, flush=True)
    if "seuil" in noms: sans_fumee(m.OUT / "seuil"); print("seuil : fumée retirée")
