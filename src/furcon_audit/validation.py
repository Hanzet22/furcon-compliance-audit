"""Strict v2 report validation and explicit final-release checks."""
from __future__ import annotations

import json
from importlib.resources import files
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


def _schema() -> dict[str, Any]:
    resource = files("furcon_audit").joinpath("schemas", "report.schema.json")
    return json.loads(resource.read_text(encoding="utf-8"))


def _format_path(path: Any) -> str:
    result = "$"
    for part in path:
        result += f"[{part}]" if isinstance(part, int) else f".{part}"
    return result


def validate_structure(report: Any) -> list[str]:
    """Validate JSON shape, required fields, enums, formats, and closed objects."""
    validator = Draft202012Validator(_schema(), format_checker=FormatChecker())
    errors = [f"{_format_path(err.absolute_path)}: {err.message}"
              for err in validator.iter_errors(report)]
    return sorted(errors)


def validate_semantics(report: dict[str, Any]) -> list[str]:
    """Check unique IDs, reference integrity, and evidence-supported concerns."""
    errors: list[str] = []
    collections = {
        "sources": "source_id",
        "evidence": "evidence_id",
        "claims": "claim_id",
        "legal_authorities": "authority_id",
        "legal_propositions": "proposition_id",
        "assessments": "assessment_id",
        "human_reviews": "review_id",
    }
    indexes: dict[str, dict[str, dict[str, Any]]] = {}
    for collection, key in collections.items():
        index: dict[str, dict[str, Any]] = {}
        for position, row in enumerate(report[collection]):
            value = row[key]
            if value in index:
                errors.append(f"{collection}[{position}].{key}: duplicate ID {value}")
            else:
                index[value] = row
        indexes[collection] = index

    relations = [
        ("evidence", "source_id", "sources"),
        ("claims", "evidence_ids", "evidence"),
        ("legal_propositions", "authority_ids", "legal_authorities"),
        ("assessments", "claim_ids", "claims"),
        ("assessments", "evidence_ids", "evidence"),
        ("assessments", "contrary_evidence_ids", "evidence"),
        ("assessments", "legal_proposition_ids", "legal_propositions"),
    ]
    for source, field, target in relations:
        target_ids = indexes[target]
        for position, row in enumerate(report[source]):
            references = row[field] if isinstance(row[field], list) else [row[field]]
            for reference in references:
                if reference not in target_ids:
                    errors.append(
                        f"{source}[{position}].{field}: unresolved {target} ID {reference}"
                    )

    assessment_ids = indexes["assessments"]
    for position, review in enumerate(report["human_reviews"]):
        if review["target_id"] not in assessment_ids:
            errors.append(
                f"human_reviews[{position}].target_id: unresolved assessment ID {review['target_id']}"
            )
    review_revisions: set[tuple[str, str]] = set()
    for position, review in enumerate(report["human_reviews"]):
        key = (review["target_id"], review["report_revision"])
        if key in review_revisions:
            errors.append(
                f"human_reviews[{position}]: duplicate review for target and report revision"
            )
        review_revisions.add(key)

    for position, assessment in enumerate(report["assessments"]):
        if assessment["outcome"] == "supported_concern":
            if not assessment["evidence_ids"]:
                errors.append(f"assessments[{position}]: supported concern requires evidence")
            if not assessment["rationale"].strip():
                errors.append(f"assessments[{position}]: supported concern requires rationale")
        if assessment["outcome"] in {"not_assessed", "not_applicable"} and assessment["severity"] not in {"none", "not_assessed"}:
            errors.append(f"assessments[{position}]: outcome is inconsistent with severity")
        if assessment["outcome"] == "no_issue_observed" and assessment["severity"] in {"high", "critical"}:
            errors.append(f"assessments[{position}]: no_issue_observed cannot have high severity")
        if set(assessment["evidence_ids"]) & set(assessment["contrary_evidence_ids"]):
            errors.append(f"assessments[{position}]: evidence cannot be both supporting and contrary")

    for position, claim in enumerate(report["claims"]):
        if claim["claim_type"] != "user_supplied_fact" and not claim["evidence_ids"]:
            errors.append(f"claims[{position}]: non-user claim requires linked evidence")

    return sorted(errors)


def validate_report(report: Any) -> list[str]:
    """Return deterministic structural and semantic validation errors."""
    structural = validate_structure(report)
    if structural:
        return structural
    return validate_semantics(report)


def _requires_human_review(assessment: dict[str, Any]) -> bool:
    return (
        assessment["outcome"] == "supported_concern"
        or assessment["severity"] in {"high", "critical"}
        or bool(assessment["legal_proposition_ids"])
    )


def release_check(report: Any) -> list[str]:
    """Check that a report is finalizable and consequential conclusions are reviewed.

    Drafts may validate cleanly without approvals. This separate gate prevents a
    schema validator from confusing structural validity with human sign-off.
    """
    errors = validate_report(report)
    if errors:
        return errors
    release_errors: list[str] = []
    if report["status"] != "final":
        release_errors.append("$.status: release requires status 'final'")
    reviews_by_target: dict[str, list[dict[str, Any]]] = {}
    for review in report["human_reviews"]:
        reviews_by_target.setdefault(review["target_id"], []).append(review)
    for position, assessment in enumerate(report["assessments"]):
        if not _requires_human_review(assessment):
            continue
        matching = [
            review for review in reviews_by_target.get(assessment["assessment_id"], [])
            if review["report_revision"] == report["report_revision"]
            and review["decision"] == "approve"
        ]
        if not matching:
            release_errors.append(
                f"assessments[{position}]: current approved human review required for release"
            )
    return sorted(release_errors)
