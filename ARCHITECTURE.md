# Architecture

## Design goals

- Make the local core deterministic and network-free.
- Keep legal/factual conclusions explicitly linked to traceable evidence.
- Reject unknown report fields rather than silently accepting drift.
- Distinguish schema validity from legal/human approval.
- Keep packaged and source-tree behavior identical.

## Components

- `report.py`: minimal draft factory, stable JSON serialization, deterministic Markdown and DOCX renderers.
- `validation.py`: JSON Schema Draft 2020-12 validation, cross-reference checks, domain invariants, and separate release gate.
- `cli.py`: explicit-path local CLI. It never opens a network connection or discovers sources.
- `schemas/report.schema.json`: the canonical v2.0.0 format, bundled as package data.
- `SKILL.md`: agent workflow for clause-level legal research, bounded completeness, evidence-led analysis, and Markdown/DOCX delivery; it is guidance, not an automated crawler.

## Validation layers

1. **Structure:** required properties, formats, enums, field types, and closed objects.
2. **Semantics:** unique record IDs, resolvable references, evidence required for supported concerns, and consistent outcome/severity combinations.
3. **Release:** report must be `final`; supported concerns, high/critical assessments, and assessments citing legal propositions require an `approve` human review that matches the exact current report revision.

Drafts can pass structural and semantic validation without passing release checks. This is deliberate: a report can be well-formed while still awaiting substantive review.

## Non-goals

The v3 rewrite's CLI does not fetch pages, search the web, infer jurisdiction, or determine legality. The separate agent skill can research public primary sources, but it must define scope and cannot guarantee that no other law applies. Provider integrations and automated evidence extraction are removed to reduce hidden side effects and preserve human control over source selection. DOCX is supported; legacy DOC, HTML, and PDF are not.
