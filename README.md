# Bent Time

A hummed tune turned into a club track and a music video, all in code. No samples and no DAW. Every sound in the track is synthesized.

I hummed the melody. Astra 6.3 wrote the track and the visuals. Claude cut the clip together and wrote the short hum intro.

This repo covers the 56-second clip: 4 seconds of humming, then 0:07.5 to 1:00 of the song. At 0:04 the track sings the hummed phrase back.

| Folder | What it does | Built with |
|---|---|---|
| `music` | Composes, synthesizes, mixes and masters the song | Python, C++, Csound, Faust |
| `visuals` | Renders the chrome knot from the song's MIDI and spectrum, then cuts the clip | C++, Direct3D 11, HLSL, Python, FFmpeg |

## Music

128 BPM, B-flat minor, 80 bars. The code builds the full 2:30 song, because the clip is cut from it.

- `melody.py` has the notes transcribed from the hum. `performance.csv` has its measured pitch and loudness.
- `score.py` arranges the song and writes the MIDI.
- `core.h` and `voices.h` are the instruments: kick, claps, cymbals, FM bass, plucks, saws and vowel chops.
- `chords.dsp` is the Faust chord effect. `air.orc` makes the Csound risers and impacts.
- `mix.cpp` and `desk.h` handle EQ, ducking, delays, reverb, compression and limiting.
- `deliver.py` exports the WAV, MP3, MIDI and stems, and checks them.

It was built on Windows with Python 3.11, Visual Studio 2022 Build Tools, Node 24, Csound 7 and FFmpeg 9.1. With `cl`, `csound`, `ffmpeg` and `npm` on your PATH and about 3 GB free:

```powershell
cd music
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
npm ci
.\venv\Scripts\python rebuild.py
```

The results go in `music/release`.

## Video

This part needs Windows and Direct3D 11. If `cl` isn't on your PATH, edit the compiler path in `build.cmd`.

```powershell
cd visuals
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
.\venv\Scripts\python make_clip.py "..\music\release\Bent Time - Club Mix.mp3" clip.mp4
```

The voice recording isn't included. To add an intro with your own, pass `--memo your-recording.wav --memo-start 0`. It uses 3.75 seconds and pitches the voice up an octave, as in the original clip. Add `--size 540` for a faster preview.

To change the look, edit the `shots` list in `score.py` for camera, color and shape, or `bent.hlsl` for the chrome, light and particles.
