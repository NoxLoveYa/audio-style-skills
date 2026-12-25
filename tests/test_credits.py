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
