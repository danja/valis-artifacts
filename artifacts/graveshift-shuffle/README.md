# Graveshift Shuffle

A rock shuffle at 140 bpm in E major, 84 bars, about two and a half minutes. Electric bass on a falling line, guitar stabs, a rock kit and a harp that
plays the hook, all from [Valis](https://github.com/danja/valis) circuits. The words are about a smith, a weaver and the other hands who clock on at
midnight in a works that closed years ago. The vocals have not been recorded; there is a sung guide.

* [Listen: a preview from Reaper](mixes/graveshift-shuffle-reaper-preview.mp3)
* [Listen: the same with the guide vocal](mixes/graveshift-shuffle-with-guide.mp3). The guide was checked by measurement, not by listening.
* [Lyrics](docs/lyrics.md), laid out against the bars, with notes on the guide

| Section | Bars | What plays |
| --- | --- | --- |
| intro | 1 to 4 | guitar stabs, light drums from bar 3 |
| verse | 5 to 20 | drums, bass and guitar; the harp tune from bar 13 |
| chorus | 21 to 36 | the ride cymbal and the harp hook |
| bridge | 37 to 44 | light drums, steady bass, guitar chords |
| verse-2 | 45 to 60 | as the verse, with ghost notes on the drums |
| chorus-2 | 61 to 76 | as the chorus |
| outro | 77 to 84 | light drums and bass |

## What is here

* `song.ttl`: the layout and the mix. `score.ttl`: the notes, as chords, patterns and a plan.
* `circuits/`: the instruments, as they were when the song was written
* `midi/`: a file for each part, and `vocal-guide.mid`, which has the words on its notes
* `graveshift-shuffle.rpp`: the [Reaper](https://www.reaper.fm) project
* `wavs/`: the stems, which git ignores

To make the stems and a mix again: `valis-song score`, `render`, `stems`, then `mix --version vN --arc`. The guide was made by
[`vocal-guide.py`](../../scripts/graveshift-shuffle/vocal-guide.py).
