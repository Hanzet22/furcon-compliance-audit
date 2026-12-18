# Changelog

## Unreleased — package 3.0.0 / report contract 2.0.0

- Rebuilt the report model and strict JSON Schema from scratch.
- Replaced the former research/provider orchestration with local-only initialization, validation, release checking, and Markdown/DOCX rendering.
- Added a clause-level regulatory research protocol covering applicability elements, exceptions, amendments, contrary authority, enforcement, and bounded completeness.
- Added explicit source/evidence/claim/legal-proposition/assessment/review links and exact-revision human approval gates.
- Bundled the canonical schema in distributions and added isolated-wheel verification.
- Removed v1.0.0 report/API compatibility and automatic migration; see `MIGRATION.md`.
- Clarified that Markdown and DOCX are the final report formats, JSON is internal working data by default, and the tool does not determine legal compliance.
