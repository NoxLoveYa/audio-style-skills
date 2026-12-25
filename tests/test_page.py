"""Every text the page shows comes from the web or a file name: it must stay text."""
import unittest
from html.parser import HTMLParser

# ruff: noqa: I001  (support puts the scripts on the path, so it is imported first)
import support

import page
import records
from errors import AudioError

ATTACK = '"><script>alert(1)</script><img src=x onerror=alert(2)>{{BODY}}'


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags, self.attributes = [], []

    def handle_starttag(self, tag, attributes):
        self.tags.append(tag)
        self.attributes.extend(attributes)


class Page(support.TempCase):
    def test_text_from_records_names_and_the_title_is_escaped(self):
        sounds = self.folder / "sounds"
        group = sounds / "a&b' onfocus='x"
        group.mkdir(parents=True)
        sound = group / "one.wav"
        sound.write_bytes(support.wav_bytes())
        records.put(group, {"file": "one.wav", "title": ATTACK, "author": ATTACK, "license": ATTACK,
                            "license_url": "", "source_page": "javascript:alert(3)", "group": ATTACK})
        out = self.folder / "audition.html"
        page.build([str(sounds)], out, title=ATTACK)
        parsed = Tags()
        parsed.feed(out.read_text(encoding="utf-8"))
        self.assertEqual((parsed.tags.count("script"), parsed.tags.count("img"), parsed.tags.count("a")), (1, 0, 0))
        self.assertEqual(parsed.tags.count("article"), 1)
        names = {name for name, _ in parsed.attributes}
        self.assertFalse({name for name in names if name.startswith("on")})
        self.assertIn(("data-title", ATTACK), parsed.attributes)

    def test_a_file_the_tool_did_not_make_is_not_replaced(self):
        sound = self.folder / "one.wav"
        sound.write_bytes(support.wav_bytes())
        other = self.folder / "index.html"
        other.write_text("<h1>mine</h1>", encoding="utf-8")
        with self.assertRaisesRegex(AudioError, "--force"):
            page.build([str(sound)], other)
        self.assertEqual(other.read_text(encoding="utf-8"), "<h1>mine</h1>")


if __name__ == "__main__":
    unittest.main()
