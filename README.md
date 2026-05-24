# voice-texture-kit

`voice-texture-kit` turns a short voice recording into pads, drones, and sampler-ready textures.

## First milestone

- Load a WAV.
- Create a sustained granular pad from overlapping voice grains.
- Export both audio and a DecentSampler `.dspreset` wrapper.

## Run

```bash
python3 voice_texture_kit.py \
  input_voice.wav \
  --wav-out out/voice_pad.wav \
  --preset-out out/voice_pad.dspreset
```

## Why this should become a repo

Voice is personal source material, and a small toolkit can make custom playable textures without requiring a DAW, Max patch, or large ML model.
