"""Nothing NC, ND or SA may slip through a search or a fetch that did not ask for it."""
import os
import unittest
from unittest import mock

# ruff: noqa: I001  (support puts the scripts on the path, so it is imported first)
import support

import fetch
import licenses
import net
import search
from errors import AudioError

CC = "https://creativecommons.org/"
ADDRESSES = {
    "cc0": CC + "publicdomain/zero/1.0/",
    "by": CC + "licenses/by/4.0/",
    "by-nc": CC + "licenses/by-nc/4.0/",
    "by-nd": "http://creativecommons.org/licenses/by-nd/3.0/us/",
    "by-sa": CC + "licenses/by-sa/4.0/",
    "by-nc-sa": CC + "licenses/by-nc-sa/3.0/",
    "by-nc-nd": CC + "licenses/by-nc-nd/4.0/",
}
OPENVERSE_ID = "0000aaaa-1111-2222-3333-44445555666{}"


def openverse_reply():
    items = [{"id": OPENVERSE_ID.format(n), "title": code, "license": code, "license_url": url,
              "url": f"https://example.org/{n}.mp3"} for n, (code, url) in enumerate(ADDRESSES.items())]
    # Claims to be free while its own licence address says NonCommercial.
    items.append({"id": OPENVERSE_ID.format(9), "title": "liar", "license": "by", "license_url": ADDRESSES["by-nc"],
                  "url": "https://example.org/liar.mp3"})
    return {"results": items}


def archive_reply(url):
    if "advancedsearch" in url:
        docs = [{"identifier": code, "licenseurl": address} for code, address in ADDRESSES.items()]
        # The search index says free, the item itself does not.
        docs.append({"identifier": "stale", "licenseurl": ADDRESSES["cc0"]})
        docs.append({"identifier": "both", "licenseurl": [ADDRESSES["cc0"], ADDRESSES["by-nc"]]})
        return {"response": {"docs": docs}}
    item = url.rsplit("/", 1)[1]
    address = ADDRESSES.get(item, ADDRESSES["by-nc"])
    return {"metadata": {"licenseurl": address}, "files": [{"name": f"{item}.wav", "source": "original"}]}


def freesound_reply():
    return {"results": [{"id": n, "name": code, "license": url, "url": "https://example.org/s",
                         "previews": {"preview-hq-mp3": f"https://example.org/{n}.mp3"}}
                        for n, (code, url) in enumerate(ADDRESSES.items())]}


class Licences(support.TempCase):
    def answer(self, url, authorization=None):
        if "openverse" in url:
            return openverse_reply(), {}
        if "archive.org" in url:
            return archive_reply(url), {}
        return freesound_reply(), {}

    def found(self, source, license_text=None):
        with mock.patch.object(net, "get_json", self.answer), \
                mock.patch.dict(os.environ, {"FREESOUND_API_KEY": "abc123"}):
            return search.search("door", source=source, license_text=license_text, limit=50)

    def test_default_search_shows_only_cc0_and_by(self):
        for source in ("openverse", "archive", "freesound"):
            with self.subTest(source):
                results = self.found(source)["results"]
                self.assertEqual(sorted(item["license"] for item in results), ["by", "cc0"])
                self.assertNotIn("liar", [item["title"] for item in results])

    def test_restricted_licence_is_shown_only_by_name_and_warned_about(self):
        found = self.found("openverse", "by-nc")
        self.assertEqual({item["license"] for item in found["results"]}, {"by-nc"})
        self.assertIn("commercial", " ".join(found["warnings"]))

    def test_fetch_by_id_refuses_a_licence_nobody_asked_for(self):
        item = openverse_reply()["results"][2]
        with mock.patch.object(net, "get_json", return_value=(item, {})), self.assertRaisesRegex(AudioError, "by-nc"):
            fetch.fetch(f"openverse:{item['id']}", self.folder / "out")
        self.assertFalse((self.folder / "out").exists())

    def test_lookalike_addresses_are_unknown(self):
        for address in ("https://evil.example/licenses/by/4.0/", CC + "licenses/by-nc/4.0/../../by/4.0/",
                        CC + "licenses/by/4.0/?x=/publicdomain/zero/1.0/#", "file:///licenses/by/4.0/",
                        CC + "licenses/by-xx/4.0/", "https://creativecommons.org.evil.example/licenses/by/4.0/"):
            with self.subTest(address):
                code = licenses.from_url(address)
                # A query or fragment never changes which licence the path names.
                self.assertEqual(code, "by" if "?x=" in address else "unknown")


if __name__ == "__main__":
    unittest.main()
