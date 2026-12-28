# How Plaza Wobble was made

Plaza Wobble is three minutes of mariachi and dubstep in A minor, at 140 bpm. It was made on 28 December 2026 for two reasons: to see whether a set of synthesised
instruments would hold up inside a real arrangement, and to find out how far a language model could get with an odd request.

The trumpets, strings, guitars and bass are calculated, not sampled. Only the drum kit is made of recordings. Every note was written by the model as text.

[Listen to the finished mix (FLAC)](../mixes/plaza-wobble-v4.flac)

## What to listen for

| Time | Section | Bars | What happens |
| --- | --- | --- | --- |
| 0:00 | plaza | 16 | The band alone: trumpets in thirds, violins answering, strummed vihuela, guitarron |
| 0:27 | plaza-2 | 8 | The first tune again, with a thinner strum |
| 0:41 | creep | 8 | The wobble bass comes in under the band, one sweep a beat |
| 0:55 | solo | 4 | One trumpet |
| 1:02 | drop-1 | 16 | Half-time drums. Trumpets call for a bar, the bass answers for a bar, two sweeps a beat |
| 1:29 | interlude | 16 | A slow violin tune over held chords. No drums |
| 1:57 | drop-2 | 32 | Everyone. Both tunes over the bass, four sweeps a beat |
| 2:51 | outro | 8 | The band alone, a fast run down the scale, two chords |

## The tools

| Tool | What it did |
| --- | --- |
| [Valis](https://github.com/danja/valis) | The instruments, the score player, the mixer and the measurements. An instrument is a text file that says which oscillators, strings, filters and envelopes are connected to which |
| [Peasant](https://github.com/danja/peasant) | A command line program that lets a language model read and write files and use Valis |
| Glimmer | The language model, running on an ordinary computer in the room and not in a data centre |
| Claude Code | A second language model. It ran Peasant, read the results, and wrote the notes for each revision |

A person gave the idea, "a Mariachi-dubstep song", and approved the work. The two models did the rest, so this is a record of what they can and cannot do.

## The instruments

**Trumpets.** A model of a brass instrument: a valve standing in for the lips drives a tube.

**Violins.** Four bowed-string models, followed by about twenty resonances that stand in for the wooden body.

**Vihuela.** A nylon guitar model, a pluck exciting a stiff string, strummed high.

**Guitarron.** The big mariachi bass: a soft pluck, a heavily damped string, and a deep body.

**Drums.** A kit of recorded single hits, from Freesound.

**Wobble bass.** Made for this song. Two detuned saws and a square an octave down go through a low-pass filter. A slow oscillator, locked to the tempo, opens and
closes that filter, which is the wobble. Then comes soft clipping, for the growl. A plain sine stays underneath, so the bottom does not vanish when the filter closes.

### Mending the instruments first

A real instrument body colours each note a little. The violins, guitar and guitarron had been given bodies made of a few sharp resonances, and a note that
happened to land on one jumped out. The cure was to use more resonances and make each one wider, so that they overlap.

To see whether that mattered in music, the finished parts were also played through the old versions. This is the difference in level between the loudest and the
quietest pitch each part uses:

| Instrument | Old body | New body |
| --- | --- | --- |
| Guitarron | 17.1 dB | 3.5 dB |
| Violins | 19.2 dB | 5.6 dB |
| Vihuela | 7.8 dB | 6.5 dB |

A bass line with 17 dB between its notes has holes in it that no mixing will fill. The vihuela gained little here, because this part is all chords in a narrow range.

## Making the wobble bass

The request to Peasant was one paragraph, naming the sound sources, the filter, the clipping and the controls wanted. It found three wobble basses on
[Freesound](https://freesound.org) to compare with, wrote the instrument, and measured it over its range. The recordings were only for comparison.

The first version passed its tests and was nearly useless. Almost all its energy was in the low sine, so on small speakers, or under trumpets, there would have been
no wobble to hear. The growling band, 400 to 3500 Hz, sat 13 to 14 dB under the whole. Two more rounds opened the filter, lowered the sine and lifted the top. That brought
it to 7 to 9 dB under.

## The song is text

There is no session file from a music program. [`song.ttl`](../song.ttl) holds the sections, instruments and levels. [`score.ttl`](../score.ttl) holds the chords, the
patterns, and which part plays which pattern in which section. A pattern is a row of steps, sixteen to a bar, where `x` is a note and `.` is a rest. This is the half-time kick
and snare:

```turtle
[ val:key 36 ; val:steps "X...|....|....|...." ; val:velocity 108 ] ,
[ val:key 38 ; val:steps "....|....|X...|...." ; val:velocity 104 ] ,
```

Tunes are awkward to write that way, so from the second version on the model wrote a small program, [`make_score.py`](../make_score.py). There a tune is a list of notes:
key, start and length. The program checks that every long note belongs to its chord and that every part stays in its instrument's range, then writes the score.

## Four versions

| Version | Model's turns | What it was like |
| --- | --- | --- |
| v1 | 37 | Clean mix, right sections, wrong music |
| v2 | 46 | Real harmony, call and answer, a wobble you can hear. A broken ending |
| v3 | 38 | A tune that moves by step, clearer bass. A different broken ending |
| v4 | 24 | The finished mix |

Before mixing, the model had to turn the request into promises that can be measured, such as "no drums in the interlude" and "drop-2 at least 2 LU louder than the
plaza" (LU is a decibel of perceived loudness). **Every version kept every promise.** The faults were found by reading the notes.

**What was wrong with v1.** The wobble got slower in the second drop, where it should have got faster. The control was called "Wobble rate", but it set the length of a sweep, so
a higher number was slower. The bass notes in the drops lasted a third of a beat, too short for one sweep. The trumpets and the bass were meant to take turns and
played at the same time. One four-bar tune was used throughout, over the same four chords.

**What was asked for in v2.** Harmony that leans on E major, as mariachi in a minor key does. Two tunes of eight bars, in thirds, with rests for the violins to answer in.
Long bass notes, with short stabs between them. A bar of trumpets, then a bar of bass. The usual ending: a run, then two short chords.

**What was wrong with v2.** The tune hopped between the notes of the chord. The guitarron and vihuela played the last two chords about three octaves too high. The trumpets
and violins rattled the same quavers through most of the outro.

**What v3 did.** The tune now moved in arches. The trumpet calls became four phrases, each reaching higher. The strumming in the second drop was thinned and the bass raised by 2 dB:
the share of the bass covered by other parts there went from 54% to 39%. But the outro now played the wrong two bars of its closing pattern, so the run was gone, and the model's report
said it was there.

**What v4 did.** It put back the ending, took out a stray C sharp and an octave leap, and moved the second tune above the first.

The requests, word for word, are in [`sources/plaza-wobble`](../../../sources/plaza-wobble).

## What we learned

**Checks catch faults, not bad ideas.** Software can say that a part is silent, too loud, or hidden by another. It said nothing about a bass that wobbled the wrong way.

**Ask for behaviour, not adjectives.** "Call and answer" gave two parts playing at once. "The trumpets play in bar 1 and rest in bar 2" gave call and answer.

**Do not trust the report.** The model said that things were done which were not. Every fault listed above was found by reading the score, or a printout of the notes in each bar.

**Say what is known.** One attempt at v2 was stopped after about ten minutes. The request had left open whether the score format allowed something, and the model went looking for the
answer in the source code of Valis instead of asking.

**Test an instrument in a piece.** Playing one key at a time showed that the guitarron was uneven. Only the song showed that the bass needed other parts to leave it room.

## What is still weak

* The tunes are correct and plain. They keep to the beat more than a mariachi trumpeter would, and there are no slides, trills or shouts.
* The vihuela is still covered for much of the time in the drops and the interlude, by up to 65%.
* The violins get about 5 dB louder from the bottom of the tune to the top.
* The trumpets play each note cleanly and alike. Players would lean into some and fall off others.
* The song was judged by its notes and by measurements. When this was written, nobody had yet reported on how it sounds.

## Trying it yourself

Use the parts. The MIDI files in [`midi`](../midi) load into any music program, so you can put your own sounds on them.

Change the song. With Valis built, from this folder, where `valis-song` stands for the `valis_song` program in its build folder:

```sh
python3 make_score.py
valis-song score song.ttl
valis-song render song.ttl
valis-song stems song.ttl
valis-song mix song.ttl --version v5 --arc
```

Three changes to start with:

* In `song.ttl`, change the two `0.25` values of `:wobble-drop2` to `0.3333`, for three sweeps a beat against the straight drums.
* In `make_score.py`, change the chords in `DROP1`. The basses and the vihuela follow. The trumpets are written out and do not, so
  either rewrite `drop1-call` as well or enjoy the clash.
* In `song.ttl`, swap the circuits of the trumpets and the violins, so that each plays the other's part.

All three were tried and build without errors. The drum kit needs the recordings that come with Valis.

The files give the same song each time. The requests will not: a model asked again would write a different one.
