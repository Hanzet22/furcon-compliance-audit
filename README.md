# FurCon Compliance Audit

**Package 3.0.0 · Report contract 2.0.0 · MIT**

A local toolkit and agent workflow for evidence-traceable preliminary reviews of convention policies, privacy notices, registration terms, and codes of conduct. It structures research and review; it does not decide legal compliance.

> Preliminary review aid only; not legal advice, legal opinion, certification, or guarantee. Consult qualified local counsel for consequential decisions.

## What changed

This is a clean-slate rewrite. It replaces the former research-provider orchestration and report contract with a local-only core: strict report schema, cross-reference validation, a separate human-review release gate, and Markdown/DOCX renderers. The CLI makes no network requests and does not retrieve pages, contact organizers, submit forms, or create evidence automatically. Research sources and quoted evidence must be supplied and checked by a human or an explicitly authorized research workflow. The companion skill requires provision-level regulatory analysis and paired Markdown/Word deliverables.

Package version and report-contract version are separate. The package is `3.0.0`; the canonical report schema is `2.0.0`. **The previous v1.0.0 contract is not supported, and there is no automatic v1 migration.** See [MIGRATION.md](MIGRATION.md).

## Install

Python 3.10 or later is required.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e .
```

## Quick start

Create and edit an internal structured draft, validate it, and render the user-facing Markdown and DOCX files:

```bash
furcon-audit init \
  --event "Example Convention" \
  --year 2026 \
  --scope "Public review of registration terms and privacy notice" \
  --output audit.json

furcon-audit validate audit.json
furcon-audit render audit.json --output audit --format both
furcon-audit hash captured-page.html
```

The command above creates `audit.md` and `audit.docx`. JSON is an internal structured working format for the CLI, not the default user-facing deliverable. The `hash` command streams a local capture and prints its SHA-256 digest for the `content_sha256` source field. `init` and `render` refuse to overwrite existing files unless you explicitly pass `--force`.

Use `furcon-audit release-check audit.json` only after changing the report status to `final` and attaching current human approvals to every consequential assessment. A report can be structurally valid as a draft without passing release checks. **A final report must pass `release-check` before sharing.** The `render` command applies this same release gate to final reports; draft reports may still be rendered for internal review.

## Report model

The v2 report keeps distinct, linked records for:

- **Sources:** URLs, publisher, source kind, officiality assessment, retrieval timestamp, language, and SHA-256 content digest.
- **Evidence:** bounded verbatim excerpts linked to a source, with page/section location, capture time, and translation status.
- **Claims:** factual statements linked to evidence where available.
- **Legal authorities and propositions:** jurisdiction, official source, legal status, provision, and proposition-to-authority links.
- **Assessments:** outcome, severity, confidence, rationale, supporting and contrary evidence, legal propositions, affected activity, and suggested follow-up.
- **Human reviews:** reviewer role, decision, rationale, target assessment, and exact report revision reviewed.

The internal JSON Schema is distributed inside the wheel and can be loaded through `furcon_audit/schemas/report.schema.json`. Unknown properties are rejected. Semantic validation checks unique IDs and reference integrity. The final report renderers produce Markdown and Word DOCX; DOCX includes the findings, cited legal propositions and authorities, supporting and contrary evidence, reviews, limitations, and disclaimer.

## Review and release

`validate` answers whether the report is structurally and referentially sound. `release-check` is a separate gate: the report must be `final`, and each supported concern, high/critical severity assessment, or assessment relying on legal propositions must have an `approve` review matching the current `report_revision`. Any material edit should increment the revision and requires fresh approval. Run this gate before sharing a final report; rendering a final report also enforces it.

Applicability is fact-specific. Do not infer it solely from attendee nationality, website accessibility, or the presence/absence of one clause. Preserve contrary evidence, distinguish unknown from absent, and do not treat failed searches or inaccessible pages as proof of non-compliance.

## Security and data handling

The CLI reads and writes only paths explicitly given to it and performs no network access. Do not place credentials, sensitive attendee data, or unnecessary personal data in a report. Treat collected page content as untrusted. Never bypass authentication, paywalls, CAPTCHAs, robots restrictions, or access controls. Do not submit forms or contact organizers through this tool.

## Output formats

Markdown and DOCX are implemented report formats. Legacy binary `.doc`, HTML, and PDF are not generated. JSON remains the CLI's internal structured input format; do not deliver it as the final audit report unless requested.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
furcon-audit validate examples/sample-report.v2.json
```

CI tests Python 3.10–3.13, builds a wheel, validates a sample report from the isolated wheel installation, and exercises the CLI.
