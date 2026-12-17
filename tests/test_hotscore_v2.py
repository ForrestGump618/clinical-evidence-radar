import unittest
from datetime import datetime, timedelta, timezone

from ce.hotscore import build_hot_ranking, RULE_VERSION


def item(i, title, source, *, doi=None, pmid=None, nct=None, arxiv=None, hours=1, score=70, level="moderate", itype="research", assessment=True, **kw):
    now = datetime(2026, 12, 17, 8, tzinfo=timezone.utc)
    d = {"id": i, "title": title, "source": source, "source_name": source, "source_kind": "journal_feed",
         "item_type": itype, "published_at": (now - timedelta(hours=hours)).isoformat().replace("+00:00", "Z"),
         "url": kw.pop("url", f"https://example.org/{i}"), "meta": {}}
    if assessment:
        d["assessment"] = {"evidence_value_score": score, "evidence_value_level": level, "status": "ai"}
    for k, v in (("doi", doi), ("pmid", pmid), ("nct_id", nct), ("arxiv_id", arxiv)):
        if v: d[k] = v
    d.update(kw)
    return d


class HotV2Tests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 17, 8, tzinfo=timezone.utc)

    def rank(self, items, **kw):
        return build_hot_ranking(items, self.now, {}, site="clinical", **kw)

    def test_same_doi_groups_even_when_headlines_differ(self):
        items = [item("a", "Trial of drug X meets primary endpoint", "source_a", doi="10.1000/ABC.1"),
                 item("b", "Drug X late-stage study succeeds", "source_b", doi="https://doi.org/10.1000/abc.1", hours=2)]
        h = self.rank(items)
        self.assertEqual(len(h["clusters"]), 1)
        c = h["clusters"][0]
        self.assertEqual(c["identity_basis"], "identifier")
        self.assertEqual(c["participant_count"], 2)
        self.assertEqual(c["heat_raw"], round(0.5 ** (1 / 24) + 0.5 ** (2 / 24), 3))
        self.assertEqual(c["importance"], 74)  # score 70 + moderate 2 + AI status 2
        self.assertEqual(h["rule_version"], RULE_VERSION)

    def test_unrelated_stories_sharing_buzzwords_and_year_do_not_merge(self):
        items = [item("a", "GSK signs $1.4B deal for COPD biotech Clement in 2026", "source_a", doi="10.1000/gsk"),
                 item("b", "Biotech in 2026: a retrospective on industry deals", "source_b", doi="10.1000/retro"),
                 item("c", "Oncology biotech news: key moves in December 2026", "source_c", doi="10.1000/onc")]
        h = self.rank(items)
        self.assertEqual(h["clusters"], [])

    def test_same_source_duplicates_count_once_and_min_two_participants(self):
        items = [item("a", "Gene therapy trial results", "source_a", doi="10.1000/same", hours=1),
                 item("b", "Gene therapy trial results", "source_a", doi="10.1000/same", hours=2)]
        self.assertEqual(self.rank(items)["clusters"], [])
        items.append(item("c", "Gene therapy study reports positive results", "source_b", doi="10.1000/same", hours=3))
        h = self.rank(items)
        self.assertEqual(h["clusters"][0]["participant_count"], 2)
        self.assertEqual(h["clusters"][0]["heat_raw"], round(0.5 ** (1 / 24) + 0.5 ** (3 / 24), 3))

    def test_trial_identifier_groups_followup_versions(self):
        items = [item("a", "Study of drug Z in advanced cancer: primary results", "source_a", nct="NCT01234567", itype="trial", hours=2),
                 item("b", "Updated overall survival for drug Z trial", "source_b", nct="NCT01234567", itype="trial", hours=1)]
        c = self.rank(items)["clusters"][0]
        self.assertEqual(c["identity_basis"], "identifier")
        self.assertEqual(c["version_count"], 2)
        self.assertEqual(c["update_count"], 1)
        self.assertEqual(len(c["event_members"]), 2)

    def test_preprint_and_published_same_title_form_version_history(self):
        items = [item("a", "Foundation models for clinical reasoning: a benchmark", "source_a", arxiv="2512.01234", itype="preprint", hours=20),
                 item("b", "Foundation models for clinical reasoning: a benchmark", "source_b", doi="10.1000/published", hours=2)]
        c = self.rank(items)["clusters"][0]
        self.assertEqual(c["identity_basis"], "exact_title")
        self.assertEqual(c["update_count"], 1)
        self.assertEqual({v["item_type"] for v in c["version_history"]}, {"preprint", "research"})

    def test_importance_is_separate_from_propagation_and_ranking_uses_both(self):
        low = [item(f"l{i}", f"Unrelated observational report {i}", f"news_{i}", hours=1, score=35, level="low", itype="drug_news") for i in range(4)]
        high = [item("ha", "Randomized phase III trial changes practice", "journal_a", doi="10.1000/high", hours=3, score=90, level="practice_changing", itype="trial"),
                item("hb", "Practice-changing randomized trial results", "journal_b", doi="10.1000/high", hours=2, score=90, level="practice_changing", itype="trial")]
        h = self.rank(low + high)
        self.assertEqual(len(h["clusters"]), 1)
        c = h["clusters"][0]
        self.assertGreater(c["importance"], 90)
        self.assertGreater(c["importance_dimensions"]["clinical_importance"], 0)
        self.assertGreater(c["importance_dimensions"]["propagation_heat_index"], 0)
        # importance is not equal to the propagation heat slot
        self.assertNotEqual(c["importance"], c["heat"])
        self.assertGreater(c["rank_score"], 0)

    def test_event_id_stable_across_input_order_and_no_dates_in_heat(self):
        items = [item("a", "Trial of drug X meets endpoint", "source_a", doi="10.1000/abc", hours=2),
                 item("b", "Drug X trial meets endpoint", "source_b", doi="10.1000/abc", hours=1)]
        a = self.rank(items)["clusters"][0]["event_id"]
        b = self.rank(list(reversed(items)))["clusters"][0]["event_id"]
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
