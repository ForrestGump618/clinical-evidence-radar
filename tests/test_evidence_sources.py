"""临床索引回归。只使用本地构造字段，不依赖在线数据或密钥。"""
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch
from xml.etree.ElementTree import fromstring

from ce.assess import assess_and_attach
from ce.catalog_feeds import collect_catalog_feed
from ce.evidence_sources import collect_fda, europe_pmc, source_definitions
from ce.pipeline import normalize_and_merge
from ce.records import article_doi, item_id, select_priorities
from ce.sources import _pubmed_date

NOW = datetime(2026, 12, 29, tzinfo=timezone.utc)


def fixture(**kw):
    return dict({"title": "Clinical trial", "item_type": "research", "source": "journal",
                 "external_id": "news:old", "published_at": "2026-12-20T00:00:00Z",
                 "url": "https://example.org/doi/full/10.1000/a"}, **kw)


def merge(*rows):
    return normalize_and_merge(list(rows), seen_prev={}, now=NOW)


class ClinicalIndexTests(TestCase):
    def test_adding_doi_to_a_saved_link_does_not_duplicate_the_card(self):
        old = fixture(url="https://example.org/paper", first_seen_at="2026-12-21T00:00:00Z")
        new = dict(old, doi="10.1000/paper", source="crossref")
        for pair in ((old, new), (new, old)):
            result, = merge(*pair)
            self.assertEqual(result["id"], item_id(old))
            self.assertEqual(result["doi"], new["doi"])
            self.assertEqual({s["source"] for s in result["sources"]}, {"crossref", "journal"})
            self.assertEqual(len(merge(result, *pair)), 1)

    def test_conflicting_stored_dois_keep_the_pmid_and_do_not_absorb_other_articles(self):
        old = fixture(external_id="pmid:123", pmid="123", url="https://pubmed.ncbi.nlm.nih.gov/123/",
                      first_seen_at="2026-12-21T00:00:00Z", doi="10.1000/old", meta={"doi": "10.1000/old"})
        other = dict(old, doi="10.1000/new")
        separate = fixture(external_id="journal:ref", doi="10.1000/old")
        for pair in ((old, other), (other, old)):
            rows = merge(*pair, separate)
            self.assertEqual(len(rows), 2)
            saved = next(x for x in rows if x["id"] == item_id(old))
            self.assertEqual(saved["url"], old["url"])
            self.assertEqual(saved["pmid"], "123")
            self.assertIsNone(saved["doi"])
            self.assertIsNone(saved["meta"]["doi"])
            fresh = dict(other, first_seen_at=None)
            result, = merge(*pair, fresh)
            self.assertEqual(result["doi"], fresh["doi"])
            self.assertEqual(result["meta"]["doi"], fresh["doi"])
            self.assertEqual(old["meta"]["doi"], "10.1000/old")

    def test_earliest_identity_and_every_source_survive_duplicate_feeds(self):
        old = fixture(first_seen_at="2026-12-21T00:00:00Z",
                      sources=[{"source": "journal", "url": fixture()["url"]}])
        new = fixture(doi="https://doi.org/10.1000/A.", pmid="321", external_id="pmid:321",
                      source="epmc", url="https://europepmc.org/article/MED/321")
        for rows in [(old, new), (new, old)]:
            result, = merge(*rows)
            self.assertEqual(result["id"], item_id(old))
            self.assertEqual(result["first_seen_at"], old["first_seen_at"])
            self.assertEqual(result["pmid"], "321")
            self.assertEqual({s["source"] for s in result["sources"]}, {"epmc", "journal"})
            self.assertEqual(len(result["sources"]), 2)

    def test_do_not_merge_different_papers_from_same_trial(self):
        trial = fixture(item_type="trial", nct_id="NCT00000001", external_id="nct:1")
        a = fixture(abstract="See NCT00000001", doi="10.1000/test1")
        b = fixture(abstract="Follow-up NCT00000001", doi="10.1000/test2", external_id="news:b")
        rows = merge(a, b, trial)
        self.assertEqual(len(rows), 3)
        registry = next(x for x in rows if x["item_type"] == "trial")
        self.assertEqual(len(registry["related_records"]), 2)

    def test_date_and_doi_normalization(self):
        self.assertEqual(_pubmed_date(fromstring("<a><ArticleDate><Year>2026</Year><Month>Dec</Month><Day>31</Day></ArticleDate></a>")), "2026-12-31")
        self.assertEqual(article_doi(fixture(url="https://www.nature.com/articles/s41591-026-12345-z?x=1")), "10.1038/s41591-026-12345-z")
        self.assertIsNone(article_doi(fixture(url="https://example.com", abstract="See doi:10.1000/test")))
        self.assertFalse(merge(fixture(doi="doi:10.3389/example")))

    def test_update_detection_is_stable(self):
        first, = merge(fixture())
        changed, = merge(fixture(title="Updated title"), first)
        self.assertEqual(changed["changed_fields"], ["题名"])
        self.assertEqual(merge(changed)[0]["tracked_at"], changed["tracked_at"])

    def test_changed_content_drops_carry_forward_ai(self):
        row = fixture(id="ce1", assessment={"status": "ai"}, evidence_dimensions={"legacy": True})
        with TemporaryDirectory() as tmp, patch.dict("os.environ", {"DEEPSEEK_API_KEY": ""}):
            assess_and_attach([row], Path(tmp))
        self.assertEqual(row["assessment"]["status"], "rule")
        self.assertNotIn("evidence_dimensions", row)

    def test_fda_original_approval_not_later_supplement(self):
        session = Mock()
        session.get.return_value.json.return_value = {"results": [
            {"application_number": "NDA123", "products": [{"brand_name": "Example"}],
             "submissions": [{"submission_type": "ORIG", "submission_status": "AP", "submission_status_date": "20000501"},
                             {"submission_type": "SUPPL", "submission_status": "AP", "submission_status_date": "20261225"}]},
            {"application_number": "BLA222", "products": [{"brand_name": "Other"}],
             "submissions": [{"submission_type": "ORIG", "submission_status": "AP", "submission_status_date": "20261220"}]},
        ]}
        result, = collect_fda(session, NOW, sid="fda_approval")
        self.assertEqual(result["external_id"], "fda_approval:BLA222")
        self.assertTrue(result["published_at"].startswith("2026-12-20"))

    def test_nature_recovery_and_retraction_filter(self):
        session = Mock()
        row = {"pmid": "1", "source": "MED", "title": "Trial", "abstractText": "Study in patients",
               "firstPublicationDate": "2026-12-05", "journalTitle": "Nature reviews. Cardiology"}
        session.get.return_value.json.return_value = {"hitCount": 2, "resultList": {"result": [
            row, {**row, "pmid": "2", "pubTypeList": {"pubType": ["Retracted Publication"]}}]}}
        feed = {"id": "test", "name": "Nature Reviews Cardiology", "url": "https://www.nature.com/nrcardio.rss"}
        with patch("ce.catalog_feeds._fetch_one", return_value=([], "HTTP 404")):
            result, = collect_catalog_feed(session, NOW, feed)
        self.assertIn('Nature Reviews. Cardiology', session.get.call_args.kwargs["params"]["query"])
        self.assertEqual(result["pmid"], "1")
        self.assertEqual(result["meta"]["index"], "Europe PMC")

    def test_invalid_response_is_not_success(self):
        session = Mock()
        session.get.return_value.json.return_value = {"error": "backend"}
        with self.assertRaises(ValueError):
            europe_pmc(session, NOW, sid="test", label="test", query="example")
        self.assertEqual(len({s["id"] for s in source_definitions()}), 8)

    def test_priority_separates_publications_from_news_and_ongoing_trials(self):
        latest = fixture(id="new", specialty_id="a", assessment={"evidence_value_score": 75})
        older = {**latest, "published_at": "2026-10-01T00:00:00Z", "id": "old",
                 "assessment": {"evidence_value_score": 95}}
        stories = [{**latest, "item_type": t} for t in ("drug_news", "commentary", "trial")]
        self.assertEqual(select_priorities([older, latest, *stories], NOW), [latest, older])
