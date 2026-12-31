#!/usr/bin/env python3
"""Crée les ambiances et les effets avec ElevenLabs (clé ajoutée par le réglage réseau de l'environnement).

  python creer_sons.py [noms] --versions 2        -> audio/sons/<nom>_1.mp3, _2.mp3 (jamais écrasés)
"""
import argparse, json, pathlib, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parents[1]; OUT = HERE / "audio/sons"
SONS = {   # nom : (secondes, description)
    "tension": (22, "Huge football stadium at night holding its breath before a decisive penalty kick, nervous low crowd murmur, distant single whistles, wide stereo field recording, no music, no commentator"),
    "coeur": (12, "Slow deep human heartbeat, close, cinematic low end, steady 60 bpm, no music"),
    "frappe": (2, "A single hard football kick, tight leather thump, followed by the ball hitting the goal net with a swish"),
    "explosion": (12, "A huge football stadium of eighty thousand people suddenly explodes with joy when a goal is scored, enormous roar that lasts, wide stereo, no commentator, no music"),
    "fete": (15, "Football supporters celebrating a title in a stadium, joyful roar, big bass drums and clapping, fireworks far away, no words, no music"),
    "quartier": (22, "Children playing football on a dirt pitch in a quiet South American neighbourhood in late afternoon, light ball touches, soft laughter far away, birds, one distant dog, warm, no music"),
    "vent": (15, "Soft steady evening breeze in dry grass over an empty field, nobody around, absolutely no footsteps, no voices, no music, gentle and intimate"),
    "jongle": (8, "A light football juggled on a foot, regular soft leather taps, in a small old stadium where the crowd begins to sing and clap with joy, no clear words"),
    "mer": (12, "Calm open ocean waves with a light wind and a few distant seagulls, wide stereo, no music"),
    "match": (22, "Large European football stadium crowd during an exciting match, constant energetic chanting without clear words, claps, wide stereo, no commentator, no music"),
    "flashs": (8, "Press conference room, many camera shutters clicking quickly, quiet murmur, no speech"),
    "nuit": (15, "Quiet warm summer night, crickets, very soft breeze, peaceful, no music"),
    "stylo": (4, "Close recording of a ballpoint pen writing on paper, intimate, quiet room"),
    "sifflet": (1.5, "One short sharp referee whistle in an open football stadium"),
    "sifflet_final": (4, "Referee blows three long whistles to end a football match in a stadium, the crowd reacts"),
    "deception": (6, "Huge football stadium crowd groans with disappointment after a missed penalty, a long sad collective sigh, no commentator"),
    "classe": (7, "Primary school classroom, children murmuring softly, a chair scrapes, a pencil, no clear words"),
    "montee": (4, "Cinematic tension riser, dark airy swell growing and stopping suddenly, no melody"),
    "grave": (4, "Deep cinematic sub bass boom with long soft tail, single hit, no melody"),
    "souffle": (1.5, "Fast smooth cinematic whoosh passing from left to right, airy, soft"),
}


def cree(job):
    nom, v = job; f = OUT / f"{nom}_{v}.mp3"
    if f.exists(): return f"{f.name} existe déjà"
    s, texte = SONS[nom]
    q = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192", headers={"Content-Type": "application/json"},
                               data=json.dumps({"text": texte, "duration_seconds": s, "prompt_influence": 0.45}).encode())
    try:
        f.write_bytes(urllib.request.urlopen(q, timeout=170).read()); return f"{f.name} {f.stat().st_size // 1024} Ko"
    except urllib.error.HTTPError as e:
        return f"{f.name} HTTP {e.code} {e.read()[:300].decode(errors='replace')}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("noms", nargs="*"); ap.add_argument("--versions", type=int, default=2); a = ap.parse_args(); OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(cree, [(n, v) for v in range(1, a.versions + 1) for n in (a.noms or SONS)]): print(r, flush=True)
