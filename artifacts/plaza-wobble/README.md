# Plaza Wobble

3:09 at 140 bpm in A minor. A mariachi band plays in the plaza, a wobble bass creeps in under it, and they take turns over half-time dubstep drums.
Written with [Peasant](https://github.com/danja/peasant)'s `/instrument`, `/song` and `/song-revise` commands and played by [Valis](https://github.com/danja/valis). All the instruments are synthesised except the drum kit.

[Listen: v4](mixes/plaza-wobble-v4.flac)

[How it was made](docs/plaza-wobble.md): the instruments, the four versions, what went wrong and how to change it

| Section | Bars | What happens |
| --- | --- | --- |
| plaza | 16 | Trumpets in thirds, violins answering, vihuela, guitarron |
| plaza-2 | 8 | The first tune again, a thinner strum |
| creep | 8 | The wobble bass comes in, one sweep a beat |
| solo | 4 | One trumpet |
| drop-1 | 16 | Trumpets call, the bass answers, two sweeps a beat |
| interlude | 16 | A slow violin tune, no drums |
| drop-2 | 32 | Everyone, both tunes, four sweeps a beat |
| outro | 8 | The band alone, a run and two chords |

The mix is -14.0 LUFS with a range of 5.4 LU and a true peak of -4.5 dBTP. Measured, not heard.

Notes are in `score.ttl`, which `make_score.py` writes; the layout and mix are in `song.ttl`. The wobble bass, `circuits/dubstep-wobble-bass.ttl`, was made for this song and compared
with, but does not contain, three CC0 recordings from Freesound, which its first lines name.

## Drum recordings

From [Freesound](https://freesound.org), all CC0; the files come with Valis.

* [Bass1Drum.wav](https://freesound.org/s/488459/), [Snare1Drum.wav](https://freesound.org/s/488466/) and [HiHatOpen1Drum.wav](https://freesound.org/s/488462/) by Trvth
* [KS HiHat 18 Inch closed.wav](https://freesound.org/s/529538/) by Uberproduktion
