from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ce.assess import rule_assessment
from ce.taxonomy import SPECIALTIES, classify_specialty


class CoreTests(unittest.TestCase):
    def test_specialty_classification(self):
        self.assertEqual(classify_specialty("A randomized trial of chemotherapy in breast cancer")[0], "oncology")
        self.assertEqual(classify_specialty("Atrial fibrillation and transcatheter heart valve therapy")[0], "cardiology")
        self.assertEqual(classify_specialty("Psoriasis biologic therapy in skin disease")[0], "dermatology")
        self.assertEqual(classify_specialty("glp-1 receptor agonist for diabetes and obesity")[0], "endocrinology")

    def test_specialties_are_unique(self):
        ids = [s["id"] for s in SPECIALTIES]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 15)

    def test_rule_assessment_pending_for_ongoing(self):
        item = {"item_type": "trial", "phase_label": "III", "status": "Recruiting", "trial_results": {"ongoing": True, "has_results": False, "primary_outcomes": []}}
        a = rule_assessment(item)
        self.assertEqual(a["status"], "rule")
        self.assertEqual(a["clarity_level"], "pending")
        self.assertEqual(a["adds_new_evidence"], "uncertain")

    def test_significance_alone_does_not_establish_clarity(self):
        item = {"item_type": "trial", "phase_label": "III", "status": "Completed", "trial_results": {"ongoing": False, "has_results": True, "primary_outcomes": [{"title": "OS", "analyses": [{"p_value": "0.001"}]}]}}
        a = rule_assessment(item)
        self.assertEqual(a["clarity_level"], "unclear")
        self.assertEqual(a["evidence_value_level"], "moderate")
        item["trial_results"]["primary_outcomes"][0]["analyses"][0]["p_value"] = "0.8"
        self.assertEqual(rule_assessment(item)["evidence_value_score"], a["evidence_value_score"])

    def test_guideline_rule(self):
        item = {"item_type": "guideline", "guideline": {"guideline_type": "临床实践指南", "journal": "J Test"}}
        a = rule_assessment(item)
        self.assertEqual(a["status"], "rule")
        self.assertEqual(a["evidence_value_score"], 60)


if __name__ == "__main__":
    unittest.main()

