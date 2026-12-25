"""Downloads: safe names, refused addresses, only real audio, no overwrite, no key sent elsewhere."""
import json
import unittest

# ruff: noqa: I001  (support puts the scripts on the path, so it is imported first)
import support

import fetch
import net
import records
from errors import AudioError

WAV = support.wav_bytes()


def result(url, title="Door creak", **more):
    return json.dumps({"id": "openverse:abcdef12-0000", "title": title, "author": "A", "url": url, "license": "cc0",
                       "license_url": "https://creativecommons.org/publicdomain/zero/1.0/", **more})


class Fetch(support.TempCase):
    def setUp(self):
        super().setUp()
        self.into = self.folder / "project" / "sounds"

    def kept(self):
        return sorted(path.name for path in self.into.iterdir()) if self.into.exists() else []

    def test_name_comes_from_us_and_stays_inside_the_folder(self):
        base, _ = self.serve({"/..%2F..%2Fevil.sh": (200, {"Content-Disposition": "filename=../../evil.sh"}, WAV)})
        for title in ("../../..\\..\\etc/passwd", "C:\\Windows\\x", "CON", "\x1b]0;x\x07", "..."):
            with self.subTest(title):
                target, entry, _ = fetch.fetch(result(base + "/..%2F..%2Fevil.sh", title), self.into, force=True)
                self.assertEqual(target.parent, self.into)
                self.assertRegex(target.name, r"^[a-z0-9-]+\.wav$")
                self.assertNotIn(target.stem.upper(), ("CON", "NUL"))
                self.assertNotIn("\x1b", entry["title"])

    def test_refused_addresses(self):
        secret = self.folder / "secret.wav"
        secret.write_bytes(WAV)
        base, _ = self.serve({"/to-file": (302, {"Location": secret.as_uri()}, b""),
                              "/to-ftp": (302, {"Location": "ftp://127.0.0.1/a.wav"}, b"")})
        for url in (secret.as_uri(), "ftp://example.org/a.wav", "data:audio/wav;base64,UklGRg==",
                    "//example.org/a.wav", "https://user:password@example.org/a.wav",
                    base + "/to-file", base + "/to-ftp"):
            with self.subTest(url), self.assertRaisesRegex(AudioError, "refused address"):
                fetch.fetch(result(url), self.into)
        self.assertEqual(self.kept(), [])

    def test_only_audio_within_the_limit_is_kept(self):
        base, _ = self.serve({"/page.wav": (200, {"Content-Type": "audio/wav"}, b"<html>sign in</html>"),
                              "/fake.mp3": (200, {}, b"ID3\x04\x00\x00\x00\x00\x00\x00<html></html>"),
                              "/big.wav": (200, {}, WAV),
                              "/cut.wav": (200, {"Content-Length": str(len(WAV) * 2)}, WAV)})
        cases = (("/page.wav", {}, "not audio"), ("/fake.mp3", {}, "not audio"),
                 ("/big.wav", {"max_mb": 0.001}, "--max-mb"), ("/cut.wav", {}, "cut off|broke off"))
        for path, options, message in cases:
            with self.subTest(path), self.assertRaisesRegex(AudioError, message):
                fetch.fetch(result(base + path), self.into, **options)
        self.assertEqual(self.kept(), [])

    def test_never_overwrites_without_force(self):
        base, _ = self.serve({"/a.wav": (200, {}, WAV)})
        target, entry, _ = fetch.fetch(result(base + "/a.wav"), self.into)
        self.assertEqual(entry["sha256"], records.sha256(target))
        target.write_bytes(b"edited by hand")
        with self.assertRaisesRegex(AudioError, "--force"):
            fetch.fetch(result(base + "/a.wav"), self.into)
        self.assertEqual(target.read_bytes(), b"edited by hand")
        fetch.fetch(result(base + "/a.wav"), self.into, force=True)
        self.assertEqual(target.read_bytes(), WAV)
        self.assertEqual(len(records.load(self.into)), 1)

    def test_a_broken_record_stops_the_download_and_is_left_alone(self):
        base, requests = self.serve({"/a.wav": (200, {}, WAV)})
        self.into.mkdir(parents=True)
        (self.into / records.NAME).write_text("{not json", encoding="utf-8")
        with self.assertRaisesRegex(AudioError, "record"):
            fetch.fetch(result(base + "/a.wav"), self.into)
        self.assertEqual((self.into / records.NAME).read_text(encoding="utf-8"), "{not json")
        self.assertEqual((self.kept(), requests), ([records.NAME], []))

    def test_the_key_is_not_sent_to_where_a_redirect_points(self):
        elsewhere, seen = self.serve({"/b": (200, {}, b"{}")})
        base, first = self.serve({"/a": (302, {"Location": elsewhere + "/b"}, b"")})
        net.get_json(base + "/a", "Token secret123")
        self.assertEqual(first[0][1].get("Authorization"), "Token secret123")
        self.assertNotIn("Authorization", seen[0][1])


if __name__ == "__main__":
    unittest.main()
