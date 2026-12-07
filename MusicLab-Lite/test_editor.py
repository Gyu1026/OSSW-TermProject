
import unittest

import numpy as np

from audio_editor import (
    load_audio,
    trim_audio,
    change_pitch,
    change_speed,
    change_volume,
    audio_to_wav,
    process_audio
)


class TestAudioEditor(unittest.TestCase):

    def setUp(self):

        self.sr = 44100

        t = np.arange(
            self.sr * 2
        ) / self.sr

        wave = 0.3 * np.sin(
            2 * np.pi * 440 * t
        )

        self.audio = np.stack([
            wave,
            wave
        ]).astype(np.float32)

    def test_trim(self):

        result = trim_audio(
            self.audio,
            self.sr,
            0,
            1
        )

        self.assertEqual(
            result.shape[-1],
            self.sr
        )

    def test_volume(self):

        result = change_volume(
            self.audio,
            50
        )

        np.testing.assert_allclose(
            result,
            self.audio * 0.5
        )

    def test_speed(self):

        result = change_speed(
            self.audio,
            2.0
        )

        self.assertEqual(
            result.shape[-1],
            self.sr
        )

    def test_pitch(self):

        result = change_pitch(
            self.audio,
            self.sr,
            12
        )

        self.assertEqual(
            result.shape,
            self.audio.shape
        )

        spectrum = np.abs(
            np.fft.rfft(result[0])
        )

        frequencies = np.fft.rfftfreq(
            len(result[0]),
            d=1 / self.sr
        )

        peak_frequency = frequencies[
            np.argmax(spectrum)
        ]

        self.assertAlmostEqual(
            peak_frequency,
            880,
            delta=10
        )

    def test_wav_conversion(self):

        result = audio_to_wav(
            self.audio,
            self.sr
        )

        self.assertTrue(
            result.startswith(b"RIFF")
        )

        restored, sr = load_audio(result)

        self.assertEqual(sr, self.sr)

        self.assertEqual(
            restored.shape,
            self.audio.shape
        )

    def test_clipping_prevention(self):

        loud_audio = self.audio * 3

        result = process_audio(
            loud_audio,
            self.sr,
            pitch=0,
            speed=1.0,
            volume=150,
            start=0,
            end=2
        )

        self.assertLessEqual(
            float(np.max(np.abs(result))),
            1.000001
        )


if __name__ == "__main__":
    unittest.main()
