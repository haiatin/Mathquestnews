#!/usr/bin/env python3
"""Clips -> suites d'images 1920x1080 à 30 images par seconde (assets/prep/video/<nom>/), ralentis interpolés. Même outil que pour Messi."""
import importlib.util, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location("prep_messi", HERE.parent / "messi-le-doigt-vers-le-ciel/preparer_videos.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.V, m.OUT = HERE / "assets/videos", HERE / "assets/prep/video"
m.SUITES = {   # nom : (fichier, début, durée, vitesse)
    "frappe": ("frappe_a.mp4", 0, 5, 1), "entree": ("entree_a.mp4", 0, 5, .95), "grillage": ("grillage_a.mp4", 0, 4, .72), "miroir": ("miroir_a.mp4", 0, 4, .65), "piscine": ("piscine_a.mp4", 0, 5, .85),
    "gateau_fete": ("gateau_a.mp4", 0, 2.33, .5), "gateau_noir": ("gateau_a.mp4", 2.29, 1.71, .6), "appel": ("appel_a.mp4", 0, 5, .7), "or": ("or_a.mp4", 0, 5, .55),
}
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(m.fait, sys.argv[1:] or m.SUITES): print(r, flush=True)
