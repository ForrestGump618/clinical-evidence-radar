import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ce.publisher_extras import publish_extras


class PublisherExtrasTests(unittest.TestCase):
    def _items(self, now):
        stamp = now.isoformat().replace("+00:00", "Z")
        return [
            {"id": "cealpha1", "title": "A randomized clinical trial for alpha", "url": "https://example.org/alpha",
             "item_type": "trial", "source_name": "Example Journal", "published_at": stamp, "first_seen_at": stamp,
             "assessment": {"status": "ai", "title_zh": "Alpha 随机临床试验", "summary_zh": "Alpha 研究显示主要终点改善。",
                            "evidence_value_score": 88, "evidence_value_level": "practice_changing"},
             "tags": ["肿瘤", "临床试验"], "abstract": "A randomized clinical trial abstract.", "doi": "10.1000/alpha"},
            {"id": "cebeta2", "title": "Guideline update for beta", "url": "https://example.org/beta",
             "item_type": "guideline", "source_name": "Society", "published_at": stamp, "first_seen_at": stamp,
             "assessment": {"status": "ai", "title_zh": "Beta 指南更新", "summary_zh": "更新了 beta 管理推荐。", "evidence_value_score": 80, "evidence_value_level": "high"},
             "tags": ["心血管"], "abstract": "Guideline abstract."},
            {"id": "cegamma3", "title": "Observational gamma study", "url": "https://example.org/gamma",
             "item_type": "research", "source_name": "Journal", "published_at": stamp, "first_seen_at": stamp,
             "assessment": {"status": "rule", "title_zh": "Gamma 观察研究", "summary_zh": "Gamma 队列结果。", "evidence_value_score": 58, "evidence_value_level": "moderate"},
             "tags": ["神经科学"], "abstract": "Observational abstract."},
        ]

    def test_static_item_pages_weekly_report_archive_sitemap_and_robots(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            archive = root / "archive"
            meta = {"source_health": [{"status": "ok"}, {"status": "pending"}]}
            hot = {"clusters": [{"event_id": "evt-test", "title": "Alpha 试验多来源更新", "summary": "多来源报道", "heat": 18.7, "importance": 86, "participant_count": 2, "update_count": 1, "representative_id": "cealpha1", "first_at": "2026-12-15T00:00:00Z", "latest_at": "2026-12-16T00:00:00Z"}]}
            now1 = datetime(2026, 12, 18, 4, tzinfo=timezone.utc)
            items = self._items(now1)
            out1 = root / "dist1"
            (out1 / "data").mkdir(parents=True)
            res = publish_extras(site_key="clinical", dist_dir=out1, site_url="https://example.org/radar/", items=items, meta=meta, now=now1, hot=hot, archive_dir=archive, write_feed=True)
            self.assertEqual(res["items"], 3)
            redirect = (out1 / "weekly/index.html").read_text(encoding="utf-8")
            self.assertIn("#/weekly", redirect)
            self.assertIn('http-equiv="refresh"', redirect)
            self.assertFalse((out1 / "weekly/2026-W51/index.html").exists())
            item_page = (out1 / "items/cealpha1.html").read_text(encoding="utf-8")
            self.assertTrue((out1 / "assets/reading.css").is_file())
            self.assertNotIn("<style>", item_page)
            for token in ("../assets/reading.css", "shokax-color-scheme", "Alpha 随机临床试验", 'rel="canonical"', 'property="og:title"', 'application/ld+json', '"@type": "MedicalTrial"', 'busuanzi_value_site_pv', "10.1000/alpha"):
                self.assertIn(token, item_page)
            weekly_data = out1 / "data/weekly/2026-W51.json"
            self.assertTrue(weekly_data.is_file())
            weekly_obj = json.loads(weekly_data.read_text(encoding="utf-8"))
            self.assertEqual(weekly_obj["week_id"], "2026-W51")
            self.assertEqual(weekly_obj["date_range"], "2026-12-14 — 2026-12-20")
            self.assertTrue(weekly_obj["sections"])
            titles = [it["title"] for sec in weekly_obj["sections"] for it in sec["items"]]
            self.assertIn("Alpha 随机临床试验", titles)
            self.assertEqual(weekly_obj["events"][0]["title"], "Alpha 试验多来源更新")
            self.assertTrue((out1 / "data/weekly.json").is_file())
            self.assertTrue((out1 / "data/weekly/index.json").is_file())
            sitemap = (out1 / "sitemap.xml").read_text(encoding="utf-8")
            self.assertIn("https://example.org/radar/items/cealpha1.html", sitemap)
            self.assertNotIn("/weekly/", sitemap)
            self.assertIn("Sitemap: https://example.org/radar/sitemap.xml", (out1 / "robots.txt").read_text(encoding="utf-8"))
            self.assertTrue((out1 / "feed.xml").is_file())
            self.assertIn("weekly", meta)
            self.assertTrue((archive / "weeklies.json").is_file())
            # Next week: archive keeps the old week and renders an independent archive page.
            now2 = now1 + timedelta(days=7)
            out2 = root / "dist2"
            (out2 / "data").mkdir(parents=True)
            publish_extras(site_key="clinical", dist_dir=out2, site_url="https://example.org/radar/", items=self._items(now2), meta={}, now=now2, archive_dir=archive, write_feed=True)
            index = json.loads((out2 / "data/weekly/index.json").read_text(encoding="utf-8"))
            self.assertEqual([w["week_id"] for w in index["weeks"]], ["2026-W52", "2026-W51"])
            self.assertTrue((out2 / "data/weekly/2026-W51.json").is_file())
            self.assertTrue((out2 / "data/weekly/2026-W52.json").is_file())
            old_week = json.loads((out2 / "data/weekly/2026-W51.json").read_text(encoding="utf-8"))
            self.assertIn("Alpha 随机临床试验", [it["title"] for sec in old_week["sections"] for it in sec["items"]])
            self.assertFalse((out2 / "weekly/2026-W51").exists())
            self.assertNotIn("/weekly/", (out2 / "sitemap.xml").read_text(encoding="utf-8"))
            self.assertIn("#/weekly", (out2 / "weekly/index.html").read_text(encoding="utf-8"))

    def test_weekly_config_has_independent_fields(self):
        cfg_path = Path(__file__).resolve().parents[1] / "weekly_config.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        for key in ("enabled", "timezone_offset_hours", "lookback_days", "max_items", "max_per_group", "max_events", "include_events"):
            self.assertIn(key, cfg)

    def test_cross_week_intake_uses_first_seen_and_accumulates_within_week(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            archive = root / "archive"
            now1 = datetime(2026, 12, 18, 4, tzinfo=timezone.utc)  # 2026-12-18 12:00 +08, W51
            w51 = "2026-12-18T02:00:00Z"
            w50 = "2026-12-11T02:00:00Z"

            def make(iid, title, first_seen, published, score=70):
                return {"id": iid, "title": title, "url": f"https://example.org/{iid}", "item_type": "research",
                        "source_name": "Journal", "first_seen_at": first_seen, "published_at": published,
                        "assessment": {"status": "ai", "title_zh": title, "summary_zh": title, "evidence_value_score": score, "evidence_value_level": "moderate"}}

            def run(now, items, out_name, hot=None):
                out = root / out_name
                (out / "data").mkdir(parents=True)
                publish_extras(site_key="clinical", dist_dir=out, site_url="https://example.org/radar/", items=items, meta={}, now=now, hot=hot, archive_dir=archive, write_feed=True)
                return out

            # A is first collected in W51 although published in W52; B was collected in W50 although published in W51;
            # C was first collected in W51 although published in W50. Only A and C belong to W51.
            a = make("alpha", "Alpha W51 intake", w51, "2026-12-21T02:00:00Z", 92)
            b = make("beta", "Beta W50 intake", w50, "2026-12-15T02:00:00Z", 95)
            c = make("gamma", "Gamma W51 intake", w51, w50, 78)
            old_hot = {"clusters": [{"event_id": "evt-old", "title": "Last week's event", "summary": "old", "heat": 20, "importance": 80, "participant_count": 2, "first_at": "2026-12-12T02:00:00Z", "latest_at": "2026-12-13T02:00:00Z", "representative_id": "beta"}]}
            out1 = run(now1, [a, b, c], "dist1", old_hot)
            r1 = json.loads((out1 / "data/weekly.json").read_text(encoding="utf-8"))["report"]
            self.assertEqual(r1["week_id"], "2026-W51")
            ids1 = {it["id"] for sec in r1["sections"] for it in sec["items"]}
            self.assertEqual(ids1, {"alpha", "gamma"})
            self.assertEqual(r1["stats"]["new_items"], 2)
            self.assertEqual(r1["events"], [])  # W50 hot event must not leak into W51.

            # Same week, next refresh: gamma disappeared from the bounded snapshot, delta is newly collected.
            d = make("delta", "Delta W51 intake", "2026-12-18T05:00:00Z", "2026-12-18T05:00:00Z", 80)
            out2 = run(now1 + timedelta(hours=2), [a, d], "dist2")
            r2 = json.loads((out2 / "data/weekly.json").read_text(encoding="utf-8"))["report"]
            ids2 = {it["id"] for sec in r2["sections"] for it in sec["items"]}
            self.assertEqual(ids2, {"alpha", "gamma", "delta"})
            self.assertEqual(r2["stats"]["new_items"], 3)
            state = json.loads((archive / "weeklies.json").read_text(encoding="utf-8"))
            self.assertEqual(state["schema"], "weekly-archive-v2")
            self.assertEqual(state["state"]["week_id"], "2026-W51")
            self.assertEqual({x["id"] for x in state["state"]["pool"]}, {"alpha", "gamma", "delta"})

            # New week: only items first collected in W52 enter W52; old W51 archive stays frozen.
            now2 = now1 + timedelta(days=7)
            e = make("epsilon", "Epsilon W52 intake", "2026-12-21T03:00:00Z", "2026-12-10T02:00:00Z", 88)
            w51_hot = {"clusters": [{"event_id": "evt-w51", "title": "W51 event on Monday window", "summary": "old", "heat": 19, "importance": 82, "participant_count": 2, "first_at": "2026-12-18T01:00:00Z", "latest_at": "2026-12-20T15:00:00Z", "representative_id": "alpha"}]}
            out3 = run(now2, [a, b, c, d, e], "dist3", w51_hot)
            idx = json.loads((out3 / "data/weekly/index.json").read_text(encoding="utf-8"))
            self.assertEqual([w["week_id"] for w in idx["weeks"]], ["2026-W52", "2026-W51"])
            r3 = json.loads((out3 / "data/weekly.json").read_text(encoding="utf-8"))["report"]
            ids3 = {it["id"] for sec in r3["sections"] for it in sec["items"]}
            self.assertEqual(ids3, {"epsilon"})
            self.assertEqual(r3["stats"]["new_items"], 1)
            self.assertEqual(r3["events"], [])
            archived51 = json.loads((out3 / "data/weekly/2026-W51.json").read_text(encoding="utf-8"))
            ids51 = {it["id"] for sec in archived51["sections"] for it in sec["items"]}
            self.assertEqual(ids51, {"alpha", "gamma", "delta"})
            state2 = json.loads((archive / "weeklies.json").read_text(encoding="utf-8"))
            self.assertEqual(state2["state"]["week_id"], "2026-W52")
            self.assertEqual({x["id"] for x in state2["state"]["pool"]}, {"epsilon"})


if __name__ == "__main__":
    unittest.main()
