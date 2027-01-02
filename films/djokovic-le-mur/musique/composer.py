#!/usr/bin/env python3
"""Musique du film avec ElevenLabs Music : six morceaux calés sur audio/timing.json.

  python composer.py --morceaux 1 2 --versions 2     -> audio/musique/m<morceau>_<version>.mp3
"""
import argparse, json, pathlib, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts"))
from engine import Doc  # noqa: E402
doc = Doc(HERE); L, END = doc.L, doc.duration
WARM, SAD = ["felt piano", "soft cello", "gentle accordion far away"], ["drums", "loud"]
MORCEAUX = {
    1: (0, L(17) + .5, [
        ("The morning after", 0, ["starts at once", "low drone", "soft steady pulse like a ball against a wall", "mystery", "sparse piano notes"], ["silence", "fade in", "loud"]),
        ("The wall", L(5), ["a simple noble piano theme rises", "strings grow", "one deep drum"], ["sad"]),
        ("The mountain", L(7) - .5, WARM + ["warm childhood memory", "light plucked strings", "curious and playful"], ["dark", "loud"]),
        ("A golden child", L(15), ["wonder", "tender strings", "music box"], ["dark", "drums"]),
    ]),
    2: (L(17) - .5, L(32) + .5, [
        ("The paper cup", L(17) - .5, ["playful wonder", "pizzicato strings", "music box", "small proud fanfare"], ["dark"]),
        ("The lesson", L(20), ["hopeful ostinato", "piano and strings", "light percussion"], ["dark"]),
        ("War at night", L(23) - .8, ["sudden darkness", "very low strings", "slow heartbeat drum", "cold and tense"], ["melody", "happy"]),
        ("She keeps going", L(26), ["quiet courage", "sparse piano", "one cello"], SAD),
        ("Ruins", L(30), ["empty and slow", "long low cello notes", "fades to almost nothing"], ["triumphant", "drums"]),
    ]),
    3: (L(32) - .5, L(45) + .4, [
        ("Ten marks", L(32) - .5, ["lonely solo felt piano", "very simple", "restrained emotion"], SAD),
        ("Leaving home", L(36) - .3, ["journey begins", "strings ostinato", "bittersweet hope"], ["loud"]),
        ("The fall", L(37) - .3, ["bright for a moment then unstable", "nervous strings", "ticking", "minor key"], ["triumphant"]),
        ("Everything changes", L(41), ["builds quickly", "driving drums", "rising brass"], ["sad"]),
        ("Two thousand eleven", L(42), ["powerful uplifting climax", "big cinematic drums", "victorious strings", "major key"], ["quiet"]),
    ]),
    4: (L(45) - .5, L(54) + .3, [
        ("The last call", L(45) - .5, ["tender intimate felt piano", "soft strings", "warm lamp light"], SAD),
        ("The door", L(47), ["suspended", "single held string note", "almost silence"], ["melody", "drums"]),
        ("Second mother", L(49) - .5, ["deep grief", "solo cello and piano", "very slow"], SAD),
        ("For her", L(51), ["hope slowly returns", "strings rise", "soft drums enter"], ["dark"]),
        ("The heart in the clay", L(52) + 2.5, ["huge emotional swell", "full strings", "warm major key", "ends on a held chord"], ["dark"]),
    ]),
    5: (L(54) - .5, L(69) + .6, [
        ("Alone", L(54) - .5, ["suspense", "ticking clock", "staccato low strings", "pulse like a ball"], ["resolution", "happy"]),
        ("They shout", L(57), ["defiant", "drums growing", "strings climbing", "crescendo"], ["resolution"]),
        ("Four hours fifty seven", L(58) + 2.8, ["victorious burst", "big drums", "brass"], ["quiet"]),
        ("Expelled", L(59) - .3, ["cold", "low synth and cello", "tense"], ["happy", "brass"]),
        ("In her arms", L(61) - .3, ["emotional release", "warm strings", "piano"], ["dark"]),
        ("One thing missing", L(63) - .5, ["quiet determination", "pulse", "strings build step by step", "heartbeat drum", "crescendo"], ["resolution"]),
        ("Gold", L(67), ["enormous emotional climax on the first beat", "full orchestra", "tears of joy", "major key"], ["fade in", "dark"]),
        ("The lamp again", L(68) + 1, ["tender piano theme returns", "soft strings"], SAD),
    ]),
    6: (L(69) - .5, doc.E(82) + 4, [
        ("He could have stopped", L(69) - .5, ["calm evening", "sparse piano", "noble"], SAD),
        ("Still standing", L(70) + 2.4, ["steady drums", "determined strings", "last journey"], ["sad"]),
        ("Back to the mountain", L(75) - .8, ["the first simple piano theme returns", "nostalgic", "gentle accordion far away"], ["loud", "drums"]),
        ("The ball comes back", L(79), ["soft steady pulse like a ball against a wall", "strings rise little by little"], ["dark"]),
        ("He became a wall", L(81), ["final emotional swell", "full warm strings", "deep drums", "major key", "one last sustained piano chord"], ["abrupt end"]),
    ]),
}


def make(job):
    m, k, out = job; a, b, secs = MORCEAUX[m]; f = out / f"m{m}_{k}.mp3"
    if f.exists(): return f"{f.name} existe déjà"
    cuts = [round((s[1] - a) * 1000) for s in secs] + [round((b - a) * 1000)]; assert min(y - x for x, y in zip(cuts, cuts[1:])) >= 3000, (m, cuts)
    plan = {"positive_global_styles": ["instrumental cinematic documentary score", "emotional", "felt piano, warm strings, deep soft percussion", "light Balkan colour", "D minor to D major", "90 bpm", "leaves room for a narrator"],
            "negative_global_styles": ["vocals", "choir words", "EDM", "harsh synths", "ukulele"],
            "sections": [{"section_name": s[0], "duration_ms": y - x, "positive_local_styles": s[2], "negative_local_styles": s[3], "lines": []} for s, x, y in zip(secs, cuts, cuts[1:])]}
    q = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192", data=json.dumps({"composition_plan": plan, "model_id": "music_v1"}).encode(), headers={"Content-Type": "application/json"})
    try:
        f.write_bytes(urllib.request.urlopen(q, timeout=400).read()); return f"{f.name} : {b - a:.1f} s demandées"
    except urllib.error.HTTPError as e:
        return f"échec {m}_{k} : HTTP {e.code} {e.read()[:300].decode(errors='replace')}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--morceaux", nargs="*", type=int, default=list(MORCEAUX)); ap.add_argument("--versions", type=int, default=2); a = ap.parse_args()
    out = HERE / "audio/musique"; out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(make, [(m, k, out) for k in range(1, a.versions + 1) for m in a.morceaux]): print(r, flush=True)
