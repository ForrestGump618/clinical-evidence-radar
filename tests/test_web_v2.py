import unittest
from pathlib import Path


class WebV2Tests(unittest.TestCase):
    def test_web_renders_v2_dimensions_and_event_identity_without_inventing_missing_values(self):
        root = Path(__file__).resolve().parents[1]
        js = (root / "web" / "assets" / "app.js").read_text(encoding="utf-8")
        css = (root / "web" / "assets" / "app.css").read_text(encoding="utf-8")
        for token in ("evidenceDimensionsHtml", "evidence_dimensions", "methodology_quality", "benefit_risk", "importance", "version_history", "update_count", "c.importance != null"):
            self.assertIn(token, js)
        self.assertIn("score === null ? '未知'", js)  # unknown AI dimension stays unknown, not zero/fabricated
        self.assertIn(".ev-dimensions", css)
        self.assertIn(".hot-importance", css)


if __name__ == "__main__":
    unittest.main()
