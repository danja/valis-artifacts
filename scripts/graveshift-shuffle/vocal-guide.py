# scripts/graveshift-shuffle/vocal-guide.py
#
# A guide for the lyrics of "Graveshift Shuffle": one note per syllable, and a speech synthesiser singing the words on
# those notes, so that a singer can hear where each syllable goes. Writes, under artifacts/graveshift-shuffle/,
#   midi/vocal-guide.mid                         the notes, with each syllable as a MIDI lyric
#   wavs/vocal-guide.wav                         the voice alone, from bar 1, so that it lines up at the project start
#   mixes/graveshift-shuffle-with-guide.mp3      the voice over mixes/graveshift-shuffle-reaper-preview.mp3
#
#   python3 vocal-guide.py notes | voice | mix     (no argument: all three)
#
# "notes" needs Python only. "voice" needs the espeak-ng library (https://github.com/espeak-ng/espeak-ng), numpy, and
# pyworld (https://github.com/JeremyCCHsu/Python-Wrapper-for-World-Vocoder). "voice" and "mix" need ffmpeg.
#
# A token is  syllable/length/note.  The length is in sixteenths, sixteen to a bar. A hyphen at the end of a syllable
# joins it to the next one. Two notes with + between them are one syllable that slides, half the length on each.
# Every line is two bars, except in the bridge, where it is one. A line may be followed by | and a spelling for the speech.
import ctypes as C, os, re, struct, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.normpath(os.path.join(HERE, "..", "..", "artifacts", "graveshift-shuffle"))
MID, WAV = OUTDIR + "/midi/vocal-guide.mid", OUTDIR + "/wavs/vocal-guide.wav"
SONG = os.environ.get("SONG", OUTDIR + "/mixes/graveshift-shuffle-reaper-preview.mp3")
MIXED = OUTDIR + "/mixes/graveshift-shuffle-with-guide.mp3"
BPM, BARS = 140, 84
SIXTEENTH = 60.0 / BPM / 4
PPQ = 480
NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

# ---- the verses, over  E E | A A | E E | Bm A,  twice
VERSE_1 = [
    "Clock/4/E3 on/4/E3 when/4/G#3 the/4/F#3 church/4/E3 strikes/4/C#3 twelve/6/B2",
    "Hang/4/E3 my/4/E3 coat/4/A3 up/4/G#3 on/4/F#3 the/4/E3 nail/6/C#3",
    "Ket-/4/G#3 tle's/4/F#3 cold/4/E3 and/4/E3 so/4/G#3 am/4/F#3 I/6/E3",
    "Moon's/4/F#3 come/4/F#3 up/4/D3 all/4/D3 thin/4/E3 and/4/D3 pale/6/C#3",
    "Smith/4/B3 is/4/B3 stri-/4/G#3 king/4/G#3 up/4/F#3 the/4/F#3 fire/6/E3",
    "One/4/A3 for/4/A3 i-/4/B3 ron/4/A3 two/4/A3 for/4/G#3 steel/6/E3 | One for eye urn two for steel",
    "Sparks/4/B3 leap/4/B3 up/4/G#3 from/4/F#3 off/4/G#3 the/4/F#3 an-/4/E3 vil/3/E3",
    "Lit-/4/F#3 tle/4/F#3 stars/4/B3 a-/4/A3 bout/4/A3 his/4/F#3 heel/6/E3",
]
VERSE_2 = [
    "Wea-/4/E3 ver's/4/E3 wor-/4/G#3 king/4/F#3 by/4/E3 the/4/C#3 win-/4/B2 dow/3/B2",
    "Ne-/4/E3 ver/4/E3 stops/4/A3 to/4/G#3 lift/4/F#3 her/4/E3 head/6/C#3",
    "For-/4/G#3 ty/4/F#3 threads/4/E3 lie/4/E3 on/4/G#3 the/4/F#3 loom/6/E3",
    "One/4/F#3 for/4/F#3 ev-/4/D3 ery/4/D3 word/4/E3 un-/4/D3 said/6/C#3",
    "Gates/4/B3 were/4/B3 chained/4/G#3 up/4/G#3 years/4/F#3 a-/4/F#3 go/6/E3",
    "Grass/4/A3 has/4/A3 grown/4/B3 up/4/A3 through/4/A3 the/4/G#3 floor/6/E3",
    "Still/4/B3 the/4/B3 whis-/4/G#3 tle/4/F#3 blows/4/G#3 at/4/F#3 mid-/4/E3 night/3/E3",
    "Still/4/F#3 we/4/F#3 walk/4/B3 right/4/A3 through/4/A3 the/4/F#3 door/6/E3",
]


# ---- the chorus is the harp hook of score.ttl, two octaves down, one syllable to a note
def hook(shuffle, work):
    a, b, c, d = shuffle
    last = ["%s/8/E3" % work[4], "%s/5/F#3" % work[5]] if len(work) == 6 else ["%s/13/E3+F#3" % work[4]]
    return ["Grave-/3/B3 shift/3/B3 shuf-/2/A3 fle/8/F#3 %s/3/A3 %s/3/A3 %s/2/E3 %s/6/F#3" % (a, b, c, d),
            " ".join("%s/%d/%s" % x for x in zip(work[:4], (6, 2, 6, 2), ("B3", "A3", "B3", "A3"))) + " " + " ".join(last)]


HEEL = hook("heel and toe now".split(), "Sparks fly off the an- vil".split())
ROW = hook("row by row now".split(), "Threads run through the loom".split())
CHORUS_1 = HEEL + ROW + hook("soft and slow now".split(), "Rust sleeps on the han- dle".split()) \
    + hook("round we go now".split(), "No one's in the room".split())
CHORUS_2 = HEEL + ROW + hook("cock will crow now".split(), "Grey light on the an- vil".split()) \
    + hook("home we go now".split(), "Sun- light in the room".split())

# ---- the bridge is spoken: the rhythm is what matters, and the note is only the pitch of the guide
BRIDGE = ["Who's/4/B2 on/4/B2 bel-/2/B2 lows/4/B2", "Here/6/E3", "Who's/4/B2 on/4/B2 bob-/2/B2 bins/4/B2", "Here/6/E3",
          "Who's/4/B2 on/4/B2 ham-/2/B2 mer/4/B2", "Here/6/E3", "Who's/6/B2 a-/2/B2 live/6/B2"]

# ---- the outro, over  E E | A A | E E | Bm A:  the last note is the third of A, so it does not settle
FEET = "Heel/4/E3 and/4/E3 toe/4/B2 and/4/B2 heel/4/E3 and/4/E3 toe/6/B2"
OUTRO = [FEET, "Hang/4/E3 the/4/E3 ham-/4/A3 mer/4/G#3 still/4/F#3 the/4/E3 loom/6/C#3", FEET,
         "Same/4/F#3 a-/4/F#3 gain/4/D3 to-/4/D3 mor-/8/E3 row/7/C#3"]

# section, first bar counting from 1, lines, bars to a line
PLAN = [("Verse 1", 5, VERSE_1, 2), ("Chorus 1", 21, CHORUS_1, 2), ("Bridge", 37, BRIDGE, 1),
        ("Verse 2", 45, VERSE_2, 2), ("Chorus 2", 61, CHORUS_2, 2), ("Outro", 77, OUTRO, 2)]


def midi(name):
    return 12 * (int(name[-1]) + 1) + NAMES[name[0]] + name.count("#")


def lines():
    """[(section, bar, text, speech, [(syllable, start and length in sixteenths from bar 1, [keys])])]"""
    out = []
    for section, first, source, bars in PLAN:
        for k, line in enumerate(source):
            line, _, speech = (x.strip() for x in line.partition("|"))
            at = start = (first - 1 + k * bars) * 16
            notes = []
            for token in line.split():
                syllable, length, name = token.split("/")
                notes.append((syllable, at, int(length), [midi(n) for n in name.split("+")]))
                at += int(length)
            assert at - start <= bars * 16, "%s line %d has %d sixteenths" % (section, k + 1, at - start)
            text = " ".join(n[0] for n in notes).replace("- ", "")
            out.append((section, first + k * bars, text, speech or text, notes))
    return out


# ------------------------------------------------------------------------------------------------ notes
def vlq(n):
    b = [n & 127]
    while n > 127:
        n >>= 7
        b.append(n & 127 | 128)
    return bytes(reversed(b))


def notes():
    ev, count = [(0, 0, b"\xff\x03\x0bVocal guide"), (0, 0, b"\xff\x51\x03" + struct.pack(">I", round(6e7 / BPM))[1:]),
                 (0, 0, b"\xff\x58\x04\x04\x02\x18\x08")], 0
    for _, _, _, _, line in lines():
        for syllable, at, length, keys in line:
            ev.append((at * PPQ // 4, 2, b"\xff\x05" + vlq(len(syllable)) + syllable.encode("ascii")))
            part = length * PPQ // 4 // len(keys)
            for i, key in enumerate(keys):
                on = at * PPQ // 4 + i * part
                gap = 24 if i == len(keys) - 1 else 0
                ev += [(on, 3, bytes([0x90, key, 100 if at % 8 == 0 else 86])), (on + part - gap, 1, bytes([0x80, key, 0]))]
                count += 1
    track, now = b"", 0
    for tick, _, data in sorted(ev, key=lambda e: e[:2]):
        track, now = track + vlq(tick - now) + data, tick
    track += b"\x00\xff\x2f\x00"
    os.makedirs(os.path.dirname(MID), exist_ok=True)
    with open(MID, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, PPQ) + b"MTrk" + struct.pack(">I", len(track)) + track)
    print("%s: %d syllables, %d notes" % (os.path.basename(MID), sum(len(l[4]) for l in lines()), count))


# ------------------------------------------------------------------------------------------------ voice
class Id(C.Union):
    _fields_ = [("number", C.c_int), ("name", C.c_char_p), ("string", C.c_char * 8)]


class Event(C.Structure):
    _fields_ = [("type", C.c_int), ("uid", C.c_uint), ("text_position", C.c_int), ("length", C.c_int),
                ("audio_position", C.c_int), ("sample", C.c_int), ("user_data", C.c_void_p), ("id", Id)]


class Speech:
    """Text to samples, with the time at which each phoneme starts."""
    def __init__(self, voice=b"en", words_per_minute=150):
        self.lib = C.CDLL("libespeak-ng.so.1")
        self.rate = self.lib.espeak_Initialize(1, 0, None, 3)           # return the sound; phoneme events, in IPA
        if self.rate <= 0 or self.lib.espeak_SetVoiceByName(voice) != 0:
            raise SystemExit("espeak-ng did not start, or has no voice called " + voice.decode())
        self.lib.espeak_SetParameter(1, words_per_minute, 0)
        self.sound, self.events = [], []
        self.callback = C.CFUNCTYPE(C.c_int, C.POINTER(C.c_short), C.c_int, C.POINTER(Event))(self.receive)
        self.lib.espeak_SetSynthCallback(self.callback)

    def receive(self, wav, count, events):
        if wav and count:
            self.sound += wav[:count]
        i = 0
        while events[i].type:
            if events[i].type == 7:
                self.events.append((events[i].sample / self.rate, events[i].id.string.decode("utf-8", "replace")))
            i += 1
        return 0

    def say(self, text):
        self.sound, self.events = [], []
        data = text.encode()
        self.lib.espeak_Synth(data, len(data) + 1, 0, 1, 0, 1, None, None)
        self.lib.espeak_Synchronize()
        return self.sound, self.events


VOWELS = set("aeiouæɐɑɒɔəɛɜɪʊʌᵻ") | {"l̩", "n̩"}


def is_vowel(phoneme):
    return any(c in VOWELS for c in phoneme) or "̩" in phoneme


def phonemes():
    speech = Speech()
    for section, bar, text, spoken, line in lines():
        _, events = speech.say(spoken)
        n = sum(is_vowel(p) for _, p in events)
        print("%s %3d %2d/%2d %s   %s" % ("ok " if n == len(line) else "BAD", bar, n, len(line), text, " ".join(p or "_" for _, p in events)))


def segments(events, seconds):
    """The phonemes as [(start, end, is a vowel)], without the pauses that the synthesiser puts between phrases."""
    out = []
    for (start, name), end in zip(events, [e[0] for e in events[1:]] + [seconds]):
        if name.strip("_ ") and end > start:
            out.append((start, end, is_vowel(name)))
    return out


def time_map(parts, line):
    """Pairs of (time in the song, time in the speech) that put the start of each vowel on the start of its note.
    Consonants keep their own length, up to half of the time between two notes; the vowels are stretched to fill it."""
    vowels = [i for i, p in enumerate(parts) if p[2]]
    if len(vowels) != len(line):
        raise SystemExit("%d vowels for %d syllables: %s" % (len(vowels), len(line), line))
    on = [n[1] * SIXTEENTH for n in line] + [(line[-1][1] + line[-1][2]) * SIXTEENTH]
    pairs, t = [], on[0]
    for start, end, _ in reversed(parts[:vowels[0]]):
        pairs[:0] = [(t - (end - start), start), (t, end)]
        t -= end - start
    for k, v in enumerate(vowels):
        between = parts[v + 1:vowels[k + 1]] if k + 1 < len(vowels) else parts[v + 1:]
        length, gap = sum(e - s for s, e, _ in between), on[k + 1] - on[k]
        scale = min(1.0, 0.5 * gap / length) if length else 1.0
        t = on[k + 1] - length * scale
        pairs += [(on[k], parts[v][0]), (t, parts[v][1])]
        for start, end, _ in between:
            pairs += [(t, start), (t + (end - start) * scale, end)]
            t += (end - start) * scale
    return pairs


def voice():
    import numpy as np
    import pyworld
    speech = Speech()
    rate, frame = speech.rate, 0.005
    out = np.zeros(int((BARS * 16 * SIXTEENTH + 6) * rate))

    def sing(line, spoken, sung, pitch=1.0, size=1.0, gain=1.0):
        sound, events = speech.say(spoken)
        x = np.array(sound, dtype=np.float64) / 32768
        pairs = time_map(segments(events, len(x) / rate), line)
        f0, at = pyworld.harvest(x, rate, f0_floor=60, f0_ceil=400, frame_period=frame * 1000)
        envelope, noise = pyworld.cheaptrick(x, f0, at, rate), pyworld.d4c(x, f0, at, rate)
        song_t, speech_t = (np.array(p) for p in zip(*pairs))
        t = np.arange(song_t[0], song_t[-1], frame)
        # the two ends of a join share one time in the song, so a hair is added to keep the order
        where = np.interp(t, song_t + np.arange(len(song_t)) * 1e-9, speech_t) / frame
        low = np.clip(where.astype(int), 0, len(f0) - 2)
        part = np.clip(where - low, 0, 1)[:, None]
        envelope = np.exp(np.log(envelope[low]) * (1 - part) + np.log(envelope[low + 1]) * part)
        noise = noise[low] * (1 - part) + noise[low + 1] * part
        if size != 1.0:                                                  # a larger or smaller head
            bins = np.arange(envelope.shape[1])
            envelope = np.array([np.interp(bins / size, bins, e) for e in envelope])
        near = np.clip(np.round(where).astype(int), 0, len(f0) - 1)
        voiced = f0[near] > 0
        if sung:
            key = np.full(len(t), float(line[0][3][0]))
            for _, start, length, keys in line:
                for i, k in enumerate(keys):
                    key[t >= (start + i * length / len(keys)) * SIXTEENTH - 0.02] = k
            glide = np.hanning(13)                                      # 65 ms from one note to the next
            key = np.convolve(np.pad(key, 6, mode="edge"), glide / glide.sum(), mode="valid")
            for _, start, length, _ in line:                            # vibrato, late in a long note
                since = t - start * SIXTEENTH
                held = (since > 0.25) & (since < length * SIXTEENTH)
                key[held] += 0.25 * np.minimum(1, (since[held] - 0.25) / 0.3) * np.sin(2 * np.pi * 5.5 * (since[held] - 0.25))
            hertz = 440 * 2 ** ((key - 69) / 12)
        else:
            hertz = f0[near] * pitch
        y = pyworld.synthesize(np.where(voiced, hertz, 0.0), np.ascontiguousarray(envelope), np.ascontiguousarray(noise), rate, frame * 1000)
        fade = int(0.008 * rate)
        y[:fade] *= np.linspace(0, 1, fade)
        y[-fade:] *= np.linspace(1, 0, fade)
        first = int(round(song_t[0] * rate))
        out[first:first + len(y)] += gain * y

    for section, _, text, spoken, line in lines():
        if text == "Here":                                              # the whole band answers
            for pitch, size in ((1.0, 1.0), (0.8, 0.9), (1.45, 1.12)):
                sing(line, spoken, False, pitch, size, 0.6)
        else:
            sing(line, spoken, section != "Bridge")
    out *= 0.7 / np.abs(out).max()
    os.makedirs(os.path.dirname(WAV), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(rate), "-ac", "1", "-i", "-", "-ar", "48000",
                    "-c:a", "pcm_s24le", WAV], input=out.tobytes(), check=True)
    print("%s: %.1f s" % (os.path.basename(WAV), len(out) / rate))


# ------------------------------------------------------------------------------------------------ mix
def loudness(path):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])


def mix():
    song = loudness(SONG)
    gain = song + 1 - loudness(WAV)                                     # the guide 1 LU over the song, to be easy to follow
    lift = -18.5 - song                                                 # the song at -18.5 LUFS, so the two together are near -14
    graph = ("[0:a]volume=%.2fdB[s];[1:a]volume=%.2fdB,pan=stereo|c0=c0|c1=c0[v];"
             "[s][v]amix=2:duration=first:normalize=0,alimiter=limit=0.84:level=0" % (lift, lift + gain))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SONG, "-i", WAV, "-filter_complex", graph, "-ar", "48000", "-b:a", "192k", MIXED], check=True)
    print("%s: song %.1f LUFS, guide %+.1f dB, mix %.1f LUFS" % (os.path.basename(MIXED), song, gain, loudness(MIXED)))


if __name__ == "__main__":
    for step in sys.argv[1:] or ["notes", "voice", "mix"]:
        {"notes": notes, "phonemes": phonemes, "voice": voice, "mix": mix}[step]()
