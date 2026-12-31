# scripts/skylight/make.py
#
# "Skylight": a short instrumental in A minor at 80 bpm, made to try the two outside sources of sound in one song:
#
#   samples/kalimba-a3-659909.wav    a kalimba note from Freesound (CC0), pitched across two octaves by a val:Sampler
#   samples/rain-skylight-346641.wav rain on a skylight from Freesound (CC BY, InspectorJ), played as it was recorded
#   genie/violin-s7-4.genie          the lead: Downspout's Genie, a violin model bred with genie_breed (seed 7, distance
#                                    0.35, the fourth and darkest variant), rendered through Transmission
#   dub-bass.ttl, quadra-strings.ttl the sub and the pad, Valis circuits
#
#   python3 make.py genie | circuits | song | score | render | check | mix (--version=vN)
#   With no argument: circuits, song, score, render, check, mix. `genie` breeds the presets again (the same seed gives
#   the same files). The samples are kept in the repository with their credit records; they came from the freesound
#   MCP server's fetch_sound (ids 659909 and 346641).
#
# The lead needs Transmission and its native addon (TRANSMISSION_NATIVE_ADDON) and Genie installed in ~/.vst3.
import json, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VALIS = os.environ.get("VALIS", os.path.expanduser("~/github/valis"))
DOWNSPOUT = os.environ.get("DOWNSPOUT", os.path.expanduser("~/github/downspout"))
sys.path.insert(0, os.path.join(VALIS, "scripts", "song"))
import midiw, songlib

ART = os.path.normpath(os.path.join(HERE, "..", "..", "artifacts", "skylight"))
SONG = os.path.join(ART, "song.ttl")
BPM = 80
SECTIONS = [("rain", 4), ("verse", 8), ("song", 8), ("coda", 4)]
BARS = sum(n for _, n in SECTIONS)

KALIMBA = "kalimba-a3-659909"      # A3, measured at +0.5 cent by valis-shot
RAIN = "rain-skylight-346641"
LEAD_PRESET = "genie/violin-s7-4.genie"

# chord: (sub root, pad voicing, kalimba tones between E3 and E5)
CH = {
    "Am": (33, (57, 60, 64), (57, 60, 64, 69, 72, 76)),
    "F":  (29, (57, 60, 65), (53, 57, 60, 65, 69, 72)),
    "C":  (36, (55, 60, 64), (55, 60, 64, 67, 72, 76)),
    "G":  (31, (55, 59, 62), (55, 59, 62, 67, 71, 74)),
}
PROG = ["Am", "F", "C", "G"]
CODA = ["Am", "F", "G", "Am"]

E4, G4, A4, B4, C5, D5, E5, F5, G5 = 64, 67, 69, 71, 72, 74, 76, 77, 79
# the tune, bar by bar, as (beat in the bar, length in beats, note)
TUNE = [[(0, 2, E5), (2, 1, D5), (3, 1, C5)], [(0, 3, A4), (3, 1, C5)],
        [(0, 2, G4), (2, 1, E4), (3, 1, G4)], [(0, 4, D5)],
        [(0, 2, E5), (2, 1, G5), (3, 1, E5)], [(0, 2, F5), (2, 1, E5), (3, 1, C5)],
        [(0, 2, E5), (2, 1, D5), (3, 1, C5)], [(0, 2, B4), (2, 2, D5)]]
CODA_TUNE = [[(0, 2, C5), (2, 1, B4), (3, 1, A4)], [(0, 3, C5), (3, 1, A4)],
             [(0, 2, B4), (2, 2, D5)], [(0, 4, A4)]]

PARTS = [  # name, circuit, rms level dB where it plays, pan, highpass
    ("kalimba", "kalimba", -24, 0.25, 120),
    ("rainfall", "rain", -33, 0.0, 200),   # not "rain": that is a section, and one name for both mixes up their levels
    ("sub", "sub", -25, 0.0, 0),
    ("pad", "pad", -30, -0.15, 150),
]
LEAD = ("lead", -21, -0.1, 150)
RETURNS = [("kalimbahall", "kalimba", -31, -0.35), ("leadhall", "lead", -31, 0.3)]
SECTION_LEVEL = {"rain": -2.0, "verse": 0.0, "song": 1.0, "coda": -1.0}


def sha256(name):
    return json.load(open(os.path.join(ART, "samples", name + ".json")))["sha256"]


def breed_genie():
    tool = os.path.join(DOWNSPOUT, "build-release", "plugins", "genie", "genie_breed")
    out = os.path.join(ART, "genie")
    subprocess.run([tool, "starter", "violin", "--out", out], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([tool, "breed", os.path.join(out, "violin.genie"), "--out", out, "--seed", "7", "--distance", "0.35"],
                   check=True, stdout=subprocess.DEVNULL)
    print("genie: violin.genie and violin-s7-1..4 in", out)


def sampler_circuit(title, comment, zones, release):
    return """# circuits/%s.ttl
#
# %s
# The file is named from the song's folder; Valis finds it there wherever the render is run from.

@prefix val:  <http://purl.org/stuff/valis/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix :     <urn:valis-artifacts:skylight-%s#> .

:circuit a val:Circuit ;
    rdfs:label "%s" ;
    val:element :sampler , :out ;
    val:arc :a .

:sampler a val:Sampler ;
    val:oneshot 1.0 ;
    val:release %s ;
    val:samples \"\"\"
        %s
    \"\"\" .

:out a val:Output .

:a a val:Arc ;
    val:from [ val:node :sampler ; val:port "out" ] ;
    val:to   [ val:node :out     ; val:port "in"  ] .
""" % (title, comment, title, title, release, zones)


def make_circuits():
    d = os.path.join(ART, "circuits")
    os.makedirs(d, exist_ok=True)
    for name, source in (("sub", "dub-bass"), ("pad", "quadra-strings"), ("reverb-return", "reverb-return")):
        ttl = open(os.path.join(VALIS, "circuits", source + ".ttl")).read()
        ttl = ttl.replace("# circuits/%s.ttl" % source, "# circuits/%s.ttl (a copy of %s for \"Skylight\")" % (name, source), 1)
        open(os.path.join(d, name + ".ttl"), "w").write(ttl)
    open(os.path.join(d, "kalimba.ttl"), "w").write(sampler_circuit(
        "kalimba", "One kalimba note from Freesound (\"Kalimba.wav\" by PanPiper5, CC0), played across two octaves.",
        "file=samples/%s.wav sha256=%s root=57 keys=0-127" % (KALIMBA, sha256(KALIMBA)), "400.0"))
    open(os.path.join(d, "rain.ttl"), "w").write(sampler_circuit(
        "rain", "Rain on a skylight from Freesound (\"Rain on Windows, Interior, B\" by InspectorJ, CC BY 4.0), at its own pitch.",
        "file=samples/%s.wav sha256=%s root=57 key=57" % (RAIN, sha256(RAIN)), "1500.0"))
    print("circuits: kalimba, rain, sub, pad, reverb-return")


def song_ttl():
    lines = ['# song.ttl', '#', '# "Skylight": the layout and the mix as data. The notes are in midi/; scripts/skylight/make.py writes both.', '',
             '@prefix val:  <http://purl.org/stuff/valis/> .', '@prefix :     <urn:valis-artifacts:skylight#> .', '',
             ':song a val:Song ;', '    val:title "Skylight" ;', '    val:tempo %d ;' % BPM, '    val:loudness -16 ;',
             '    val:tailSeconds 6 ;', '    val:fadeSeconds 5 ;', '    val:roomAmount 0.15 ;', '    val:roomDecay 0.5 ;',
             '    val:roomLowpass 6000 ;', '    val:drive 1.1 ;',
             '    val:hasSection ' + " , ".join(":" + n for n, _ in SECTIONS) + " ;",
             '    val:hasPart ' + " , ".join(":" + p[0] for p in PARTS + [LEAD]) + " ;",
             '    val:hasReturn ' + " , ".join(":" + r[0] for r in RETURNS) + " .", '']
    for i, (n, bars) in enumerate(SECTIONS, 1):
        lines.append(":%s a val:Section ; val:index %d ; val:bars %d ; val:level %s ." % (n, i, bars, SECTION_LEVEL[n]))
    lines.append("")
    for k, (name, circuit, level, pan, hp) in enumerate(PARTS, 1):
        lines.append(':%s a val:Part ; val:index %d ; val:circuit "circuits/%s.ttl" ; val:level %s ; val:pan %s ; val:highpass %s .'
                     % (name, k, circuit, level, pan, hp))
    name, level, pan, hp = LEAD
    lines.append(':%s a val:Part ; val:index %d ; val:plugin "genie" ; val:midi "midi/%s.mid" ;\n'
                 '    val:pluginSettingFile "sound=%s" ; val:pluginSetting "voices=1" ;\n'
                 '    val:level %s ; val:pan %s ; val:highpass %s .' % (name, len(PARTS) + 1, name, LEAD_PRESET, level, pan, hp))
    lines.append("")
    for i, (name, source, level, pan) in enumerate(RETURNS, 1):
        lines.append(':%s a val:Return ; val:index %d ; val:source :%s ; val:circuit "circuits/reverb-return.ttl" ; val:level %s ; val:pan %s .'
                     % (name, i, source, level, pan))
    open(SONG, "w").write("\n".join(lines) + "\n")
    print("song.ttl: %d bars, %.1f s" % (BARS, BARS * 4 * 60.0 / BPM))


def bars():
    """(section, bar of the section, bar of the song)"""
    at = 0
    for name, n in SECTIONS:
        for i in range(n):
            yield name, i, at
            at += 1


def score():
    rnd = random.Random(2026)
    notes = {p[0]: [] for p in PARTS + [LEAD]}

    def add(part, start, length, note, vel, gate=0.85, loose=0.01):
        start = max(0.0, start + rnd.uniform(-loose, loose))
        notes[part].append((start, length * gate, note, max(1, min(127, vel + rnd.randint(-6, 6)))))

    for sec, i, bar in bars():
        chord = CODA[i] if sec == "coda" else PROG[i % 4]
        root, pad, tones = CH[chord]
        b0 = bar * 4.0
        if bar % 8 == 0:   # the rain, 32 s long, laid again every 8 bars (24 s) so it never stops
            notes["rainfall"].append((b0, 8.0, 57, 90))
        if sec == "rain":  # the kalimba alone, a note a beat, climbing the chord
            for k in range(4):
                add("kalimba", b0 + k, 1.0, tones[(k + i) % 4], 70)
            continue
        # the kalimba in eighths, up and down the chord
        shape = [0, 2, 4, 3, 1, 3, 5, 2] if sec != "coda" else [0, 2, 4, 2, 1, 3, 2, 0]
        for k, t in enumerate(shape):
            add("kalimba", b0 + 0.5 * k, 0.5, tones[t], 82 if k % 2 == 0 else 66)
        add("sub", b0, 2.0, root, 96)
        add("sub", b0 + 2.0, 2.0, root + (7 if i % 2 else 12), 84)
        for n in pad:
            add("pad", b0, 4.0, n, 70, gate=0.97, loose=0.0)
        if sec in ("song", "coda"):
            for beat, length, n in (TUNE[i] if sec == "song" else CODA_TUNE[i]):
                add("lead", b0 + beat, length, n, 92, gate=0.92)

    os.makedirs(os.path.join(ART, "midi"), exist_ok=True)
    for part, ns in notes.items():
        midiw.write(os.path.join(ART, "midi", part + ".mid"), sorted(ns), BPM)
        print("%-8s %4d notes" % (part, len(ns)))


def render():
    # The lead first: kalimbahall and leadhall are returns, which read their source's wav.
    for p in songlib._run(["transmission", SONG])["parts"]:
        print("%-12s peak %.3f  %s" % (p["name"], p["peak"], p["wav"]))
    s = songlib.load(SONG)
    songlib.render(s)


def check():
    r = songlib.check(songlib.load(SONG))
    for p in r["problems"]:
        print("problem:", p)
    for w in r["warnings"]:
        print("warning:", w)
    for s in r["samples"]:
        print("sample: %s, %s, %s" % (s["file"], s.get("author", "?"), s.get("license", "no licence")))
    stems = songlib._run(["stems", SONG])
    print(json.dumps(stems, indent=1)[:3000])


def mix(version):
    songlib.mix(songlib.load(SONG), version=version, arc=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    version = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--version=")), "v1")
    steps = args or ["circuits", "song", "score", "render", "check", "mix"]
    for step in steps:
        {"genie": breed_genie, "circuits": make_circuits, "song": song_ttl, "score": score, "render": render,
         "check": check, "mix": lambda: mix(version)}[step]()
