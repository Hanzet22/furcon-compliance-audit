# Migration and compatibility

## Contract boundary

Package 3.0.0 is a clean-slate implementation with report contract 2.0.0. The previous report v1.0.0 and its engine/provider APIs are **not supported**. There is no automatic migration, compatibility wrapper, or guarantee that a v1 report can be opened by this CLI.

This is intentional: the v2 model tightens the report shape, separates validation from approval, and removes implicit search/retrieval behavior. A v1 report may omit provenance, revision, evidence, or review data now required to make an auditable record.

## Recreate a report manually

1. Keep the original v1 file unchanged as a source artifact.
2. Create a new v2 draft with `furcon-audit init`.
3. Confirm event identity, scope, source ownership, retrieval timestamps, language, and content digest from the original materials. Do not carry forward unverified assumptions as facts.
4. Re-enter short verbatim excerpts as evidence and link each to its source.
5. Rebuild claims and legal reasoning with explicit references. Re-check legal authorities for current status and jurisdiction.
6. Mark the new report as draft and validate it. Obtain a fresh human review against the new `report_revision` before setting it to final.

Do not copy an old `approved` state into v2. The review is attached to an exact revision and must be renewed.

## Package/API changes

The Python package is version 3.0.0. Its five public callable functions are `create_report`, `validate_report`, `release_check`, `render_markdown`, and `render_docx`; it also exports the constants `__version__` and `CONTRACT_VERSION`. Former provider adapters, research orchestration, v1 schemas, and old CLI argument forms were removed. Use the new `furcon-audit init|validate|release-check|render` subcommands. DOCX is supported as `.docx`; legacy `.doc` is not.
