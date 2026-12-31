#!/usr/bin/env python3
"""Generate score.ttl for "Plaza Wobble" v3.

A tune is a list of (key, start_in_steps, length_in_steps) events.
Lanes group events of the same key and length, so lengths and lanes
come out right. The script checks every long note (length >= 4 steps,
one beat) against the chord it is held on: such a note must be a tone
of that chord. Shorter notes (quavers and semiquavers) are passing
notes and are not checked.

16 steps to a bar. A pattern's chords come from its progression, one
chord a bar, counted from the first bar of the section.
"""

CHORDS = {
    "Am": (33, "57 60 64"),
    "F":  (41, "53 57 60"),
    "C":  (36, "48 52 55"),
    "G":  (43, "55 59 62"),
    "Dm": (38, "50 53 57"),
    "E":  (40, "52 56 59"),
    "A":  (33, "57 61 64"),
}

PROG16 = ["Am", "Am", "E", "E", "E", "E", "Am", "Am",
          "Dm", "Dm", "Am", "Am", "E", "E", "Am", "A"]
PROG8 = PROG16[:8]
DROP1 = ["Am", "F", "E", "Am"]
INTERLUDE = ["Dm", "G", "C", "F", "Dm", "Am", "E", "Am"]


def pitch_classes(chord):
    return {int(t) % 12 for t in CHORDS[chord][1].split()}


def check_tune(name, chords, events, overrides=None):
    """Long notes (a beat or more) must be tones of their chord.
    overrides maps a start step to the chord that note is held on,
    for the flourish's closing chords (E, then Am) in the last bar."""
    for key, start, length in events:
        if length >= 4:
            chord = overrides.get(start, chords[start // 16]) if overrides else chords[start // 16]
            assert key % 12 in pitch_classes(chord), (
                f"{name}: key {key} at step {start} (len {length}) "
                f"is not a tone of {chord}")


def steps_string(starts, bars, accents=None):
    """16 steps a bar, groups of four separated by '|'."""
    chars = ["."] * (bars * 16)
    for s in starts:
        chars[s] = "X" if accents and s in accents else "x"
    out = []
    for i, c in enumerate(chars):
        if i and i % 4 == 0:
            out.append("|")
        out.append(c)
    return "".join(out)


def lane_lines(ident, lanes):
    """lanes: list of (key_or_voice, starts, length, extra_dict)."""
    parts = []
    for ident_key, starts, length, extra in lanes:
        fields = []
        if isinstance(ident_key, int):
            fields.append(f"val:key {ident_key}")
        else:
            fields.append(f'val:voice "{ident_key}"')
        fields.append(f'val:steps "{steps_string(starts, len(lanes_bars[ident]))}"')
        fields.append(f"val:length {length}")
        for k, v in extra.items():
            fields.append(f"val:{k} {v}")
        parts.append("[ " + " ; ".join(fields) + " ]")
    return parts


# ---------------------------------------------------------------- tunes
# Each tune: pattern name -> (bars, chord list for the pattern's bars,
#                             list of (key, start, length) events)
# Two lanes of notes at once, a third apart, in the trumpet tunes.

TUNES = {}

# Tune A, bars 1-4: Am Am E E. Upper line in arches by step, second
# lane a third or fourth below; long held note in bar 3, rest of
# half a bar after bars 2 and 4.
TUNES["tune-a1"] = (4, ["Am", "Am", "E", "E"], [
    # bar 1: arch up by step to 69, hold it, then down
    (76, 0, 2), (72, 0, 2), (77, 2, 2), (74, 2, 2),
    (79, 4, 2), (76, 4, 2), (81, 6, 2), (76, 6, 2),
    (81, 8, 3), (76, 8, 3), (79, 11, 1), (76, 11, 1),
    (81, 12, 4), (76, 12, 4),
    # bar 2: first half only, then half a bar's rest
    (81, 16, 4), (76, 16, 4), (81, 20, 4), (76, 20, 4),
    # bar 3: a long held note, G sharp over E
    (80, 32, 12), (76, 32, 12), (83, 44, 4), (80, 44, 4),
    # bar 4: first half only, then half a bar's rest
    (83, 48, 4), (80, 48, 4), (80, 52, 4), (76, 52, 4),
])

# Tune A, bars 5-8: E E Am Am. Dotted figure in bar 5 (a different
# rhythm from bar 1), rest after bar 6, long held note in bar 7.
TUNES["tune-a2"] = (4, ["E", "E", "Am", "Am"], [
    (76, 0, 3), (72, 0, 3), (77, 3, 1), (74, 3, 1),
    (80, 4, 4), (76, 4, 4), (83, 8, 4), (80, 8, 4),
    (80, 12, 4), (76, 12, 4),
    # bar 6: first half only, then half a bar's rest
    (80, 16, 4), (76, 16, 4), (76, 20, 4), (71, 20, 4),
    # bar 7: a long held note
    (69, 32, 12), (64, 32, 12), (72, 44, 4), (69, 44, 4),
    # bar 8: arch up by step in chord tones, then down
    (64, 48, 4), (60, 48, 4), (69, 52, 4), (64, 52, 4),
    (72, 56, 4), (69, 56, 4), (69, 60, 4), (64, 60, 4),
])

# Tune B, bars 9-12: Dm Dm Am Am, higher. Upper line in arches by
# step, second lane a third or fourth below; long held note in bar 3.
TUNES["tune-b1"] = (4, ["Dm", "Dm", "Am", "Am"], [
    # bar 1: arch up by step to 71, hold it, then down
    (77, 0, 2), (74, 0, 2), (79, 2, 2), (76, 2, 2),
    (81, 4, 2), (77, 4, 2), (83, 6, 2), (79, 6, 2),
    (83, 8, 3), (79, 8, 3), (81, 11, 1), (77, 11, 1),
    (81, 12, 4), (77, 12, 4),
    # bar 2: quavers by step
    (81, 16, 2), (77, 16, 2), (83, 18, 2), (79, 18, 2),
    (81, 20, 2), (77, 20, 2), (79, 22, 2), (76, 22, 2),
    (81, 24, 2), (77, 24, 2), (83, 26, 2), (79, 26, 2),
    (81, 28, 4), (77, 28, 4),
    # bar 3: a long held note
    (84, 32, 12), (81, 32, 12), (81, 44, 4), (76, 44, 4),
    # bar 4: arch up by step in chord tones, then down
    (81, 48, 4), (76, 48, 4), (84, 52, 4), (81, 52, 4),
    (88, 56, 4), (84, 56, 4), (84, 60, 4), (81, 60, 4),
])

# Tune B, bars 13-16: E E Am A, higher still, ending held on the
# A major third 81 with 85 for the last bar.
TUNES["tune-b2"] = (4, ["E", "E", "Am", "A"], [
    # bar 1: arch up to B, then down
    (76, 0, 4), (71, 0, 4), (80, 4, 4), (76, 4, 4),
    (83, 8, 4), (80, 8, 4), (80, 12, 4), (76, 12, 4),
    # bar 2: arch up to B, then down
    (80, 16, 4), (76, 16, 4), (83, 20, 4), (80, 20, 4),
    (80, 24, 4), (76, 24, 4), (76, 28, 4), (71, 28, 4),
    # bar 3: a long held note
    (81, 32, 12), (76, 32, 12), (84, 44, 4), (81, 44, 4),
    # bar 4: held A major third, 81 with 85, for the whole bar
    (85, 48, 16), (81, 48, 16),
])

# Violin answers: runs of quavers moving by step, lying in the
# trumpets' rests (the second halves of bars 2, 4 and 6).
TUNES["violin-a1"] = (4, ["Am", "Am", "E", "E"], [
    (69, 24, 2), (71, 26, 2), (72, 28, 2), (74, 30, 2),
    (74, 56, 2), (72, 58, 2), (71, 60, 2), (69, 62, 2),
])
TUNES["violin-a2"] = (4, ["E", "E", "Am", "Am"], [
    # In the trumpets' rest in bar 6: a run up by step.
    (76, 24, 2), (77, 26, 2), (79, 28, 2), (81, 30, 2),
    # In the second half of bar 7, under the held note: a run down.
    (76, 40, 2), (74, 42, 2), (72, 44, 2), (71, 46, 2),
    # Bar 8: a run up to the top, then down.
    (72, 48, 2), (74, 50, 2), (76, 52, 2), (77, 54, 2),
    (76, 56, 2), (74, 58, 2), (72, 60, 2), (69, 62, 2),
])

# The sad violin tune, 8 bars: Dm G C F Dm Am E Am. It climbs to
# its highest note (86) in bar 5 and comes down by step to A.
TUNES["violin-sad"] = (8, INTERLUDE, [
    (65, 0, 8), (69, 8, 8),
    (71, 16, 8), (74, 24, 8),
    (76, 32, 8), (79, 40, 8),
    (77, 48, 8), (81, 56, 8),
    (81, 64, 8), (86, 72, 8),
    (84, 80, 8), (81, 88, 4), (79, 92, 2), (77, 94, 2),
    (76, 96, 8), (74, 104, 2), (72, 106, 2), (71, 108, 2), (69, 110, 2),
    (69, 112, 16),
])

# The solo trumpet, 4 bars: a long note, a quick turn, a rest, and
# a slow climb ending on a held E.
TUNES["trumpet-solo"] = (4, ["Am", "Am", "E", "E"], [
    (69, 0, 16),
    (71, 16, 2), (72, 18, 2), (71, 20, 2), (69, 22, 2),
    (76, 32, 8), (80, 40, 4), (83, 44, 4),
    (80, 48, 8), (76, 56, 8),
])

# Drop-1 calls: 8 bars, calls in bars 1, 3, 5 and 7, rests in the
# others. Four phrases growing from the first, the fourth the
# highest; the chords are Am, E, Am, E and no G sharp in the Am bars.
TUNES["drop1-call"] = (8, ["Am", "F", "E", "Am", "Am", "F", "E", "Am"], [
    # bar 1 (Am): first phrase
    (69, 0, 4), (64, 4, 4), (69, 8, 4), (69, 12, 4),
    # bar 3 (E): higher, a little longer
    (76, 32, 4), (71, 36, 4), (80, 40, 4), (83, 44, 4),
    # bar 5 (Am): higher, longer, no G sharp
    (72, 64, 4), (69, 68, 4), (76, 72, 4), (72, 76, 4),
    # bar 7 (E): highest, with a final run up
    (76, 96, 4), (80, 100, 4), (83, 104, 4), (88, 108, 4),
])

# Flourish, 2 bars: the run down the A minor scale in semiquavers,
# then the closing chords (E, then Am) and silence. The two chords
# are the mariachi ending, so the E chord is written out, not taken
# from the progression.
TUNES["flourish"] = (2, ["Am", "Am"], [
    # bar 1: the run down the A minor scale
    (81, 0, 1), (79, 1, 1), (77, 2, 1), (76, 3, 1),
    (74, 4, 1), (72, 5, 1), (71, 6, 1), (69, 7, 1),
    (67, 8, 1), (65, 9, 1), (64, 10, 1), (62, 11, 1),
    (60, 12, 1), (59, 13, 1), (57, 14, 1), (55, 15, 1),
    # bar 2: E, then Am, then silence
    (76, 16, 4), (80, 16, 4), (83, 16, 4),
    (69, 24, 4), (72, 24, 4), (76, 24, 4),
])

# ---------------------------------------------------------------- voices
# Voice patterns: (name, bars, lanes). A lane is (voice, starts,
# length, extra). Voice "root" takes the chord root, "chord" the
# chord tones; the progression on the play decides which chord.

VOICE_PATTERNS = {}

# Mariachi son: quavers with accents crossing the beat, two bars
# that differ. The accents (X) fall off the beat in both bars.
VOICE_PATTERNS["vihuela-strum"] = (2, [
    ("chord", [0, 2, 4, 6, 8, 10, 12, 14, 18, 20, 22, 26, 28, 31], 2,
     {"velocity": 80, "accents": {2, 10, 18, 26}}),
])
VOICE_PATTERNS["vihuela-strum-2"] = (1, [
    ("chord", [4, 13], 2, {"velocity": 78}),
])
VOICE_PATTERNS["vihuela-chop"] = (1, [
    ("chord", [6, 14], 2, {"velocity": 82}),
])
VOICE_PATTERNS["guitarron-bass-2"] = (1, [
    ("root", [0, 8, 13], 6, {"velocity": 96}),
])
VOICE_PATTERNS["guitarron-bass"] = (1, [
    ("root", [0, 8], 6, {"velocity": 96}),
    ("root", [14], 2, {"octave": 1, "velocity": 80}),
])
VOICE_PATTERNS["held-chords"] = (1, [
    ("chord", [0], 14, {"gate": 0.96, "velocity": 64}),
])
VOICE_PATTERNS["wobble-creep"] = (1, [
    ("root", [0], 12, {"velocity": 90}),
])

# Drop-1 answer: 4 bars, one low note through bar 1, quietly, then
# the big wobbles in bar 2, and the rhythm in bar 4 different from
# bar 2.
VOICE_PATTERNS["drop1-answer"] = (4, [
    ("root", [0], 16, {"velocity": 55}),
    ("root", [16], 8, {"velocity": 100}),
    ("root", [24], 4, {"velocity": 95}),
    ("root", [28, 30], 2, {"velocity": 90}),
    ("root", [32], 8, {"velocity": 100}),
    ("root", [40, 44], 4, {"velocity": 95}),
    ("root", [48], 12, {"velocity": 100}),
])

# Drop-2 bass: long notes of one to three beats, with short stabs,
# all from the chord root, never above key 48 (roots only).
VOICE_PATTERNS["wobble-drop-2"] = (4, [
    ("root", [0, 32], 12, {"velocity": 100}),
    ("root", [16, 24, 48], 8, {"velocity": 100}),
    ("root", [12, 44, 56], 4, {"velocity": 95}),
    ("root", [60, 62], 2, {"velocity": 90}),
])

# Drums (fixed keys).
DRUM_PATTERNS = {
    "dubstep-beat": (1, [
        (36, [0], None, {"velocity": 108}),
        (38, [8], None, {"velocity": 104}),
        (42, [2, 6, 10, 14], None, {"velocity": 46}),
    ]),
    "dubstep-lift": (1, [
        (36, [0, 6, 14], None, {"velocity": 108}),
        (38, [8], None, {"velocity": 106}),
        (42, [0, 2, 4, 6, 8, 10, 12, 14], None, {"velocity": 54}),
        (46, [12], None, {"velocity": 58}),
    ]),
}

# ---------------------------------------------------------------- plays
# (section, part, pattern, fromBar, toBar, progression or None)
P16 = " ".join(PROG16)
P8 = " ".join(PROG8)
PD1 = " ".join(DROP1)
PINT = " ".join(INTERLUDE)

PLAYS = []
def play(section, part, pattern, prog, from_bar=None, to_bar=None):
    PLAYS.append((section, part, pattern, from_bar, to_bar, prog))

for part, pat in [("vihuela", "vihuela-strum"), ("guitarron", "guitarron-bass")]:
    play("plaza", part, pat, P16)
play("plaza", "trumpets", "tune-a1", P16, 1, 4)
play("plaza", "trumpets", "tune-a2", P16, 5, 8)
play("plaza", "trumpets", "tune-b1", P16, 9, 12)
play("plaza", "trumpets", "tune-b2", P16, 13, 16)
play("plaza", "violins", "violin-a1", P16, 1, 4)
play("plaza", "violins", "violin-a2", P16, 5, 8)

play("plaza-2", "vihuela", "vihuela-strum-2", P8)
play("plaza-2", "guitarron", "guitarron-bass-2", P8)
play("plaza-2", "trumpets", "tune-a1", P8, 1, 4)
play("plaza-2", "trumpets", "tune-a2", P8, 5, 8)
play("plaza-2", "violins", "violin-a1", P8, 1, 4)
play("plaza-2", "violins", "violin-a2", P8, 5, 8)

play("creep", "vihuela", "vihuela-strum", P8)
play("creep", "guitarron", "guitarron-bass", P8)
play("creep", "trumpets", "tune-a1", P8, 1, 4)
play("creep", "trumpets", "tune-a2", P8, 5, 8)
play("creep", "violins", "violin-a1", P8, 1, 4)
play("creep", "violins", "violin-a2", P8, 5, 8)
play("creep", "wobble", "wobble-creep", P8)

play("solo", "trumpets", "trumpet-solo", None)

play("drop-1", "drums", "dubstep-beat", PD1)
play("drop-1", "wobble", "drop1-answer", PD1)
play("drop-1", "trumpets", "drop1-call", PD1)
play("drop-1", "vihuela", "vihuela-chop", PD1)
play("drop-1", "guitarron", "guitarron-bass", PD1)

play("interlude", "violins", "violin-sad", PINT)
play("interlude", "guitarron", "guitarron-bass", PINT)
play("interlude", "vihuela", "held-chords", PINT)

play("drop-2", "drums", "dubstep-lift", P16)
play("drop-2", "wobble", "wobble-drop-2", P16)
play("drop-2", "trumpets", "tune-a1", P16, 1, 4)
play("drop-2", "trumpets", "tune-a2", P16, 5, 8)
play("drop-2", "trumpets", "tune-b1", P16, 9, 12)
play("drop-2", "trumpets", "tune-b2", P16, 13, 16)
play("drop-2", "trumpets", "tune-a1", P16, 17, 20)
play("drop-2", "trumpets", "tune-a2", P16, 21, 24)
play("drop-2", "trumpets", "tune-b1", P16, 25, 28)
play("drop-2", "trumpets", "tune-b2", P16, 29, 32)
play("drop-2", "violins", "violin-a1", P16, 1, 4)
play("drop-2", "violins", "violin-a2", P16, 5, 8)
play("drop-2", "violins", "violin-a1", P16, 17, 20)
play("drop-2", "violins", "violin-a2", P16, 21, 24)
play("drop-2", "vihuela", "vihuela-chop", P16)
play("drop-2", "guitarron", "guitarron-bass", P16)

play("outro", "vihuela", "vihuela-strum", P8, 1, 6)
play("outro", "guitarron", "guitarron-bass", P8, 1, 6)
play("outro", "trumpets", "tune-a1", P8, 1, 4)
play("outro", "violins", "violin-a1", P8, 1, 4)
play("outro", "trumpets", "tune-a2", P8, 5, 6)
play("outro", "violins", "violin-a2", P8, 5, 6)
play("outro", "trumpets", "flourish", P8, 7, 8)
play("outro", "violins", "flourish", P8, 7, 8)
play("outro", "vihuela", "ending-chords", P8, 8, 8)
play("outro", "guitarron", "ending-guitarron", P8, 8, 8)

# The ending chords, played by the whole band in the last bar: the
# fast run down the A minor scale is in the flourish in bar 7; here
# the two short chords (E, then Am) and silence. The chords are
# written out as keys, not taken from the progression. The vihuela
# plays them as written; the guitarron takes one note each, one
# octave below the lowest tone.
VOICE_PATTERNS["ending-chords"] = (1, [
    (52, [0], 4, {"gate": 0.96, "velocity": 64}),
    (56, [0], 4, {"gate": 0.96, "velocity": 64}),
    (59, [0], 4, {"gate": 0.96, "velocity": 64}),
    (64, [0], 4, {"gate": 0.96, "velocity": 64}),
    (57, [8], 4, {"gate": 0.96, "velocity": 64}),
    (60, [8], 4, {"gate": 0.96, "velocity": 64}),
    (64, [8], 4, {"gate": 0.96, "velocity": 64}),
])
VOICE_PATTERNS["ending-guitarron"] = (1, [
    (40, [0], 4, {"gate": 0.96, "velocity": 64}),
    (33, [8], 4, {"gate": 0.96, "velocity": 64}),
])

# ---------------------------------------------------------------- checks
for name, (bars, chords, events) in TUNES.items():
    overrides = {16: "E", 24: "Am"} if name == "flourish" else None
    check_tune(name, chords, events, overrides)
    for key, start, length in events:
        assert start + length <= bars * 16, f"{name}: note overruns pattern"

used = {p[2] for p in PLAYS}
for name in list(TUNES) + list(VOICE_PATTERNS) + list(DRUM_PATTERNS):
    assert name in used, f"pattern {name} is defined but no play uses it"

# Every note of every part, with its transposition, within the part's
# range. Voice lanes take the chord of their bar: "root" takes the
# root, "chord" every tone, with val:octave and val:transpose
# applied. Key lanes and drum keys are fixed.
RANGES = {
    "trumpets": (55, 88), "violins": (55, 88),
    "vihuela": (45, 76), "guitarron": (28, 57),
    "wobble": (24, 48),
}
SECTION_BARS = {"plaza": 16, "plaza-2": 8, "creep": 8, "solo": 4,
                "drop-1": 16, "interlude": 16, "drop-2": 32,
                "outro": 8}


def play_keys(part, pattern, prog, from_bar, to_bar):
    """The sounding keys of one play, expanded over its bars."""
    keys = []
    if pattern in TUNES:
        bars, _, events = TUNES[pattern]
        keys.extend(k for k, _, _ in events)
    elif pattern in VOICE_PATTERNS:
        bars, lanes = VOICE_PATTERNS[pattern]
        prog_chords = prog.split() if prog else []
        first = (from_bar or 1) - 1
        for bar in range(first, (to_bar or first + bars) - 1 + 1):
            chord = prog_chords[(bar % len(prog_chords))] if prog_chords else None
            for ident, starts, _, extra in lanes:
                shift = 12 * extra.get("octave", 0) + extra.get("transpose", 0)
                if isinstance(ident, int):
                    keys.append(ident + shift)
                elif ident == "root":
                    keys.append(CHORDS[chord][0] + shift)
                elif ident == "chord":
                    keys.extend(int(t) + shift
                                for t in CHORDS[chord][1].split())
                else:
                    raise AssertionError(f"unknown voice {ident!r}")
    elif pattern in DRUM_PATTERNS:
        bars, lanes = DRUM_PATTERNS[pattern]
        for ident, starts, _, extra in lanes:
            keys.append(ident + 12 * extra.get("octave", 0)
                        + extra.get("transpose", 0))
    else:
        raise AssertionError(f"unknown pattern {pattern!r}")
    return keys


for section, part, pattern, fb, tb, prog in PLAYS:
    if part not in RANGES:
        continue
    lo, hi = RANGES[part]
    for key in play_keys(part, pattern, prog, fb, tb):
        assert lo <= key <= hi, (
            f"{section}/{part}/{pattern}: key {key} outside "
            f"{lo} to {hi}")

# ---------------------------------------------------------------- emit

def tune_lanes(events, bars):
    groups = {}
    for key, start, length in events:
        groups.setdefault((key, length), []).append(start)
    lanes = []
    for (key, length), starts in sorted(groups.items()):
        lanes.append((key, sorted(starts), length, {}))
    return lanes


def emit_pattern(name, bars, lanes):
    rendered = []
    for ident_key, starts, length, extra in lanes:
        if isinstance(ident_key, int):
            head = f"val:key {ident_key}"
        else:
            head = f'val:voice "{ident_key}"'
        accents = extra.pop("accents", None)
        fields = [head, f'val:steps "{steps_string(starts, bars, accents)}"']
        if length is not None:
            fields.append(f"val:length {length}")
        for k, v in extra.items():
            fields.append(f"val:{k} {v}")
        rendered.append("    [ " + " ; ".join(fields) + " ]")
    if bars > 1:
        out = f":{name} a val:Pattern ; val:bars {bars} ; val:hasLane"
    else:
        out = f":{name} a val:Pattern ; val:hasLane"
    out += "\n" + rendered[0]
    for r in rendered[1:]:
        out += " ,\n" + r
    return out + " ."


out = []
out.append('# score.ttl')
out.append('#')
out.append('# "Plaza Wobble": the notes, as chords, patterns and a plan of who')
out.append('# plays what where. Every pattern here is in 4/4 with sixteen steps')
out.append('# to a bar: x is a hit, X an accented hit, . a rest, and | is only')
out.append('# there for the eye. Generated by make_score.py.')
out.append('')
out.append('@prefix val:  <http://purl.org/stuff/valis/> .')
out.append('@prefix :     <urn:song:plaza-wobble-score#> .')
out.append('')
all_patterns = list(VOICE_PATTERNS) + list(TUNES) + list(DRUM_PATTERNS)
out.append(':score a val:Score ; val:seed 1 ;')
out.append('    val:hasChord ' + " , ".join(f":{c}" for c in CHORDS) + ' ;')
out.append('    val:hasPattern ' + " , ".join(f":{p}" for p in all_patterns) + ' ;')
out.append('    val:hasFeel :drums-feel , :wobble-feel , :trumpets-feel , '
           ':violins-feel , :vihuela-feel , :guitarron-feel ;')
out.append('    val:hasFill :drums-ghosts ;')
out.append('    val:progression "Am Am E E E E Am Am Dm Dm Am Am E E Am A" ;')
out.append('    val:hasPlay ' + " , ".join(f":p{i+1}" for i in range(len(PLAYS))) + ' .')
out.append('')
out.append('# Chords: the root is for the bass, the tones are the voicing, as')
out.append('# MIDI keys (60 is middle C).')
for name, (root, tones) in CHORDS.items():
    out.append(f':{name} a val:Chord ; val:root {root} ; val:tones "{tones}" .')
out.append('')
out.append('# Vihuela: the mariachi son, quavers with accents crossing the beat,')
out.append('# two bars that differ; a sparser variant for plaza-2; chopping in')
out.append('# the drops; held chords in the interlude.')
for name in ["vihuela-strum", "vihuela-strum-2", "vihuela-chop",
             "held-chords"]:
    bars, lanes = VOICE_PATTERNS[name]
    out.append(emit_pattern(name, bars, lanes))
out.append('')
out.append('# Guitarron: the bass, root on 1 and 3 with an octave answer;')
out.append('# in plaza-2 it walks to the and of 3 instead.')
for name in ["guitarron-bass", "guitarron-bass-2"]:
    bars, lanes = VOICE_PATTERNS[name]
    out.append(emit_pattern(name, bars, lanes))
out.append('')
out.append('# Wobble bass: creeping in under the band; in drop-1 one low note')
out.append('# through bar 1 and big wobbles in bar 2; in drop-2 long notes of')
out.append('# one to three beats with stabs, all from the chord root.')
for name in ["wobble-creep", "drop1-answer", "wobble-drop-2"]:
    bars, lanes = VOICE_PATTERNS[name]
    out.append(emit_pattern(name, bars, lanes))
out.append('')
out.append('# The ending chords: E, then Am, then silence, in the last bar.')
bars, lanes = VOICE_PATTERNS["ending-chords"]
out.append(emit_pattern("ending-chords", bars, lanes))
bars, lanes = VOICE_PATTERNS["ending-guitarron"]
out.append(emit_pattern("ending-guitarron", bars, lanes))
out.append('')
out.append('# The tunes: two lanes at once, a third apart, G sharp over E.')
for name in ["tune-a1", "tune-a2", "tune-b1", "tune-b2"]:
    bars, chords, events = TUNES[name]
    out.append(emit_pattern(name, bars, tune_lanes(events, bars)))
out.append('')
out.append('# Violin answers: runs of quavers moving by step, in the rests.')
for name in ["violin-a1", "violin-a2"]:
    bars, chords, events = TUNES[name]
    out.append(emit_pattern(name, bars, tune_lanes(events, bars)))
out.append('')
out.append('# The sad violin tune: climbs to 86 in bar 5 and comes down by')
out.append('# step to A.')
bars, chords, events = TUNES["violin-sad"]
out.append(emit_pattern("violin-sad", bars, tune_lanes(events, bars)))
out.append('')
out.append('# The solo trumpet: a long note, a quick turn, a rest, a slow')
out.append('# climb ending on a held E.')
bars, chords, events = TUNES["trumpet-solo"]
out.append(emit_pattern("trumpet-solo", bars, tune_lanes(events, bars)))
out.append('')
out.append('# The drop-1 call: proud phrases in bar 1, rest in bar 2.')
bars, chords, events = TUNES["drop1-call"]
out.append(emit_pattern("drop1-call", bars, tune_lanes(events, bars)))
out.append('')
out.append('# The flourish: the run down the A minor scale, then two')
out.append('# short chords (E, then Am) and silence.')
bars, chords, events = TUNES["flourish"]
out.append(emit_pattern("flourish", bars, tune_lanes(events, bars)))
out.append('')
out.append('# Drums: 36 kick, 38 snare, 42 closed hat, 46 open hat.')
for name in ["dubstep-beat", "dubstep-lift"]:
    bars, lanes = DRUM_PATTERNS[name]
    out.append(emit_pattern(name, bars, lanes))
out.append('')
out.append('# How loosely each part is played')
out.append(':drums-feel     a val:Feel ; val:part "drums"     ; val:timing 4 ; val:velocity 5 ; val:swing 0.5 .')
out.append(':wobble-feel    a val:Feel ; val:part "wobble"    ; val:timing 5 ; val:velocity 4 .')
out.append(':trumpets-feel  a val:Feel ; val:part "trumpets"  ; val:timing 8 ; val:velocity 6 .')
out.append(':violins-feel   a val:Feel ; val:part "violins"   ; val:timing 8 ; val:velocity 6 .')
out.append(':vihuela-feel   a val:Feel ; val:part "vihuela"   ; val:timing 7 ; val:velocity 6 .')
out.append(':guitarron-feel a val:Feel ; val:part "guitarron" ; val:timing 5 ; val:velocity 4 .')
out.append('')
out.append('# Quiet hits between those of the kit\'s patterns, in every second')
out.append('# bar of drop-2.')
out.append(':drums-ghosts a val:Fill ; val:part "drums" ; val:section "drop-2" ; val:every 2 ; val:amount 0.25 ; val:vary true .')
out.append('')
out.append('# The plan: which part plays which pattern in which section. This')
out.append('# is the arrangement. val:progression is one chord a bar from the')
out.append('# first bar of the section, repeated if it is short; val:fromBar')
out.append('# and val:toBar are the bars of the section a play covers.')
for i, (section, part, pattern, fb, tb, prog) in enumerate(PLAYS):
    line = f':p{i+1}  a val:Play ; val:section "{section}" ; val:part "{part}" ; val:pattern :{pattern}'
    if fb is not None:
        line += f' ; val:fromBar {fb} ; val:toBar {tb}'
    if prog is not None:
        line += f' ; val:progression "{prog}"'
    line += ' .'
    out.append(line)

with open("score.ttl", "w") as f:
    f.write("\n".join(out) + "\n")
print(f"wrote score.ttl: {len(PLAYS)} plays, {len(all_patterns)} patterns")
