#!/usr/bin/env python3
"""Create a sustained pad and sampler preset from a voice WAV."""

from __future__ import annotations

import argparse
import math
import random
import sys
from pathlib import Path
from xml.sax.saxutils import escape

for helper_path in (Path(__file__).resolve().parent, Path(__file__).resolve().parents[1]):
    sys.path.append(str(helper_path))
from audio_common import fade_edges, normalize, read_wav_mono, resample_linear, write_wav_mono


def main() -> None:
    parser = argparse.ArgumentParser(description="Stretch a voice WAV into a texture pad.")
    parser.add_argument("input", help="voice WAV")
    parser.add_argument("--wav-out", required=True, help="rendered pad WAV")
    parser.add_argument("--preset-out", required=True, help="DecentSampler preset output")
    parser.add_argument("--seconds", type=float, default=8.0, help="pad length")
    parser.add_argument("--seed", type=int, default=1337, help="grain seed")
    args = parser.parse_args()

    sample_rate, voice = read_wav_mono(args.input)
    pad = make_pad(voice, sample_rate, args.seconds, random.Random(args.seed))
    write_wav_mono(args.wav_out, sample_rate, pad)
    write_preset(args.preset_out, args.wav_out)
    print(f"wrote pad: {args.wav_out}")
    print(f"wrote preset: {args.preset_out}")


def make_pad(voice: list[float], sample_rate: int, seconds: float, rng: random.Random) -> list[float]:
    voice = trim_silence(voice)
    if not voice:
        raise ValueError("input appears silent")

    out_len = max(1, int(sample_rate * seconds))
    out = [0.0 for _ in range(out_len)]
    grain_len = max(128, int(sample_rate * 0.18))
    hop = max(1, int(sample_rate * 0.045))
    pitch_ratios = [0.5, 0.667, 0.75, 1.0, 1.25]

    for start in range(0, out_len, hop):
        source_start = rng.randrange(0, max(1, len(voice) - grain_len))
        grain = voice[source_start : source_start + grain_len]
        grain = resample_linear(grain, rng.choice(pitch_ratios))
        grain = window(grain)
        pan_phase = rng.random() * math.pi * 2.0
        shimmer = 0.75 + 0.25 * math.sin(pan_phase)
        for index, sample in enumerate(grain):
            target = start + index
            if target >= out_len:
                break
            out[target] += sample * shimmer * 0.32

    return fade_edges(normalize(out), sample_rate, 0.08)


def trim_silence(samples: list[float]) -> list[float]:
    threshold = max(0.01, max((abs(sample) for sample in samples), default=0.0) * 0.04)
    start = 0
    while start < len(samples) and abs(samples[start]) < threshold:
        start += 1
    end = len(samples)
    while end > start and abs(samples[end - 1]) < threshold:
        end -= 1
    return samples[start:end]


def window(samples: list[float]) -> list[float]:
    count = len(samples)
    if count <= 1:
        return samples[:]
    return [
        sample * (0.5 - 0.5 * math.cos(2.0 * math.pi * index / (count - 1)))
        for index, sample in enumerate(samples)
    ]


def write_preset(path: str, wav_path: str) -> None:
    preset_path = Path(path)
    preset_path.parent.mkdir(parents=True, exist_ok=True)
    sample_path = Path(wav_path)
    relative_sample = sample_path.name
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<DecentSampler>
  <groups>
    <group volume="0dB">
      <sample path="{escape(relative_sample)}" rootNote="60" loNote="36" hiNote="84" loopEnabled="true" loopStart="1000" loopEnd="160000" />
    </group>
  </groups>
  <ui bgColor="151515" width="812" height="375">
    <tab name="main">
      <labeled-knob x="40" y="48" width="90" textSize="16" textColor="FFFFFF" trackForegroundColor="BBBBBB" trackBackgroundColor="444444" label="Voice" type="float" minValue="-24" maxValue="6" value="0">
        <binding type="amp" level="group" position="0" parameter="AMP_VOLUME" />
      </labeled-knob>
    </tab>
  </ui>
</DecentSampler>
"""
    preset_path.write_text(xml, encoding="utf-8")


if __name__ == "__main__":
    main()
