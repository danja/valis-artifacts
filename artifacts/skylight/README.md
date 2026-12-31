# Skylight

A short instrumental in A minor at 80 bpm. 24 bars, 72 seconds and a tail. Rain falls on a skylight, a kalimba picks out the chords, and a bred violin sings the tune. I measured it and haven't listened to it.

It was made to test the two outside sources of sound in one song: recordings fetched from Freesound, and a lead played by Downspout's Genie plugin from a preset bred on the command line. `scripts/skylight/make.py` writes the circuits, `song.ttl` and the MIDI, renders the stems and mixes them.

## Structure

The chords are Am, F, C, G, one bar each. The coda plays Am, F, G, Am.

| Section | Bars | What happens |
|---|---|---|
| rain | 4 | Rain alone, and the kalimba climbing each chord a note a beat. |
| verse | 8 | The kalimba in eighths, with a string pad and a sub. |
| song | 8 | The violin plays the tune twice over the verse. |
| coda | 4 | The tune's last phrase over the closing chords, ending on a held A. |

## Sounds

| Part | Where it comes from | Notes |
|---|---|---|
| lead | Genie (Downspout), `genie/violin-s7-4.genie` | The violin model, bred with `genie_breed breed genie/violin.genie --seed 7 --distance 0.35`. The fourth variant is the darkest of the four (spectral centroid 611 Hz against the parent's 1016 Hz). Rendered through Transmission by `valis-song transmission`. One voice. |
| kalimba | `circuits/kalimba.ttl`, a `val:Sampler` | One kalimba note from Freesound (A3, measured at +0.5 cent), played from F3 to E5. Single notes rendered through the circuit measure within 1 cent of their pitch. |
| rainfall | `circuits/rain.ttl`, a `val:Sampler` | 32 seconds of rain from Freesound, laid again every 8 bars so it never stops. |
| sub | `circuits/sub.ttl`, a copy of Valis's `dub-bass` | Roots and fifths. |
| pad | `circuits/pad.ttl`, a copy of Valis's `quadra-strings` | One triad a bar. |
| kalimbahall, leadhall | `circuits/reverb-return.ttl` | Reverb returns from the kalimba and the lead. |

The samples are 16-bit WAVs decoded from Freesound's 192 kbps previews, not the original uploads. Each zone carries the file's sha256, so a changed file fails the render. They are named from the song's folder (`samples/...`), and Valis finds them there wherever `valis-song` is run from.

## Credits

* "Kalimba.wav" by PanPiper5, https://freesound.org/s/659909/, CC0 1.0. No credit is required; it is given anyway.
* "Rain on Windows, Interior, B.wav" by InspectorJ, https://freesound.org/s/346641/, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Decoded from the preview and laid end to end; not otherwise changed.

The credit records are beside each file in `samples/`. `valis-song check song.ttl` lists them and warns about any sound without one.

## Mix

`mixes/skylight-v2.flac` measures -16.0 LUFS integrated, loudness range 10.7 LU and true peak -3.8 dBTP. The sections' playing levels are: rain -27.2 dB, verse -20.3 dB, song -16.9 dB, coda -18.1 dB. `valis-song stems` reports no silence where there are notes, no clipping and no non-finite samples. The lead measures C5 at +0.3 cent.

`mixes/skylight-v1.flac` is kept to compare, and is wrong. The rain part had the same name as the rain section, so it was mixed at the section's -2 dB and not its own -33 dB, and made up about 84% of the mix's power. In v2 the part is called rainfall, sits at -33 dB and makes up about 4%. The stems are the same.

`valis-song quality` finds a clear change at every join between sections. It says that the rain, the pad and, in the coda, the sub are largely covered by the lead and each other. The rain and the pad are meant as a background under the tune, so they were left.

## Rebuilding

```
python3 scripts/skylight/make.py --version=v3    # circuits, song, score, render, check, mix; a version that exists is not replaced
python3 scripts/skylight/make.py genie           # breed the Genie presets again (the same seed gives the same files)
```

The lead needs Transmission with its native addon (`TRANSMISSION_NATIVE_ADDON`) and Genie installed in `~/.vst3`.
