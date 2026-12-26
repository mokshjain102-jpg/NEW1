import unittest
import wave
from io import BytesIO
from music_engine import generate_track, midi_to_hz

class MusicEngineTests(unittest.TestCase):
    def test_midi_frequency(self):
        self.assertAlmostEqual(midi_to_hz(69), 440.0, places=5)

    def test_generates_stereo_wav(self):
        data = generate_track(mood="Calm", bpm=100, duration_seconds=5, seed=1)
        with wave.open(BytesIO(data), "rb") as audio:
            self.assertEqual(audio.getnchannels(), 2)
            self.assertEqual(audio.getsampwidth(), 2)
            self.assertEqual(audio.getframerate(), 22050)
            self.assertGreater(audio.getnframes(), 0)

    def test_same_seed_is_reproducible(self):
        self.assertEqual(generate_track(duration_seconds=5, seed=42),
                         generate_track(duration_seconds=5, seed=42))

if __name__ == "__main__":
    unittest.main()
