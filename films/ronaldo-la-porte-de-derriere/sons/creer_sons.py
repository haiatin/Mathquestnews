#!/usr/bin/env python3
"""Ambiances et effets du film de Ronaldo, avec ElevenLabs (même outil que pour Messi).

  python creer_sons.py [noms] --versions 2        -> audio/sons/<nom>_1.mp3, _2.mp3 (jamais écrasés)
"""
import argparse, importlib.util, pathlib
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parents[1]
s = importlib.util.spec_from_file_location("sons_messi", HERE.parent / "messi-le-doigt-vers-le-ciel/sons/creer_sons.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.OUT = HERE / "audio/sons"
m.SONS = {   # nom : (secondes, description)
    "ruelle": (20, "Narrow city back alley at night behind a restaurant, kitchen extractor fan humming through a wall, a drop of water, a scooter far away, wide stereo, no voices, no music"),
    "coups": (3, "Three clear knocks of a small fist on an old metal door, close, natural alley echo, nothing else"),
    "porte_ouvre": (3.5, "An old heavy metal door is unlocked and slowly opens with a small creak, warm kitchen noise comes out"),
    "porte_ferme": (3, "A heavy wooden double door closes, deep solid thud with a latch click, natural reverb of a large hall, one single event"),
    "portes_loin": (9, "Many wooden doors closing one after another in the distance along a large building, soft thuds, from near to far, then silence"),
    "claque": (2.5, "One door is slammed very hard with anger in an empty corridor, strong reverb"),
    "papier": (3, "A hand gives a warm food paper bag to another hand, soft crinkling paper, close, no voices"),
    "menage": (9, "Someone washes a stone floor with a mop and a metal bucket in a small village courtyard, water, birds, no voices, no music"),
    "village": (18, "Poor hillside village by the ocean in the evening, sea waves far below, a rooster far away, a dog, light wind, peaceful, wide stereo, no music"),
    "enfants_foot": (16, "Small children play football on a dirt pitch, ball kicks, running steps, a few far shouts without clear words, ocean wind, no music"),
    "aeroport_jour": (16, "Small old airport terminal, murmur of few people, rolling suitcase, a muffled unclear announcement, a propeller plane outside, no music"),
    "avion_cabine": (10, "Steady quiet cabin noise inside a flying airplane, soft engine hum, no voices, no music"),
    "dortoir": (12, "Children dormitory at night, old bed springs creak softly, slow breathing of sleepers, wooden floor, silence, no music"),
    "dribble": (10, "One child alone dribbles a football fast on dry ground at night, quick light touches, breathing, distant crickets, no voices, no music"),
    "moniteur": (8, "Hospital heart monitor beeping fast and steady in an operating room, soft machines, no voices, no music"),
    "moniteur_calme": (8, "Hospital heart monitor beeping slowly and calmly in a quiet room, no voices, no music"),
    "laser": (2.5, "Short precise medical laser pulse, soft electric hum then a small click, clean"),
    "stade": (22, "Large european football stadium during a tense night match, crowd murmur, distant drums, a few whistles, wide stereo, no commentator, no clear words, no music"),
    "but": (14, "Enormous football stadium explodes with joy after a decisive goal in extra time, long roar, wide stereo, no commentator, no clear words, no music"),
    "oh": (5, "Large football stadium crowd lets out a long sad disappointed ohh, then silence"),
    "papillons": (10, "Hundreds of small moths flutter around big stadium lights, delicate dry wing flaps, electric hum of lamps, close, no voices, no music"),
    "aile": (4, "One single moth flaps its paper thin wings very close to the microphone, delicate, stops, starts again"),
    "choc": (1.5, "Dull violent body impact between two football players, short, close, grass"),
    "camera_film": (8, "Old television camera tape running outdoors in front of a house, soft mechanical hum, birds, light wind, no voices, no music"),
    "vieille_tele": (8, "Old video tape playing on a television, soft tape hiss and light crackle in a silent studio, no voices, no music"),
    "moscou": (12, "Cold empty hotel room in the evening, wind against an old window, radiator ticks, very quiet, no voices, no music"),
    "vitrine": (3, "Small display cabinet lights switch on one after another, soft electric clicks and a glass hum"),
    "foule_80000": (14, "Eighty thousand people in a football stadium welcome a new player, rising cheering and applause, wide stereo, no commentator, no clear words, no music"),
    "radio": (6, "Old kitchen radio is tuned, soft static then warm unclear far voice murmur, cosy kitchen, no music"),
    "bougie": (8, "Two candles burn in a tiny stone chapel, very soft flame flicker, deep silence, no voices, no music"),
    "ballons": (5, "Hundreds of small wooden balls roll and fall quickly into place in rows on a wooden board, satisfying, close"),
    "chaine": (2, "A heavy jersey is folded and placed gently on a wooden bench, soft cloth, empty locker room"),
    "hall": (18, "Big modern airport arrival hall, many people walking, rolling suitcases, soft muffled announcement without clear words, wide stereo, no music"),
    "etreinte": (3, "Two people hug warmly, soft clothes rustle, one relieved breath, close, no words"),
}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("noms", nargs="*"); ap.add_argument("--versions", type=int, default=2); a = ap.parse_args(); m.OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(m.cree, [(n, v) for v in range(1, a.versions + 1) for n in (a.noms or m.SONS)]): print(r, flush=True)
