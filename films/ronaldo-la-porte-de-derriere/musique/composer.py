#!/usr/bin/env python3
"""Musique du film avec ElevenLabs Music : six morceaux calés sur audio/timing.json.

  python composer.py --morceaux 1 2 --versions 2     -> audio/musique/m<morceau>_<version>.mp3
"""
import argparse, json, pathlib, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[1] / ".claude/skills/cinematic-film/scripts"))
from engine import Doc  # noqa: E402
doc = Doc(HERE); L, E, W, END = doc.L, doc.E, doc.W, doc.duration
WARM, SAD = ["felt piano", "soft cello", "portuguese guitar far away"], ["drums", "loud"]
MORCEAUX = {
    1: (0, L(15) + .5, [
        ("The back door", 0, ["starts at once", "low drone", "three soft low knocks like on a door", "night alley", "mystery", "sparse piano notes"], ["silence", "fade in", "loud"]),
        ("She is stopped now", L(4) - .2, ["a simple tender piano theme", "pulse grows", "strings rise", "one deep drum at the end"], ["happy"]),
        ("The door closes", E(6) + .35, ["one very deep drum hit", "long dark reverb", "noble piano theme"], ["fast"]),
        ("The island", L(7) + .6, WARM + ["warm childhood memory", "light plucked strings", "sea air", "curious"], ["dark", "loud"]),
        ("Alone at the edge of the pitch", L(12) - .2, ["tender", "a little lonely", "solo cello and piano"], SAD),
        ("A small wave", L(13) - .2, ["wonder", "strings open gently", "very moving", "major key"], ["dark", "drums"]),
    ]),
    2: (L(15) - .5, L(29) + .4, [
        ("Leaving the island", L(15) - .5, ["journey begins", "strings ostinato", "bittersweet"], ["loud"]),
        ("Dark glasses", L(17) - .3, ["restrained grief", "very slow felt piano", "one cello"], SAD),
        ("The dormitory", L(19) - .3, ["lonely", "music box", "cold soft strings"], ["happy", "drums"]),
        ("At night he trains", L(22) - .3, ["quiet determination", "soft pulse", "low strings ostinato"], ["sad"]),
        ("Hungry", L(23) - .3, ["night walk", "sparse plucked notes", "suspense"], ["triumphant"]),
        ("Edna opens", L(26) - .4, ["warm light", "gentle waltz on felt piano", "strings embrace", "portuguese guitar"], ["dark", "drums"]),
        ("The restaurant closes", L(28) - .2, ["the theme breaks off", "single held low note", "empty", "fades to almost nothing"], ["triumphant", "drums"]),
    ]),
    3: (L(29) - .5, L(42) + .5, [
        ("The heart", L(29) - .5, ["fast heartbeat drum", "nervous strings", "ticking", "tense"], ["happy"]),
        ("He runs again", W(31, "Il sort") - .2, ["relief", "driving strings", "rising energy", "drums enter"], ["sad"]),
        ("Manchester", L(33) - .2, ["powerful uplifting climax", "big cinematic drums", "victorious strings", "major key"], ["quiet"]),
        ("The father speaks", L(36) - .3, WARM + ["golden evening light", "nostalgic"], ["dark", "drums"]),
        ("The final is lost", L(37) - .2, ["sorrowful strings", "slow fall"], ["triumphant"]),
        ("Moscow", L(38) - .2, ["cold", "one held string note", "almost silence"], ["melody", "drums"]),
        ("The empty chair", L(39) - .2, ["deep grief", "solo cello", "very slow", "very sparse"], SAD),
        ("Tomorrow I play", L(40) + 1.5, ["quiet courage", "piano and strings", "one slow deep drum"], ["happy", "loud"]),
    ]),
    4: (L(42) - .5, L(55) + .4, [
        ("He wins almost everything", L(42) - .5, ["glorious", "driving drums", "brass and strings", "fast ostinato", "major key"], ["quiet", "sad"]),
        ("Someone is missing", L(46) - .2, ["the music suddenly empties", "solo piano", "one cello"], SAD),
        ("The final in Paris", L(47) - .3, ["suspense", "pulse", "low strings", "stadium night"], ["happy"]),
        ("The moths", L(49) - .2, ["strange and magical", "high tremolo strings", "celesta", "floating"], ["drums", "dark"]),
        ("The tear", L(50) - .2, ["very moving", "slow strings", "felt piano"], ["drums"]),
        ("You will score", L(52) - .2, ["crescendo", "strings climb step by step", "heartbeat drum"], ["resolution"]),
        ("Champions", W(53, "marque") - .1, ["enormous emotional climax on the first beat", "full orchestra", "tears of joy", "major key"], ["fade in", "dark"]),
        ("The airport", L(54) - .2, ["tender piano theme returns", "portuguese guitar", "soft strings"], SAD),
    ]),
    5: (L(55) - .5, L(67) + .5, [
        ("An old video", L(55) - .5, ["soft electric piano", "nostalgic", "suspended"], ["drums", "loud"]),
        ("My father is proud", L(56) + 1.2, ["emotional release", "warm strings rise", "piano"], ["dark", "drums"]),
        ("A dinner", L(58) - .3, ["gentle waltz on felt piano", "hope", "portuguese guitar"], ["dark", "drums"]),
        ("The ashes", L(60) - .3, ["deep grief", "solo cello", "very slow", "almost silence"], SAD),
        ("They say it is over", L(61) - .2, ["low strings", "pulse begins", "defiant", "drums grow"], ["happy"]),
        ("Six World Cups", L(63) - .2, ["victorious", "big drums", "strings"], ["quiet"]),
        ("The last shirt", L(64) - .2, ["the energy falls", "sombre noble strings", "slow farewell"], ["triumphant", "fast"]),
    ]),
    6: (L(67) - .5, END, [
        ("One door is left", L(67) - .5, ["low drone", "three soft low knocks like on a door", "mystery", "the first piano theme returns"], ["loud"]),
        ("She tries to come closer", L(70) - .2, ["tender tension", "strings ostinato", "slowly building"], ["happy", "drums"]),
        ("Now it is her", L(72) - .2, ["suspended", "single held string note", "heartbeat"], ["melody", "drums"]),
        ("The embrace", W(74, "Et il la") - .3, ["huge emotional swell on the first beat", "full warm strings", "major key", "tears of joy"], ["dark", "fade in"]),
        ("Nine hundred and ninety two", L(76) - .3, ["steady pulse", "determined strings", "light drums"], ["sad"]),
        ("All the doors close", L(77) - .4, ["the first simple piano theme", "strings thin out little by little"], ["drums", "loud"]),
        ("One yellow light", E(78) + .3, ["final warm swell", "solo piano then strings", "one last sustained piano chord"], ["abrupt end", "dark"]),
    ]),
}


def make(job):
    m, k, out = job; a, b, secs = MORCEAUX[m]; f = out / f"m{m}_{k}.mp3"
    if f.exists(): return f"{f.name} existe déjà"
    cuts = [round((s[1] - a) * 1000) for s in secs] + [round((b - a) * 1000)]; assert min(y - x for x, y in zip(cuts, cuts[1:])) >= 3000, (m, cuts)
    plan = {"positive_global_styles": ["instrumental cinematic documentary score", "emotional", "felt piano, warm strings, deep soft percussion", "light portuguese fado colour", "D minor to D major", "90 bpm", "leaves room for a narrator"],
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
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(make, [(m, k, out) for k in range(1, a.versions + 1) for m in a.morceaux]): print(r, flush=True)
