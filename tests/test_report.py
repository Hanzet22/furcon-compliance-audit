import json
from io import BytesIO
from pathlib import Path
import unittest

from docx import Document

from furcon_audit.report import create_report, render_docx, render_markdown
from furcon_audit.validation import validate_report


SAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sample-report.v2.json"


def sample_report():
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


def approval(report):
    return {
        "review_id": "review_current_001",
        "target_id": "assessment_example_001",
        "report_revision": report["report_revision"],
        "reviewer_role": "qualified reviewer",
        "decision": "approve",
        "reviewed_at": "2026-12-18T13:00:00Z",
        "rationale": "Approved for the stated scope and report revision.",
    }


class ReportOutputTests(unittest.TestCase):
    def test_factory_creates_a_valid_draft(self):
        report = create_report("Example Con", "Review public attendee policies", event_year=2026)
        self.assertEqual(report["status"], "draft")
        self.assertEqual(validate_report(report), [])

    def test_factory_rejects_boolean_year(self):
        with self.assertRaises(ValueError):
            create_report("Example Con", "Review policies", event_year=True)

    def test_factory_rejects_non_string_location(self):
        with self.assertRaises(ValueError):
            create_report("Example Con", "Review policies", event_location=42)

    def test_renderer_is_deterministic_and_contains_disclaimer(self):
        report = sample_report()
        first = render_markdown(report)
        self.assertEqual(first, render_markdown(report))
        self.assertIn("not legal advice", first)
        self.assertIn("Example Privacy Notice", first)

    def test_untrusted_markdown_text_is_inert(self):
        report = sample_report()
        report["event"]["name"] = "<script>alert(1)</script>\n# injected"
        output = render_markdown(report)
        self.assertNotIn("<script>", output)
        self.assertNotIn("\n# injected", output)
        self.assertIn("&lt;script&gt;", output)

    def test_renderer_rejects_invalid_urls(self):
        report = sample_report()
        report["sources"][0]["url"] = "javascript:alert(1)"
        with self.assertRaisesRegex(ValueError, "not renderable"):
            render_markdown(report)

    def test_renderer_includes_legal_basis_and_human_review_details(self):
        report = sample_report()
        report["status"] = "final"
        report["human_reviews"].append(approval(report))
        output = render_markdown(report)
        self.assertIn("Legal basis (not a legal conclusion)", output)
        self.assertIn("Illustrative proposition", output)
        self.assertIn("SYNTHETIC PLACEHOLDER", output)
        self.assertIn("approve by qualified reviewer", output)
        self.assertIn("Approved for the stated scope and report revision", output)

    def test_unapproved_final_report_cannot_be_rendered(self):
        report = sample_report()
        report["status"] = "final"
        with self.assertRaisesRegex(ValueError, "current approved human review required"):
            render_markdown(report)

    def test_docx_contains_legal_basis_sources_and_disclaimer(self):
        report = sample_report()
        report["status"] = "final"
        report["human_reviews"].append(approval(report))
        document = Document(BytesIO(render_docx(report)))
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)
        self.assertIn("Preliminary review aid only; not legal advice", text)
        self.assertIn("Illustrative proposition", text)
        self.assertIn("SYNTHETIC PLACEHOLDER", text)
        self.assertIn("Example Privacy Notice", text)
        self.assertIn("Claims register", text)
        self.assertIn("Evidence register", text)
        self.assertIn("Legal authorities and propositions", text)
        self.assertIn("Approved for the stated scope and report revision", text)

    def test_unapproved_final_report_cannot_be_rendered_as_docx(self):
        report = sample_report()
        report["status"] = "final"
        with self.assertRaisesRegex(ValueError, "current approved human review required"):
            render_docx(report)


if __name__ == "__main__":
    unittest.main()
