import copy
import json
from importlib.resources import files
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator

from furcon_audit.validation import validate_report, validate_structure


ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples" / "sample-report.v2.json"


def sample_report():
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


class ReportValidationTests(unittest.TestCase):
    def test_canonical_sample_is_valid(self):
        self.assertEqual(validate_report(sample_report()), [])

    def test_schema_is_valid_draft_2020_12_and_packaged(self):
        resource = files("furcon_audit").joinpath("schemas", "report.schema.json")
        self.assertTrue(resource.is_file())
        schema = json.loads(resource.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        self.assertEqual(schema["properties"]["schema_version"]["const"], "2.0.0")

    def test_unknown_root_property_is_rejected(self):
        report = sample_report()
        report["silently_ignored"] = True
        self.assertTrue(any("Additional properties are not allowed" in e
                            for e in validate_report(report)))

    def test_missing_required_nested_field_is_rejected(self):
        report = sample_report()
        del report["evidence"][0]["location"]
        self.assertTrue(any("location" in e for e in validate_report(report)))

    def test_v1_contract_is_rejected(self):
        report = sample_report()
        report["schema_version"] = "1.0.0"
        self.assertTrue(any("2.0.0" in e for e in validate_report(report)))

    def test_missing_required_disclaimer_is_rejected(self):
        report = sample_report()
        report["limitations"].remove(
            "Preliminary review aid only; not legal advice, legal opinion, certification, or guarantee. Consult qualified local counsel for consequential decisions."
        )
        self.assertTrue(any("does not contain" in e for e in validate_report(report)))

    def test_whitespace_only_event_and_scope_text_are_rejected(self):
        for path in (("event", "name"), ("scope", "description")):
            with self.subTest(path=path):
                report = sample_report()
                report[path[0]][path[1]] = " \t\n "
                self.assertTrue(any(path[1] in error for error in validate_report(report)))

    def test_invalid_calendar_date_is_rejected(self):
        report = sample_report()
        report["legal_authorities"][0]["effective_date"] = "2026-99-44"
        self.assertTrue(any("effective_date" in e for e in validate_report(report)))

    def test_non_http_source_url_is_rejected(self):
        report = sample_report()
        report["sources"][0]["url"] = "javascript:alert(1)"
        self.assertTrue(any("url" in e for e in validate_report(report)))

    def test_unresolved_evidence_source_is_reported(self):
        report = sample_report()
        report["evidence"][0]["source_id"] = "source_missing_001"
        self.assertTrue(any("unresolved sources ID" in e for e in validate_report(report)))

    def test_duplicate_ids_are_rejected(self):
        report = sample_report()
        report["sources"].append(copy.deepcopy(report["sources"][0]))
        self.assertTrue(any("duplicate ID" in e for e in validate_report(report)))

    def test_orphan_human_review_is_rejected(self):
        report = sample_report()
        report["human_reviews"].append({
            "review_id": "review_orphan_001",
            "target_id": "assessment_missing_001",
            "report_revision": "1",
            "reviewer_role": "compliance reviewer",
            "decision": "approve",
            "reviewed_at": "2026-12-18T12:00:00Z",
            "rationale": "Reviewed.",
        })
        self.assertTrue(any("unresolved assessment ID" in e
                            for e in validate_report(report)))

    def test_duplicate_reviews_for_same_revision_are_rejected(self):
        report = sample_report()
        review = {
            "review_id": "review_sample_001",
            "target_id": "assessment_example_001",
            "report_revision": "1",
            "reviewer_role": "qualified reviewer",
            "decision": "approve",
            "reviewed_at": "2026-12-18T12:00:00Z",
            "rationale": "Reviewed.",
        }
        report["human_reviews"] = [review, dict(review, review_id="review_sample_002")]
        self.assertTrue(any("duplicate review for target and report revision" in e
                            for e in validate_report(report)))

    def test_supported_concern_requires_evidence(self):
        report = sample_report()
        assessment = report["assessments"][0]
        assessment["outcome"] = "supported_concern"
        assessment["evidence_ids"] = []
        self.assertTrue(any("supported concern requires evidence" in e
                            for e in validate_report(report)))

    def test_no_issue_cannot_claim_high_severity(self):
        report = sample_report()
        assessment = report["assessments"][0]
        assessment["outcome"] = "no_issue_observed"
        assessment["severity"] = "high"
        self.assertTrue(any("cannot have high severity" in e
                            for e in validate_report(report)))

    def test_non_object_input_returns_schema_errors(self):
        self.assertTrue(validate_structure(["not", "a", "report"]))


if __name__ == "__main__":
    unittest.main()
