"""Tests of check_store.py: python3 -B tools/check_store_test.py"""

import hashlib
import json
import pathlib
import tempfile
import unittest

import check_store

JUDGEMENT = {"clips": "c", "answers": [{"pair": "a", "better": "first", "swapped": True, "seconds": 3.5}]}


def pack(kind, content, licence="CC0-1.0"):
    compact = json.dumps(content, separators=(",", ":"), sort_keys=True)
    number = hashlib.sha256((kind + compact).encode()).hexdigest()[:16]
    rest = json.dumps({"format": 1, "kind": kind, "licence": licence, "number": number, "version": "1"}, separators=(",", ":"))
    return number, f'{{"content":{compact},{rest[1:]}'


class CheckStoreTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def found(self):
        return list(check_store.problems(self.root))

    def test_accepts_what_belongs_here(self):
        number, text = pack("judgement", JUDGEMENT)
        self.put(f"judgement/{number}.json", text)
        self.put("trained/a/README.md", "origin")
        self.put("trained/a/a.net8", "x")
        self.put("trained/a/a.net8.sha256", hashlib.sha256(b"x").hexdigest() + "  a.net8\n")
        self.assertEqual(self.found(), [])

    def test_names_what_is_wrong(self):
        number, text = pack("judgement", JUDGEMENT)
        self.put("judgement/other.json", text)
        self.put(f"test/{number}.json", text)
        self.put("way/changed.json", text.replace("first", "second"))
        self.put("network/licence.json", pack("judgement", JUDGEMENT, "MIT")[1])
        self.put("network/script.sh", "rm -rf /")
        self.put("trained/a/a.net8", "x")
        found = "\n".join(self.found())
        self.assertEqual(len(self.found()), 7, found)
        for part in ("judgement/other.json: it belongs", "test/", "way/changed.json: it was changed", "CC0", "script.sh", "checksum", "page"):
            self.assertIn(part, found)


if __name__ == "__main__":
    unittest.main()
