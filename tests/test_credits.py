"""The record, and credits that refuse to be written when they would not be true."""
import unittest

# ruff: noqa: I001  (support puts the scripts on the path, so it is imported first)
import support

import credits_file
import fetch
import records
from errors import AudioError


class Credits(support.TempCase):
    def setUp(self):
        super().setUp()
        self.project = self.folder / "project"
        (self.project / "door").mkdir(parents=True)
        self.sound = self.project / "door" / "creak.wav"
        self.sound.write_bytes(support.wav_bytes())
        self.credits = self.project / "CREDITS.md"

    def record(self, **changes):
        facts = {"title": "Creak [x](http://bad) <b>", "author": "A. Maker", "url": "https://example.org/s/1",
                 "license_name": "CC BY 4.0", "license_url": "https://creativecommons.org/licenses/by/4.0/"}
        return fetch.add(self.sound, **{**facts, **changes})[0]

    def fails(self, message):
        with self.assertRaisesRegex(AudioError, message):
            credits_file.write(self.project)
        self.assertFalse(self.credits.exists())

    def test_recorded_sounds_are_credited(self):
        entry = self.record()
        self.assertEqual((entry["license"], entry["sha256"]), ("by", records.sha256(self.sound)))
        credits_file.write(self.project)
        text = self.credits.read_text(encoding="utf-8")
        for part in ("door/creak.wav", "A. Maker", "CC BY 4.0", "<https://example.org/s/1>"):
            self.assertIn(part, text)
        # A title from the web stays text in the Markdown.
        self.assertNotIn("[x](", text)
        self.assertNotIn(" <b>", text)

    def test_a_sound_without_a_record_is_named(self):
        self.fails("no record: door/creak.wav")

    def test_a_changed_file_is_named_until_its_record_is_renewed(self):
        self.record()
        self.sound.write_bytes(support.wav_bytes(0.2))
        self.fails("changed since it was recorded: door/creak.wav")
        entry = fetch.add(self.sound, changes="trimmed")[0]
        self.assertEqual((entry["author"], entry["changes"]), ("A. Maker", "trimmed"))
        credits_file.write(self.project)

    def edited(self, name="edit.wav"):
        path = self.project / name
        path.write_bytes(support.wav_bytes(0.2))
        return path

    def test_an_edited_sound_takes_the_facts_of_its_original(self):
        original = self.record(changes="cut")
        edit = self.edited()
        entry = fetch.add(edit, changes="3 dB quieter", originals=[self.sound])[0]
        for key in records.FACTS:
            self.assertEqual(entry[key], original[key], key)
        self.assertEqual((entry["changes"], entry["sha256"]), ("cut; 3 dB quieter", records.sha256(edit)))

    def test_a_mix_credits_every_origin_also_through_a_second_edit(self):
        self.record()
        other = self.edited("thud.wav")
        fetch.add(other, title="Thud", author="B. Other", url="https://example.org/s/2", license_name="cc0",
                  license_url="https://creativecommons.org/publicdomain/zero/1.0/")
        mix = self.edited("mix.wav")
        fetch.add(mix, changes="layered", originals=[self.sound, other])
        master = self.edited("master.wav")
        fetch.add(master, changes="louder", originals=[mix])
        mix.write_bytes(support.wav_bytes(0.3))
        fetch.add(mix, changes="layered, shorter")  # A renewal keeps the origins.
        credits_file.write(self.project)
        lines = self.credits.read_text(encoding="utf-8").splitlines()
        for name in ("mix.wav", "master.wav"):
            at = next(i for i, line in enumerate(lines) if line.startswith(f"- {name}:"))
            self.assertIn("by A. Maker. Licence: CC BY 4.0", lines[at + 1])
            self.assertIn("by B. Other. Licence: CC0 1.0", lines[at + 2])

    def test_an_unrecorded_or_changed_original_is_named_and_nothing_is_written(self):
        edit = self.edited()
        for message in ("creak.wav has no record", "creak.wav changed since"):
            with self.assertRaisesRegex(AudioError, message):
                fetch.add(edit, changes="trimmed", originals=[self.sound])
            self.assertIsNone(records.find(records.load(self.project), edit.name))
            self.record()
            self.sound.write_bytes(support.wav_bytes(0.3))

    def test_an_nd_original_is_refused(self):
        self.record(license_name="by-nd", license_url="https://creativecommons.org/licenses/by-nd/4.0/")
        with self.assertRaisesRegex(AudioError, "ND"):
            fetch.add(self.edited(), changes="trimmed", originals=[self.sound])
        self.assertEqual(records.load(self.project), [])

    def test_a_recorded_file_that_is_gone_is_named(self):
        self.record()
        self.sound.unlink()
        self.fails("recorded but missing: door/creak.wav")

    def test_a_hand_written_credits_file_is_kept(self):
        self.record()
        self.credits.write_text("# Thanks to my friends\n", encoding="utf-8")
        with self.assertRaisesRegex(AudioError, "--force"):
            credits_file.write(self.project)
        self.assertEqual(self.credits.read_text(encoding="utf-8"), "# Thanks to my friends\n")

    def test_a_record_needs_every_fact_and_a_consistent_licence(self):
        with self.assertRaisesRegex(AudioError, "--author"):
            self.record(author=None)
        with self.assertRaisesRegex(AudioError, "disagree"):
            self.record(license_name="cc0")
        self.assertEqual(records.load(self.sound.parent), [])


if __name__ == "__main__":
    unittest.main()
