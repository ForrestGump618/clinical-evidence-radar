import copy
import unittest

from ce.protocol_v2 import canonical_identity, enrich_items


class ProtocolV2Tests(unittest.TestCase):
    def test_additive_enrichment_preserves_legacy_fields_and_keeps_missing_optional_fields_absent(self):
        raw = {"id": "x1", "title": "A trial", "item_type": "trial", "source": "ctgov_results", "doi": "https://doi.org/10.1000/ABC",
               "abstract": "legacy abstract", "published_at": "2026-12-17T00:00:00Z", "nct_id": "NCT01234567", "conditions": ["lung cancer"], "url": "https://example.org/trial"}
        original = copy.deepcopy(raw)
        hot = {"clusters": [{"event_id": "evt-abc", "canonical_id": "nct:NCT01234567", "version_count": 2,
                             "version_history": [{"title": "v1"}, {"title": "v2"}], "event_members": [{"content_id": "clinical:x1"}]}]}
        out = enrich_items([raw], "clinical", hot, {"ctgov_results": {"kind": "trial_registry"}})[0]
        for k, v in original.items():
            self.assertEqual(out[k], v)
        self.assertEqual(out["schema_version"], 2)
        self.assertEqual(out["content_id"], "clinical:x1")
        self.assertEqual(out["canonical_id"], "doi:10.1000/abc")
        self.assertEqual(out["event_id"], "evt-abc")
        self.assertEqual(out["source_type"], "trial_registry")
        self.assertEqual(out["version_count"], 2)
        self.assertNotIn("embedding", out)
        self.assertNotIn("quality_dimensions", out)
        self.assertNotIn("entities", {k: v for k, v in out.items() if k == "entities"} if not out.get("entities") else {})
        self.assertTrue(out["source_urls"])

    def test_canonical_identity_priority_and_content_fallback(self):
        self.assertEqual(canonical_identity({"id": "a", "doi": "10.1000/X", "pmid": "123"}, "clinical"), "doi:10.1000/x")
        self.assertEqual(canonical_identity({"id": "a", "pmid": "123", "nct_id": "NCT01234567"}, "clinical"), "pmid:123")
        self.assertEqual(canonical_identity({"id": "a", "nct_id": "NCT01234567"}, "clinical"), "nct:NCT01234567")
        self.assertEqual(canonical_identity({"id": "a"}, "ai4s"), "content:ai4s:a")


if __name__ == "__main__":
    unittest.main()
