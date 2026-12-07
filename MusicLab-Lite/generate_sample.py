
from pathlib import Path

import numpy as np
import soundfile as sf


SR = 44100
NOTE_DURATION = 0.5

# MIDI 음표 번호
melody_notes = [
    60, 64, 67, 69,
    67, 64, 62, 60,
    57, 60, 64, 67,
    65, 64, 62, 60
]

bass_notes = [
    48, 45, 41, 43
]


def create_note(
    midi_note,
    duration,
    volume=0.3
):
    """음표 번호를 사인파 기반의 소리로 변환한다."""

    frequency = 440 * (
        2 ** ((midi_note - 69) / 12)
    )

    t = np.arange(
        int(SR * duration)
    ) / SR

    wave = (
        np.sin(2 * np.pi * frequency * t)
        + 0.2 * np.sin(
            4 * np.pi * frequency * t
        )
    )

    envelope = np.minimum(
        t / 0.02,
        1.0
    )

    envelope *= np.clip(
        (duration - t) / 0.08,
        0,
        1
    )

    return wave * envelope * volume


melody = np.concatenate([
    create_note(
        note,
        NOTE_DURATION,
        0.3
    )
    for note in melody_notes
])

bass = np.concatenate([
    create_note(note, 2.0, 0.15)
    for note in bass_notes
])

song = melody + bass

# 8초 길이의 멜로디를 3회 반복
song = np.tile(song, 3)

# 스테레오 오디오 생성
stereo = np.column_stack([
    song,
    song
])

output_dir = (
    Path(__file__).resolve().parent
    / "examples"
)

output_dir.mkdir(
    parents=True,
    exist_ok=True
)

output_path = output_dir / "sample.wav"

sf.write(
    output_path,
    stereo,
    SR,
    subtype="PCM_16"
)

print("Sample music generated!")
print(f"File: {output_path}")
print(f"Duration: {len(song) / SR:.2f} seconds")
