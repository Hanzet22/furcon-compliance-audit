# CLI reference

The repository CLI operates on explicitly selected local paths. It does not browse, search, fetch pages, contact organizers, or create evidence automatically. JSON is the internal structured working format; final user-facing reports should be rendered as Markdown and DOCX unless the user requests another format.

## Commands

- `furcon-audit init --event NAME --scope DESCRIPTION --output PATH.json` creates a blank report-contract v2.0.0 draft for internal editing. Optional flags are `--year`, `--location`, and `--force`.
- `furcon-audit hash CAPTURED_FILE` streams a local file and prints its SHA-256 digest for the report's `content_sha256` field. Hash the exact capture represented by the source record.
- `furcon-audit validate REPORT.json` checks schema, formats, ID uniqueness, references, and domain invariants. It does not mean the report is legally correct or approved.
- `furcon-audit release-check REPORT.json` requires final report status and current `approve` human reviews for supported concerns, high/critical assessments, and any assessment citing legal propositions.
- `furcon-audit render REPORT.json --output REPORT.md` renders Markdown.
- `furcon-audit render REPORT.json --output REPORT.docx` renders Word DOCX.
- `furcon-audit render REPORT.json --output REPORT --format both` creates `REPORT.md` and `REPORT.docx`.

Final reports must pass the release gate before sharing. Rendering a final report in either format enforces this gate. Draft reports may be rendered for internal review. Use `--force` only to replace existing output files. Legacy binary `.doc` output is unsupported; use `.docx`.

Unknown report properties are rejected. Report files larger than 10 MB are rejected by the CLI. The v1.0.0 report/API format is intentionally unsupported; no automatic migration exists. Recreate the report as described in the repository's migration guidance.
