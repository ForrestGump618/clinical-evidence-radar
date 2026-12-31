import unittest

from ce.pipeline import _compact_item


class CardLinkTests(unittest.TestCase):
    def test_public_record_link(self):
        url = "https://example.org/record"
        item = _compact_item({"id": "ce123", "url": url, "abstract": "long"})
        self.assertEqual(item["url"], url)
        self.assertNotIn("abstract", item)
        for invalid in ("", None, "/missing", "file:///record"):
            self.assertNotIn("url", _compact_item({"id": "ce123", "url": invalid}))
