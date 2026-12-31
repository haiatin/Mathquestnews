#!/usr/bin/env python3
"""Musique du film avec ElevenLabs Music : quatre morceaux calés sur audio/timing.json.

  python composer.py --morceaux 1 2 3 4 --versions 2     -> audio/musique/m<morceau>_<version>.mp3

La victoire de 2022 commence sur « Montiel marque ». La clé est ajoutée par le réglage réseau de l'environnement.
"""
import argparse, json, pathlib, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts"))
from engine import Doc  # noqa: E402

doc = Doc(HERE)
L, END = doc.L, doc.duration
WARM, SAD = ["felt piano", "soft cello", "gentle nylon guitar"], ["drums", "loud"]
MORCEAUX = {
    1: (0, L(36) - 0.2, [
        ("A gesture to the sky", 0, ["starts at once with a tender memorable piano theme", "wonder", "soft strings"], ["silence", "drums"]),
        ("Grandmother", L(6), WARM + ["warm childhood memory", "light plucked strings", "playful then tender"], ["dark", "loud"]),
        ("Loss", L(15), ["very sparse solo piano", "quiet grief", "one cello"], SAD),
        ("The little boy who would not grow", L(17), ["hopeful ostinato", "light percussion", "gentle nylon guitar", "sense of a journey"], ["dark"]),
        ("Barcelona", L(22), ["energetic uplifting strings", "driving drums", "bright", "growing victory"], ["sad", "quiet"]),
        ("The blue and white wound", L(28), ["minor key", "tension", "low strings", "heartbeat drum", "fades to a single lonely piano note at the end"], ["triumphant"]),
    ]),
    2: (L(36) - 0.2, L(50) - 0.05, [
        ("He comes back", L(36) - 0.2, ["hope slowly returns", "piano and rising strings"], ["silence"]),
        ("First victory", L(38), ["joyful emotional swell", "warm strings", "drums"], ["dark"]),
        ("Goodbye Barcelona", L(39), ["sudden sadness", "solo piano", "melancholic cello"], ["drums"]),
        ("Qatar", L(43), ["suspense", "ticking clock", "staccato strings", "drums growing"], ["resolution"]),
        ("The penalty", L(47), ["long continuous crescendo", "heartbeat drum", "strings climbing higher and higher until the last beat"], ["climax", "resolution"]),
    ]),
    3: (L(50) - 0.05, L(56) + 1.5, [
        ("World champion", L(50) - 0.05, ["huge emotional climax on the very first beat", "full orchestra", "triumphant brass", "big cinematic drums", "major key"], ["quiet start", "fade in"]),
        ("Florida", L(52), ["light sunny groove", "nylon guitar", "happy strings", "relaxed drums"], ["sad", "loud"]),
    ]),
    4: (L(56) - 0.5, END, [
        ("The last World Cup", L(56) - 0.5, ["noble hopeful strings", "steady drums", "last journey"], ["fade in"]),
        ("Defeat and the father", L(58), ["very sparse solo piano", "grief", "silence between notes", "one cello"], SAD),
        ("Farewell", L(63), ["warm strings", "gratitude", "slow swell"], ["harsh"]),
        ("Home", L(65), ["peaceful piano theme of the beginning returns", "soft strings", "warm"], SAD),
        ("Two stars", L(70), ["final emotional swell", "full warm strings", "major key", "one last sustained piano chord"], ["abrupt end"]),
    ]),
}


def make(job):
    m, k, out = job
    a, b, secs = MORCEAUX[m]
    cuts = [round((s[1] - a) * 1000) for s in secs] + [round((b - a) * 1000)]
    plan = {"positive_global_styles": ["instrumental cinematic documentary score", "emotional", "felt piano, warm strings, soft percussion", "D minor to D major", "88 bpm", "leaves room for a narrator"],
            "negative_global_styles": ["vocals", "choir words", "EDM", "harsh synths", "ukulele"],
            "sections": [{"section_name": s[0], "duration_ms": y - x, "positive_local_styles": s[2], "negative_local_styles": s[3], "lines": []} for s, x, y in zip(secs, cuts, cuts[1:])]}
    req = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", data=json.dumps({"composition_plan": plan, "model_id": "music_v1"}).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            f = out / f"m{m}_{k}.mp3"
            f.write_bytes(r.read())
            return f"{f.name} : {b - a:.1f} s demandées"
    except urllib.error.HTTPError as e:
        return f"échec {m}_{k} : HTTP {e.code} {e.read()[:400].decode(errors='replace')}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--morceaux", nargs="*", type=int, default=[1, 2, 3, 4])
    ap.add_argument("--versions", type=int, default=2)
    a = ap.parse_args()
    out = HERE / "audio" / "musique"
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(make, [(m, k, out) for m in a.morceaux for k in range(1, a.versions + 1)]):
            print(r, flush=True)
