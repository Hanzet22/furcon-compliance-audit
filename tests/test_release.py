import copy
import json
from pathlib import Path
import unittest

from furcon_audit.validation import release_check


SAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sample-report.v2.json"


def sample_report():
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


def approved_review(report, *, revision=None):
    return {
        "review_id": "review_assessment_001",
        "target_id": "assessment_example_001",
        "report_revision": revision or report["report_revision"],
        "reviewer_role": "qualified reviewer",
        "decision": "approve",
        "reviewed_at": "2026-12-18T12:45:00Z",
        "rationale": "Reviewed for the stated scope and revision.",
    }


class ReleaseGateTests(unittest.TestCase):
    def test_draft_is_not_releasable(self):
        report = sample_report()
        errors = release_check(report)
        self.assertTrue(any("status 'final'" in error for error in errors))

    def test_legal_analysis_requires_current_human_approval(self):
        report = sample_report()
        report["status"] = "final"
        errors = release_check(report)
        self.assertTrue(any("current approved human review required" in error
                            for error in errors))

    def test_approved_current_review_passes(self):
        report = sample_report()
        report["status"] = "final"
        report["human_reviews"].append(approved_review(report))
        self.assertEqual(release_check(report), [])

    def test_stale_review_does_not_pass(self):
        report = sample_report()
        report["status"] = "final"
        report["human_reviews"].append(approved_review(report, revision="0"))
        self.assertTrue(any("current approved human review required" in error
                            for error in release_check(report)))

    def test_non_approved_decision_does_not_pass(self):
        report = sample_report()
        report["status"] = "final"
        review = approved_review(report)
        review["decision"] = "request_changes"
        report["human_reviews"].append(review)
        self.assertTrue(any("current approved human review required" in error
                            for error in release_check(report)))

    def test_high_severity_requires_review_even_without_legal_proposition(self):
        report = sample_report()
        assessment = report["assessments"][0]
        assessment["outcome"] = "needs_clarification"
        assessment["severity"] = "critical"
        assessment["legal_proposition_ids"] = []
        report["status"] = "final"
        self.assertTrue(any("current approved human review required" in error
                            for error in release_check(report)))


if __name__ == "__main__":
    unittest.main()
