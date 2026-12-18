import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from docx import Document

from furcon_audit.cli import main


SAMPLE = Path(__file__).resolve().parents[1] / "examples" / "sample-report.v2.json"


class CliTests(unittest.TestCase):
    def test_init_validate_and_render(self):
        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "draft.json"
            markdown_path = Path(directory) / "draft.md"
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["init", "--event", "Test Con", "--scope",
                                       "Review public policy", "--output", str(report_path)]), 0)
                self.assertEqual(main(["validate", str(report_path)]), 0)
                self.assertEqual(main(["render", str(report_path), "--output",
                                       str(markdown_path)]), 0)
            self.assertEqual(json.loads(report_path.read_text())["status"], "draft")
            self.assertIn("Compliance Review", markdown_path.read_text())

    def test_render_both_formats(self):
        with tempfile.TemporaryDirectory() as directory:
            prefix = Path(directory) / "audit"
            self.assertEqual(main(["render", str(SAMPLE), "--output", str(prefix),
                                   "--format", "both"]), 0)
            markdown_path = prefix.with_suffix(".md")
            docx_path = prefix.with_suffix(".docx")
            self.assertTrue(markdown_path.is_file())
            self.assertTrue(docx_path.is_file())
            paragraphs = Document(docx_path).paragraphs
            self.assertIn("Example Convention", "\n".join(p.text for p in paragraphs))

    def test_render_infers_docx_and_rejects_legacy_doc(self):
        with tempfile.TemporaryDirectory() as directory:
            docx_path = Path(directory) / "audit.docx"
            self.assertEqual(main(["render", str(SAMPLE), "--output", str(docx_path)]), 0)
            self.assertTrue(docx_path.is_file())
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                result = main(["render", str(SAMPLE), "--output",
                               str(Path(directory) / "audit.doc")])
            self.assertEqual(result, 2)
            self.assertIn("legacy .doc output is not supported", errors.getvalue())

    def test_render_both_does_not_partially_write_when_output_exists(self):
        with tempfile.TemporaryDirectory() as directory:
            prefix = Path(directory) / "audit"
            markdown_path = prefix.with_suffix(".md")
            markdown_path.write_text("keep existing", encoding="utf-8")
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                result = main(["render", str(SAMPLE), "--output", str(prefix),
                               "--format", "both"])
            self.assertEqual(result, 2)
            self.assertEqual(markdown_path.read_text(encoding="utf-8"), "keep existing")
            self.assertFalse(prefix.with_suffix(".docx").exists())
            self.assertIn("output already exists", errors.getvalue())

    def test_release_check_fails_for_draft(self):
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            result = main(["release-check", str(SAMPLE)])
        self.assertEqual(result, 1)
        self.assertIn("status 'final'", errors.getvalue())

    def test_render_final_requires_release_approval(self):
        with tempfile.TemporaryDirectory() as directory:
            report = json.loads(SAMPLE.read_text(encoding="utf-8"))
            report["status"] = "final"
            report_path = Path(directory) / "final.json"
            output_path = Path(directory) / "final.md"
            report_path.write_text(json.dumps(report), encoding="utf-8")
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                result = main(["render", str(report_path), "--output", str(output_path)])
            self.assertEqual(result, 1)
            self.assertFalse(output_path.exists())
            self.assertIn("current approved human review required", errors.getvalue())

    def test_malformed_json_returns_user_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.json"
            path.write_text("{no", encoding="utf-8")
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                result = main(["validate", str(path)])
            self.assertEqual(result, 2)
            self.assertIn("cannot read JSON report", errors.getvalue())

    def test_duplicate_json_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.json"
            path.write_text('{"status":"draft","nested":{"x":1,"x":2}}', encoding="utf-8")
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                result = main(["validate", str(path)])
            self.assertEqual(result, 2)
            self.assertIn("duplicate JSON object key", errors.getvalue())

    def test_deep_json_returns_controlled_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "deep.json"
            path.write_text("[" * 10000 + "0" + "]" * 10000, encoding="utf-8")
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                result = main(["validate", str(path)])
            self.assertEqual(result, 2)
            self.assertIn("cannot read JSON report", errors.getvalue())

    def test_hash_command_matches_sha256(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "capture.txt"
            path.write_bytes(b"policy capture")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = main(["hash", str(path)])
            self.assertEqual(result, 0)
            self.assertEqual(output.getvalue().strip(),
                             hashlib.sha256(b"policy capture").hexdigest())

    def test_init_does_not_overwrite_without_force(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "existing.json"
            path.write_text("keep this", encoding="utf-8")
            errors = io.StringIO()
            with contextlib.redirect_stderr(errors):
                result = main(["init", "--event", "Test Con", "--scope", "Review",
                               "--output", str(path)])
            self.assertEqual(result, 2)
            self.assertEqual(path.read_text(encoding="utf-8"), "keep this")
            self.assertIn("use --force", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
