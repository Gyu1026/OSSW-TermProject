
import io

import librosa
import numpy as np
import soundfile as sf


def load_audio(file_bytes):
    """오디오 파일을 불러온다."""

    audio, sr = sf.read(
        io.BytesIO(file_bytes),
        dtype="float32",
        always_2d=True
    )

    if len(audio) == 0:
        raise ValueError("Empty audio file.")

    # (samples, channels) -> (channels, samples)
    audio = audio.T

    return audio, sr


def trim_audio(audio, sr, start, end):
    """지정한 시간 구간의 음원을 추출한다."""

    start_sample = max(0, int(start * sr))
    end_sample = min(
        audio.shape[-1],
        int(end * sr)
    )

    if start_sample >= end_sample:
        raise ValueError("Invalid trim range.")

    return audio[..., start_sample:end_sample]


def change_pitch(audio, sr, semitones):
    """재생 시간을 유지하면서 음정을 변경한다."""

    if semitones == 0:
        return audio

    return librosa.effects.pitch_shift(
        audio,
        sr=sr,
        n_steps=semitones
    )


def change_speed(audio, speed):
    """음정을 유지하면서 재생 속도를 변경한다."""

    if speed <= 0:
        raise ValueError("Speed must be positive.")

    if speed == 1.0:
        return audio

    return librosa.effects.time_stretch(
        audio,
        rate=speed
    )


def change_volume(audio, volume):
    """음원의 음량을 변경한다."""

    adjusted = audio * (volume / 100.0)

    return adjusted


def process_audio(
    audio,
    sr,
    pitch,
    speed,
    volume,
    start,
    end
):
    """설정값에 따라 전체 음악 편집을 수행한다."""

    edited = trim_audio(audio, sr, start, end)

    if edited.shape[-1] < 2048:
        raise ValueError(
            "Please select a longer audio segment."
        )

    edited = change_pitch(edited, sr, pitch)
    edited = change_speed(edited, speed)
    edited = change_volume(edited, volume)

    # 최대 진폭을 초과하는 경우 클리핑 방지
    peak = float(np.max(np.abs(edited)))

    if peak > 1.0:
        edited = edited / peak

    return edited


def audio_to_wav(audio, sr):
    """NumPy 오디오 배열을 WAV 데이터로 변환한다."""

    buffer = io.BytesIO()

    sf.write(
        buffer,
        audio.T,
        sr,
        format="WAV",
        subtype="PCM_16"
    )

    buffer.seek(0)

    return buffer.getvalue()
