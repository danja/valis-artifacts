# Graveshift Shuffle: lyrics

Written against `score.ttl`. E major, 140 bpm, 84 bars, 2:24 before the tail. Bars are counted from 1 at the start of
the song. No singer has been recorded. There is a guide to the melody and timing, described at the end.

The idea: a smith, a weaver and the rest of the hands clock on at midnight in a works that closed years ago. They do not
make much of being dead. The shuffle is the work, the dance, and the walk home in the morning.

## Structure

| Bars | Time | Section | Chords | What is playing |
|---|---|---|---|---|
| 1 to 4 | 0:00 | Intro | E E A A | guitar stabs, light drums from bar 3; no voice |
| 5 to 20 | 0:07 | Verse 1 | E E A A E E Bm A, twice | drums, bass, guitar; harp tune from bar 13 |
| 21 to 36 | 0:34 | Chorus 1 | the same, twice | ride cymbal, harp hook |
| 37 to 44 | 1:02 | Bridge | E A Bm A, twice | light drums, steady bass, guitar chords; spoken |
| 45 to 60 | 1:15 | Verse 2 | as verse 1 | as verse 1, harp tune from bar 53 |
| 61 to 76 | 1:43 | Chorus 2 | as chorus 1 | as chorus 1 |
| 77 to 84 | 2:10 | Outro | E E A A E E Bm A | light drums and bass only |

## Verse 1 (bars 5 to 20)

Each line is two bars, one syllable to a beat. The stresses fall on beats 1 and 3.

Clock on when the church strikes twelve,  
Hang my coat up on the nail,  
Kettle's cold and so am I,  
Moon's come up all thin and pale.

Smith is striking up the fire,  
One for iron, two for steel,  
Sparks leap up from off the anvil,  
Little stars about his heel.

## Chorus 1 (bars 21 to 36)

Each pair of lines is four bars, and takes one pass of the harp hook.

Graveshift shuffle, heel and toe now,  
Sparks fly off the anvil,  
Graveshift shuffle, row by row now,  
Threads run through the loom,  
Graveshift shuffle, soft and slow now,  
Rust sleeps on the handle,  
Graveshift shuffle, round we go now,  
No one's in the room.

## Bridge (bars 37 to 44)

Spoken. The foreman calls the roll, one bar each; the whole band answers.

"Who's on bellows?" (bar 37)  
"Here." (bar 38)  
"Who's on bobbins?" (bar 39)  
"Here." (bar 40)  
"Who's on hammer?" (bar 41)  
"Here." (bar 42)  
"Who's alive?" (bar 43)  
Nobody answers. (bar 44)

## Verse 2 (bars 45 to 60)

Weaver's working by the window,  
Never stops to lift her head,  
Forty threads lie on the loom,  
One for every word unsaid.

Gates were chained up years ago,  
Grass has grown up through the floor,  
Still the whistle blows at midnight,  
Still we walk right through the door.

## Chorus 2 (bars 61 to 76)

Graveshift shuffle, heel and toe now,  
Sparks fly off the anvil,  
Graveshift shuffle, row by row now,  
Threads run through the loom,  
Graveshift shuffle, cock will crow now,  
Grey light on the anvil,  
Graveshift shuffle, home we go now,  
Sunlight in the room.

## Outro (bars 77 to 84)

Two bars to a line, quieter each time. The bass and drums are the footsteps.

Heel and toe and heel and toe,  
Hang the hammer, still the loom,  
Heel and toe and heel and toe,  
Same again tomorrow.

The chords stop on A and do not go home to E, so the last line is left hanging.

## Singing the chorus

The chorus follows the harp hook, one syllable to a note, an octave or two below the harp. It uses four notes (E, F#, A, B).

| Bar of the hook | Beats | Notes | Words |
|---|---|---|---|
| 1 | 1, 1a, 2&, 3 | B B A F# | Grave-shift shuf-fle |
| 2 | 1, 1a, 2&, 3 | A A E F# | heel and toe now |
| 3 | 1, 2&, 3, 4& | B A B A | Sparks fly off the |
| 4 | 1, 3 | E F# | an-vil |

"1a" is the last sixteenth of beat 1, and "2&" is the second half of beat 2. "Loom" and "room" have one syllable for the
two notes of bar 4, so slide from E up to F#.

In the second half of each verse the harp plays its own tune (E, F#, C#, B, D). Sing below it.

## Guide melody and voice

These were made by `scripts/graveshift-shuffle/vocal-guide.py` from the table of syllables, lengths and notes in it.
To move a word, change the table and run it again.

* `midi/vocal-guide.mid`: one note per syllable, two for "loom" and "room", with each syllable as a MIDI lyric.
* `wavs/vocal-guide.wav`: a speech synthesiser, [espeak-ng](https://github.com/espeak-ng/espeak-ng), singing the words on
  those notes. It starts at bar 1, so put it at the start of the project. The start of each vowel is on the beat and the
  consonants come just before it, as a singer would place them. The bridge is spoken. Git ignores this folder.
* `mixes/graveshift-shuffle-with-guide.mp3`: the same voice over the Reaper preview of the track.

Since 2 January 2027 Valis can sing the same MIDI file itself, in a clearer voice: [Geckospeach](https://github.com/danbri/glitchcan-minigam) by
[Dan Brickley](https://danbri.org). A speech recogniser got 12 % of the words wrong, against 34 % for the espeak-ng guide. To try it, name this part in
the `val:hasPart` of `song.ttl`, then run `valis-song render song.ttl --only voice`, which writes `wavs/voice.wav`:

```turtle
:voice a val:Part ; val:index 5 ; val:singer "gecko" ; val:midi "midi/vocal-guide.mid" ; val:level -17 ; val:highpass 90 .
```

It sings the bridge too, on the two notes that give its rhythm there, where the espeak-ng guide speaks it. See [words](https://github.com/danja/valis/blob/main/docs/songs.md#words) in the Valis documentation.

The verse melody is a suggestion, from B2 to B3 on notes that fit the chords. The chorus is the harp hook two octaves down.
