# How Slow Gel was made

Slow Gel is three and a half minutes long, in D minor at 138 bpm. It was made on 27 December 2026 from one request:

> Create a new song using peasant that will start abstract and ambient and gradually gel into a hard dance track with strange sounds taken from freesound

A language model running locally wrote the song as text files, through Peasant. Valis turned the files into sound. Claude Code ran Peasant, wrote the
two revision briefs, made one fix by hand, and rendered the video. What is in the song, section by section, is in the [README](../README.md).

## Tools

| Tool | What it did here |
| --- | --- |
| [Peasant](https://github.com/danja/peasant) | A command line harness for language models. Its `/song` and `/song-revise` commands are prompts that lead a model through writing, checking and mixing a song |
| Glimmer | The model: 30 billion parameters, running on the same machine, so there was no quota to run out of |
| [Valis](https://github.com/danja/valis) | A synthesiser whose instruments are circuits described in Turtle. It played the score, rendered the parts, checked them and mixed them. Peasant called it over [MCP](https://modelcontextprotocol.io/) |
| [Freesound](https://freesound.org) | The recordings, found and fetched through Valis's own tools |
| [Jiggy](https://github.com/danja/jiggy) | The song check, which Valis runs, and the video |
| Claude Code | The person's side of Peasant: running it, reading the results and deciding what to ask for next |
| [FFmpeg](https://ffmpeg.org) | The FLAC and MP3 copies, and the video encoding |

## The song is text

There is no DAW project. Two files hold all the decisions:

* [`score.ttl`](../score.ttl) has the chords, the patterns, and a plan saying which part plays which pattern in which section.
* [`song.ttl`](../song.ttl) has the tempo, the sections, and an instrument, level, pan and high-pass for each part.

A pattern is a string of steps, sixteen to a bar. This is the shovel once it has become the backbeat:

```turtle
[ val:key 60 ; val:steps "....|X...|....|X..." ; val:velocity 100 ]
```

A model can read and change that without hearing it, which is what makes the rest possible. The format is described in the Valis document
[songs.md](https://github.com/danja/valis/blob/main/docs/songs.md).

## The loop

Every run went round the same steps, each a Valis tool called by the model:

1. Write or edit the two files.
2. `score_song` plays the score into a MIDI file for each part, and refuses one that does not add up. It caught a tune with 68 steps where there should be 64.
3. `render_song` plays each MIDI file through its instrument into a stem.
4. `check_stems` compares each stem with its notes: silence where there should be sound, and clipping.
5. `check_song` measures the song as music: how much the sections differ, how busy each is, which parts cover each other, what repeats, and loudness. It gives
   figures and hints, and no mark out of ten.
6. Change something because of a hint, and go round again.
7. `mix_song` mixes to a new version. Earlier versions are never replaced.

## Three runs

The prompts are in [`sources/slow-gel`](../../../sources/slow-gel).

| Run | Turns | Tokens read | Result |
| --- | --- | --- | --- |
| `/song`, with the request | 28 | 715,755 | v1: 90 seconds, 48 bars at 128 bpm |
| `/song-revise`, the whole form | 24 | 722,013 | v2: 120 bars at 138 bpm |
| `/song-revise`, the hits only | 40 | 1,007,957 | v3, the finished mix |

The first run chose the title, the key, the chords (Dm, Bb, F, C) and the sounds, and it planned the piece as layers coming in one or two at a time. It was a
good sketch but only eight bars of it were the hard dance music that had been asked for. The bass was polite, there was no ending, and the tune
had a B natural in D minor.

The second brief set the length of each section and what happens in it, swapped the bass for a Moog-style one, took out the electric piano, and added the
break and the metal. This gave the track its shape. It did not give it the idea: the shovel and glass still played on the beat from the first bar, so there was
nothing to gel. The model's report said they were loose and off the beat. The score said otherwise.

The third brief gave the patterns for the hits step by step, from two sounds in four bars to a syncopated groove. The attacks per beat in the last two versions
show the difference it made:

| Section | v2 | v3 |
| --- | --- | --- |
| drift | 0.41 | 0.19 |
| fog | 0.75 | 0.41 |
| stir | 0.88 | 0.97 |
| pulse | 0.91 | 1.63 |
| gel | 2.50 | 2.88 |
| break | 0.50 | 0.69 |
| drop | 4.00 | 4.00 |
| outro | 0.88 | 0.59 |

## The recordings

The model searched Freesound for rain, wind drones, clanging metal, breaking glass, a heartbeat and crickets, and took six sounds, all CC0. The credits are in the README.

They are split between two parts. `circuits/texture.ttl` holds the long ones, looped with a crossfade: a rumbling night, crickets, and voices with a lot
of chorus and reverb, played an octave down. `circuits/hits.ttl` has the short ones: a shovel, a glass smash cut to its first 0.6 seconds, and
a glass break played backwards an octave down.

## What went wrong

The 909 clipped. With a kick on every beat it went 4 dB over full scale, and about four seconds of the stem were flat at the limit. The render reply
said so, the model mentioned it and carried on, and `check_stems` passed it. The check was looking for samples above full scale, which the 24-bit files it reads cannot
hold. The song's copy of the 909 now has a gain at its output, set to -7 dB by hand, and the check in Valis was fixed to look for flat tops.

## The video

Jiggy draws pictures from the sound alone, so the same mix always gives the same video. Seven looks were tried on short extracts. Mountain was
chosen, which is sand on a ringing plate:

```sh
node bin/render-video.js slow-gel-v3.wav --look mountain slow-gel-v3-mountain.mp4
```

It is 1080p at 30 frames a second, took about two minutes to make, and is 222 MB. That is over what GitHub takes, so it is not in the repository.

## Making it again

With Valis built, from this track's folder, where `valis-song` stands for the `valis_song` program in its build folder:

```sh
valis-song score song.ttl
valis-song render song.ttl
valis-song stems song.ttl
valis-song mix song.ttl --version v4 --arc
```

The files give the same song each time. The prompts will not: a model asked again would write a different one.

## What the checks cannot say

Everything above was decided from the score and from measurements. The checks can say that a section is busier than the last or that the bass hides the
drone. They cannot say whether it is any good. v3 was the first version a person was asked to listen to.
