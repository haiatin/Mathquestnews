#!/usr/bin/env python3
"""Ambiances et effets du film de Djokovic, avec ElevenLabs (même outil que pour Messi).

  python creer_sons.py [noms] --versions 2        -> audio/sons/<nom>_1.mp3, _2.mp3 (jamais écrasés)
"""
import argparse, importlib.util, pathlib
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parents[1]
s = importlib.util.spec_from_file_location("sons_messi", HERE.parent / "messi-le-doigt-vers-le-ciel/sons/creer_sons.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.OUT = HERE / "audio/sons"
m.SONS = {   # nom : (secondes, description)
    "aube": (20, "Silent grey dawn in a big city the morning after a bombing, faint cold wind, a loose metal sheet creaks, small debris falling, one distant dog, wide stereo, no voices, no music"),
    "balle_mur": (14, "One tennis player alone hits a tennis ball against a concrete wall outdoors, steady rhythm: racket hit, wall impact, ground bounce, natural mountain air, no voices, no music"),
    "coup": (2, "One single clean tennis racket hit, close and crisp, short natural outdoor echo"),
    "rebond": (4, "One tennis ball bounces alone on the floor of a big empty silent room, slower and slower until it stops, natural reverb"),
    "rallye": (20, "Tennis rally on a clay court in a quiet summer afternoon, regular ball hits, shoes sliding on clay, birds, no voices, no music"),
    "piscine": (14, "Tennis rally at the bottom of an empty tiled indoor swimming pool, strong echo and reverb on every ball hit, shoes squeaking, no voices, no music"),
    "sirene": (15, "Old air raid siren slowly rising and falling far away over a dark city at night, long distance, wide stereo, no music"),
    "boum": (6, "Heavy distant explosion at night heard from inside an apartment, windows rattle, long low rumble, no voices"),
    "avion": (8, "A military jet flies low over rooftops at night, approaching and passing with doppler, then fades away"),
    "anniversaire": (8, "Small group of friends and children clapping and cheering softly around a birthday cake in a little wooden clubhouse, warm, no clear words, no music"),
    "gare": (12, "Old railway station platform in the evening, a train waits, air brakes hiss, a door closes, the train slowly starts to leave, no announcement, no music"),
    "telephone": (3, "One single ring of an old rotary telephone bell in a quiet living room"),
    "interrupteur": (1.5, "A single small lamp switch click in a very silent room"),
    "tele": (12, "Old television playing softly in a dark living room, muffled applause of a tennis crowd through a small speaker, cosy room tone, no clear words, no music"),
    "public": (22, "Large tennis stadium audience between points, murmur, a few coughs, polite applause, tense and elegant, wide stereo, no commentator, no music"),
    "surprise": (8, "Huge tennis stadium audience gasps then bursts into a surprised roar and applause after a saved match point, no commentator, no music"),
    "ovation": (15, "Enormous tennis stadium ovation after championship point, long roar, whistles and applause that last, wide stereo, no commentator, no music"),
    "chant": (10, "A whole tennis stadium chants a two syllable name together again and again with rhythmic clapping, indistinct words, wide stereo, no commentator, no music"),
    "oh": (5, "Large tennis stadium crowd lets out a long sad disappointed ohh, then silence"),
    "montagne": (18, "Mountain village in summer, soft wind in pine trees, birds, children playing very far away, peaceful, wide stereo, no music"),
    "tampon": (1.5, "One heavy rubber stamp hits a paper document on a wooden desk, close, dry, office room"),
    "poser": (1.2, "One small soft object placed on a wooden table, close, delicate"),
    "atelier": (9, "Child crafting alone in a quiet bedroom: scissors cutting cardboard, tape being pulled, paper rustling, no voice, no music"),
    "souffle_court": (9, "An exhausted athlete breathes with difficulty, short gasping breaths, close microphone, distant muffled stadium crowd, no music"),
    "aeroport": (10, "Quiet airport hall at night, rolling suitcase far away, muffled unclear announcement, a plane outside, no music"),
}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("noms", nargs="*"); ap.add_argument("--versions", type=int, default=2); a = ap.parse_args(); m.OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(m.cree, [(n, v) for v in range(1, a.versions + 1) for n in (a.noms or m.SONS)]): print(r, flush=True)
