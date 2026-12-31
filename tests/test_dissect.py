"""dissect.py tells an agent what it cannot hear, so a wrong number misleads in silence. Synthesized signals."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

TOOL = Path(__file__).resolve().parents[1] / "skills" / "music-direction" / "scripts" / "dissect.py"
RATE = 48000


def times(seconds, rate=RATE):
    return np.arange(int(seconds * rate)) / rate


def tone(hz, rate=RATE, harmonics=8):
    """A harmonic tone that follows `hz`, one value per sample."""
    phase = 2 * np.pi * np.cumsum(hz) / rate
    return 0.3 * sum(np.sin(n * phase) / n for n in range(1, harmonics + 1))


def drums(bpm, seconds=12):
    """Kick on every beat, snare on 2 and 4, a hat on every eighth."""
    noise = np.random.default_rng(1).standard_normal(RATE)
    t = times(0.2)
    kick = 0.7 * np.sin(2 * np.pi * 55 * t) * np.exp(-t * 25)
    snare = 0.3 * noise[:len(t)] * np.exp(-t * 30)
    hat = 0.15 * np.diff(noise[:len(t) // 4], prepend=0) * np.exp(-t[:len(t) // 4] * 120)
    out = np.zeros(int(seconds * RATE) + RATE)
    for eighth in range(int(seconds * bpm / 30)):
        at = int(eighth * 30 / bpm * RATE)
        hits = [hat] + [kick] * (eighth % 2 == 0) + [snare] * (eighth % 4 == 2)
        for hit in hits:
            out[at:at + len(hit)] += hit
    return out[:int(seconds * RATE)]


@unittest.skipUnless(np and shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs numpy, ffmpeg and ffprobe")
class Dissect(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def wav(self, name, samples, rate=RATE):
        path = self.folder / name
        with wave.open(str(path), "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(rate)
            file.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())
        return path

    def run_tool(self, *arguments):
        return subprocess.run([sys.executable, str(TOOL), *map(str, arguments)], capture_output=True,
                              encoding="utf-8", timeout=60, check=False)

    def numbers(self, *arguments):
        done = self.run_tool(*arguments, "--json")
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def test_tempo_of_150_and_140(self):
        for bpm in (150, 140):
            found = self.numbers("measure", self.wav(f"{bpm}.wav", drums(bpm)), "--step", 12)["tempo"]
            self.assertAlmostEqual(found["bpm"], bpm, delta=0.5)

    def test_key_of_g_major_chords(self):
        t = times(1)
        chords = [[43, 55, 59, 62], [48, 60, 64, 67], [50, 62, 66, 69], [43, 55, 59, 62]]
        song = np.concatenate([sum(tone(np.full(len(t), 440 * 2 ** ((m - 69) / 12)), harmonics=4) for m in chord) / 4
                               for chord in chords])
        found = self.numbers("measure", self.wav("g.wav", song))["key"]
        self.assertEqual(found["best"][0]["key"], "G major", found)

    def test_a_key_the_bass_disputes_is_not_called_clear(self):
        def part(bass, seconds):  # D and A on top: by its notes alone this is D major
            hz = [440 * 2 ** ((m - 69) / 12) for m in (bass, 50, 62, 69, 74, 71)]
            low, *top = [tone(np.full(int(seconds * RATE), h), harmonics=4) for h in hz]
            return low + sum(top) / len(top)

        found = self.numbers("measure", self.wav("dg.wav", np.concatenate([part(31, 2), part(33, 1)])))["key"]
        self.assertEqual(found["sure"], "a guess", found)
        self.assertIn("G major", [b["key"] for b in found["best"]], found)
        self.assertEqual((found["first_bass"], list(found["bass"])), ("G", ["G", "A"]), found)

    def test_a_bass_note_is_named(self):
        data = self.numbers("measure", self.wav("g1.wav", 0.5 * np.sin(2 * np.pi * 49 * times(2))))
        for row in data["rows"]:
            self.assertEqual(row["bass"]["note"], "G1", row)
            self.assertAlmostEqual(row["bass"]["hz"], 49, delta=0.5)

    def test_a_glide_of_three_semitones(self):
        ramp = np.clip((times(1.3) - 0.6) / 0.1, 0, 1)
        slides = self.numbers("pitch", self.wav("glide.wav", tone(220 * 2 ** (3 * ramp / 12))),
                              "--from", 0, "--to", 1.3)["slides"]
        self.assertEqual([(s["from"], s["to"]) for s in slides], [("A3", "C4")], slides)
        self.assertTrue(75 <= slides[0]["ms"] <= 130, slides)

    def test_crush_is_found_on_a_moving_pitch_and_not_invented(self):
        rate = 45710
        t = times(2, rate)
        moving = tone(350 + 100 * t, rate)
        held = moving[np.arange(len(t)) // 7 * 7]
        found = self.numbers("crush", self.wav("crushed.wav", held, rate), "--from", 0, "--to", 2)
        self.assertTrue(found["verdict"].startswith("crushed"), found)
        self.assertAlmostEqual(found["axis_hz"], rate / 7, delta=rate / 700)
        for label, clean in (("moving", moving), ("steady", tone(np.full(len(t), 440.0), rate))):
            found = self.numbers("crush", self.wav(f"{label}.wav", clean, rate), "--from", 0, "--to", 2)
            self.assertEqual(found["verdict"], "no sign", (label, found))

    def test_crush_survives_aac_and_a_clean_sound_after_it(self):
        rate = 45710
        held = tone(350 + 100 * times(1, rate), rate)[np.arange(rate) // 7 * 7]
        clean = tone(300 + 60 * times(3, rate), rate)
        mix, lossy = self.wav("mix.wav", np.concatenate([held, clean]), rate), self.folder / "lossy.m4a"
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(mix), "-c:a", "aac", "-b:a", "96k",
                        "-ar", "44100", str(lossy)], check=True, timeout=60)
        found = self.numbers("crush", lossy)
        self.assertTrue(found["verdict"].startswith("crushed"), found)
        self.assertAlmostEqual(found["axis_hz"], rate / 7, delta=rate / 700)

    def test_the_bass_picture_is_on_time(self):
        t = times(3)
        hz = np.where((t >= 1.2) & (t < 2.2), 55.0, 49.0)  # G1, A1, G1
        done = self.run_tool("picture", self.wav("notes.wav", tone(hz, harmonics=1)), "--out", self.folder)
        self.assertEqual(done.returncode, 0, done.stderr)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(self.folder / "notes-bass.png"),
                              "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True, timeout=60)
        image = np.frombuffer(raw.stdout, np.uint8).reshape(840, 1680).astype(float)
        ticks = np.flatnonzero(image[814] > 128)  # the long ticks of the time axis, one every 0.2 s
        self.assertEqual(len(ticks), 16, ticks)
        plot = image[8:808, 56:1656]
        line = np.clip(plot - plot.max(axis=0) + 8, 0, None)
        found = 300 - (np.arange(800) @ line / line.sum(axis=0)) * 280 / 799
        changes = np.flatnonzero(np.diff(found > 52)) + 1
        at = (changes + 56 - ticks[0]) / (ticks[-1] - ticks[0]) * 3
        self.assertEqual(len(at), 2, at)
        np.testing.assert_allclose(at, [1.2, 2.2], atol=0.1)
        for note, part in ((49, found[100:540]), (55, found[740:1070])):
            self.assertAlmostEqual(float(np.median(part)), note, delta=1)

    def test_nothing_is_overwritten_without_force(self):
        video = self.folder / "clip.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "lavfi", "-i", "testsrc=s=320x240:r=10:d=2",
                        "-f", "lavfi", "-i", "sine=d=2", "-shortest", str(video)], check=True, timeout=60)
        out = self.folder / "out"
        out.mkdir()
        commands = {
            ("sheet", video, "--out", out / "sheet.jpg", "--count", 4): [out / "sheet.jpg"],
            ("frame", video, 0.5, 1, "--out", out): [out / "clip-1.000s.png"],
            ("picture", video, "--out", out): [out / "clip-bass.png"],
        }
        for command, existing in commands.items():
            for path in existing:
                path.write_bytes(b"mine")
            done = self.run_tool(*command)
            self.assertEqual(done.returncode, 2, (command[0], done.stderr))
            self.assertEqual([p.read_bytes() for p in existing], [b"mine"])
            self.assertEqual(sorted(out.iterdir()), sorted(existing), "nothing may be written beside it either")
            done = self.run_tool(*command, "--force")
            self.assertEqual(done.returncode, 0, (command[0], done.stderr))
            self.assertNotEqual(existing[0].read_bytes(), b"mine")
            for path in out.iterdir():
                path.unlink()


if __name__ == "__main__":
    unittest.main()
