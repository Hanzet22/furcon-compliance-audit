"""Canonical report factory and deterministic Markdown/DOCX renderers."""
from __future__ import annotations

from datetime import datetime, timezone
from html import escape
from io import BytesIO
import json
import re
from typing import Any
from uuid import uuid4

from docx import Document

from .version import CONTRACT_VERSION

DISCLAIMER = (
    "Preliminary review aid only; not legal advice, legal opinion, certification, "
    "or guarantee. Consult qualified local counsel for consequential decisions."
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def create_report(event_name: str, scope_description: str, *,
                  event_year: int | None = None, event_location: str | None = None,
                  report_id: str | None = None, report_revision: str = "1") -> dict[str, Any]:
    """Create a minimal valid draft report; it performs no network requests."""
    if not isinstance(event_name, str) or not event_name.strip():
        raise ValueError("event_name must be a non-empty string")
    if not isinstance(scope_description, str) or not scope_description.strip():
        raise ValueError("scope_description must be a non-empty string")
    if event_year is not None and (
        not isinstance(event_year, int) or isinstance(event_year, bool)
        or not 1900 <= event_year <= 2200
    ):
        raise ValueError("event_year must be an integer from 1900 to 2200 or None")
    if event_location is not None and not isinstance(event_location, str):
        raise ValueError("event_location must be a string or None")
    if not isinstance(report_revision, str) or not report_revision.strip() or len(report_revision) > 80:
        raise ValueError("report_revision must contain 1 to 80 characters")
    if report_id is not None and re.fullmatch(r"[a-z][a-z0-9_-]{2,63}", report_id) is None:
        raise ValueError("report_id must be a lowercase identifier of 3 to 64 characters")
    selected_id = report_id if report_id is not None else f"report_{uuid4().hex[:16]}"
    return {
        "schema_version": CONTRACT_VERSION,
        "report_id": selected_id,
        "report_revision": report_revision,
        "status": "draft",
        "generated_at": utc_now(),
        "event": {
            "name": event_name.strip(),
            "year": event_year,
            "location": event_location.strip() if isinstance(event_location, str) and event_location.strip() else None,
            "organizer": None,
            "official_url": None,
        },
        "scope": {
            "description": scope_description.strip(),
            "categories": [],
            "jurisdictions": [],
            "period_start": None,
            "period_end": None,
        },
        "sources": [],
        "evidence": [],
        "claims": [],
        "legal_authorities": [],
        "legal_propositions": [],
        "assessments": [],
        "human_reviews": [],
        "limitations": [DISCLAIMER],
        "assumptions": [],
        "unresolved_questions": [],
    }


def dumps_report(report: dict[str, Any]) -> str:
    """Serialize canonical JSON with stable key order and a trailing newline."""
    return json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _text(value: Any) -> str:
    escaped = escape(str(value), quote=True).replace("\r\n", "\n").replace("\r", "\n")
    escaped = re.sub(r"([\\`*_{}\[\]()#+\-.!|>])", r"\\\1", escaped)
    return escaped.replace("\n", "<br>")


def render_markdown(report: dict[str, Any]) -> str:
    """Render a valid report without executing embedded content.

    Final reports must also pass the human-review release gate before rendering.
    """
    if not isinstance(report, dict):
        raise ValueError("report must be an object")
    from .validation import release_check, validate_report

    errors = release_check(report) if report.get("status") == "final" else validate_report(report)
    if errors:
        raise ValueError("report is not renderable: " + "; ".join(errors))
    event = report["event"]
    scope = report["scope"]
    evidence_by_id = {row["evidence_id"]: row for row in report["evidence"]}
    claims_by_id = {row["claim_id"]: row for row in report["claims"]}
    propositions_by_id = {
        row["proposition_id"]: row for row in report["legal_propositions"]
    }
    authorities_by_id = {
        row["authority_id"]: row for row in report["legal_authorities"]
    }
    lines = [
        f"# {_text(event['name'])} — Compliance Review",
        "",
        f"**Status:** {_text(report['status'])}  ",
        f"**Revision:** {_text(report['report_revision'])}  ",
        f"**Generated:** {_text(report['generated_at'])}",
        "",
        "> Preliminary review aid only; not legal advice, legal opinion, certification, or guarantee. Consult qualified local counsel for consequential decisions.",
        "",
        "## Event and scope",
        "",
        f"- **Year:** {_text(event['year'] if event['year'] is not None else 'Not specified')}",
        f"- **Location:** {_text(event['location'] or 'Not specified')}",
        f"- **Organizer:** {_text(event['organizer'] or 'Not specified')}",
        f"- **Official event URL:** `{_text(event['official_url'] or 'Not supplied')}`",
        f"- **Scope:** {_text(scope['description'])}",
        f"- **Categories:** {_text(', '.join(scope['categories']) or 'Not specified')}",
        f"- **Jurisdictions:** {_text(', '.join(scope['jurisdictions']) or 'Not specified')}",
        f"- **Review period:** {_text(scope['period_start'] or 'Unspecified')} to {_text(scope['period_end'] or 'unspecified')}",
        "",
        "## Assessment summary",
        "",
    ]
    assessments = report["assessments"]
    if not assessments:
        lines.extend(["No assessments recorded.", ""])
    for item in assessments:
        lines.extend([
            f"### {_text(item['category'])} — {_text(item['outcome'])}",
            "",
            f"- **Severity:** {_text(item['severity'])}",
            f"- **Confidence:** {_text(item['confidence'])}",
            f"- **Rationale:** {_text(item['rationale'])}",
        ])
        if item["affected_actor"]:
            lines.append(f"- **Affected actor:** {_text(item['affected_actor'])}")
        if item["affected_activity"]:
            lines.append(f"- **Affected activity:** {_text(item['affected_activity'])}")
        if item["recommendation"]:
            lines.append(f"- **Suggested follow-up:** {_text(item['recommendation'])}")
        if item["claim_ids"]:
            lines.extend(["", "**Linked claims:**"])
            for claim_id in item["claim_ids"]:
                claim = claims_by_id[claim_id]
                lines.append(
                    f"- `{_text(claim_id)}` ({_text(claim['claim_type'])}): {_text(claim['statement'])}"
                )
        for label, field in (("Supporting evidence", "evidence_ids"),
                             ("Contrary evidence", "contrary_evidence_ids")):
            if item[field]:
                lines.extend(["", f"**{label}:**"])
            for evidence_id in item[field]:
                evidence = evidence_by_id.get(evidence_id)
                if evidence:
                    lines.append(
                        f"- `{_text(evidence_id)}` ({_text(evidence['location'])}; "
                        f"language: {_text(evidence['language'])}; "
                        f"translation: {_text(evidence['translation_status'])}): “{_text(evidence['excerpt'])}”"
                    )
        if item["legal_proposition_ids"]:
            lines.extend(["", "**Legal basis (not a legal conclusion):**"])
            for proposition_id in item["legal_proposition_ids"]:
                proposition = propositions_by_id[proposition_id]
                provision = proposition["provision_reference"] or "No provision specified"
                lines.append(
                    f"- `{_text(proposition_id)}` ({_text(proposition['binding_status'])}; "
                    f"provision: {_text(provision)}): {_text(proposition['statement'])}"
                )
                for authority_id in proposition["authority_ids"]:
                    authority = authorities_by_id[authority_id]
                    citation = authority["citation"] or "No citation supplied"
                    url = authority["official_url"] or "No official URL supplied"
                    lines.append(
                        f"  - Authority `{_text(authority_id)}`: {_text(authority['title'])}; "
                        f"{_text(authority['issuer'])}; {_text(authority['jurisdiction'])}; "
                        f"citation: {_text(citation)}; status: {_text(authority['status'])}; "
                        f"URL: `{_text(url)}`; checked {_text(authority['checked_at'])}."
                    )
        reviews = [review for review in report["human_reviews"]
                   if review["target_id"] == item["assessment_id"]]
        lines.extend(["", "**Human review:**"])
        if reviews:
            for review in reviews:
                lines.append(
                    f"- {_text(review['decision'])} by {_text(review['reviewer_role'])} "
                    f"on {_text(review['reviewed_at'])}, report revision "
                    f"`{_text(review['report_revision'])}`: {_text(review['rationale'])}"
                )
        else:
            lines.append("- No review recorded.")
        lines.append("")

    lines.extend(["## Claims register", ""])
    if not report["claims"]:
        lines.extend(["No claims recorded.", ""])
    for claim in report["claims"]:
        lines.append(
            f"- `{_text(claim['claim_id'])}` ({_text(claim['claim_type'])}; "
            f"actor: {_text(claim['actor'] or 'unspecified')}; "
            f"activity: {_text(claim['activity'] or 'unspecified')}; "
            f"evidence: {_text(', '.join(claim['evidence_ids']) or 'none')}): "
            f"{_text(claim['statement'])}"
        )

    lines.extend(["", "## Evidence register", ""])
    if not report["evidence"]:
        lines.extend(["No evidence recorded.", ""])
    for evidence in report["evidence"]:
        lines.append(
            f"- `{_text(evidence['evidence_id'])}` from `{_text(evidence['source_id'])}`; "
            f"{_text(evidence['location'])}; captured {_text(evidence['captured_at'])}; "
            f"language: {_text(evidence['language'])}; "
            f"translation: {_text(evidence['translation_status'])}: “{_text(evidence['excerpt'])}”"
        )

    lines.extend(["", "## Legal authorities and propositions", ""])
    if not report["legal_authorities"] and not report["legal_propositions"]:
        lines.extend(["No legal authorities or propositions recorded.", ""])
    for authority in report["legal_authorities"]:
        lines.append(
            f"- Authority `{_text(authority['authority_id'])}` — {_text(authority['title'])}; "
            f"issuer: {_text(authority['issuer'])}; jurisdiction: {_text(authority['jurisdiction'])}; "
            f"type: {_text(authority['authority_type'])}; citation: "
            f"{_text(authority['citation'] or 'not supplied')}; status: {_text(authority['status'])}; "
            f"effective: {_text(authority['effective_date'] or 'unspecified')}; "
            f"URL: `{_text(authority['official_url'] or 'not supplied')}`; "
            f"checked {_text(authority['checked_at'])}."
        )
    for proposition in report["legal_propositions"]:
        lines.append(
            f"- Proposition `{_text(proposition['proposition_id'])}` — "
            f"{_text(proposition['statement'])}; provision: "
            f"{_text(proposition['provision_reference'] or 'unspecified')}; "
            f"force: {_text(proposition['binding_status'])}; authorities: "
            f"{_text(', '.join(proposition['authority_ids']))}; checked "
            f"{_text(proposition['checked_at'])}."
        )

    lines.extend(["", "## Sources", ""])
    if not report["sources"]:
        lines.extend(["No sources recorded.", ""])
    for source in report["sources"]:
        lines.append(
            f"- `{_text(source['source_id'])}` — {_text(source['title'])}; "
            f"URL: `{_text(source['url'])}`; {_text(source['publisher'])}; {_text(source['source_type'])}; "
            f"officiality: {_text(source['officiality'])}; retrieved {_text(source['retrieved_at'])}; "
            f"SHA-256: `{_text(source['content_sha256'])}`"
        )
    lines.extend(["", "## Limitations", ""])
    additional_limitations = [item for item in report["limitations"] if item != DISCLAIMER]
    if additional_limitations:
        lines.extend(f"- {_text(item)}" for item in additional_limitations)
    else:
        lines.append("- No additional scope limitations recorded.")
    lines.append("")
    if report["assumptions"]:
        lines.extend(["## Assumptions", ""])
        lines.extend(f"- {_text(item)}" for item in report["assumptions"])
        lines.append("")
    if report["unresolved_questions"]:
        lines.extend(["## Unresolved questions", ""])
        lines.extend(f"- {_text(item)}" for item in report["unresolved_questions"])
        lines.append("")
    return "\n".join(lines)



def render_docx(report: dict[str, Any]) -> bytes:
    """Render a validated report as a Word .docx document."""
    if not isinstance(report, dict):
        raise ValueError("report must be an object")
    from .validation import release_check, validate_report

    errors = release_check(report) if report.get("status") == "final" else validate_report(report)
    if errors:
        raise ValueError("report is not renderable: " + "; ".join(errors))

    document = Document()
    document.core_properties.title = f"{report['event']['name']} — Compliance Review"
    document.core_properties.subject = "Preliminary, evidence-traceable policy and regulatory review"
    document.core_properties.keywords = "compliance audit, preliminary review, evidence"
    event = report["event"]
    scope = report["scope"]
    evidence_by_id = {row["evidence_id"]: row for row in report["evidence"]}
    claims_by_id = {row["claim_id"]: row for row in report["claims"]}
    propositions_by_id = {row["proposition_id"]: row for row in report["legal_propositions"]}
    authorities_by_id = {row["authority_id"]: row for row in report["legal_authorities"]}

    document.add_heading(f"{event['name']} — Compliance Review", 0)
    for label, value in (
        ("Status", report["status"]),
        ("Report revision", report["report_revision"]),
        ("Generated", report["generated_at"]),
    ):
        paragraph = document.add_paragraph()
        paragraph.add_run(f"{label}: ").bold = True
        paragraph.add_run(str(value))
    disclaimer = document.add_paragraph()
    disclaimer.add_run(DISCLAIMER).italic = True

    document.add_heading("Event and scope", level=1)
    event_fields = (
        ("Year", event["year"] if event["year"] is not None else "Not specified"),
        ("Location", event["location"] or "Not specified"),
        ("Organizer", event["organizer"] or "Not specified"),
        ("Official event URL", event["official_url"] or "Not supplied"),
        ("Scope", scope["description"]),
        ("Categories", ", ".join(scope["categories"]) or "Not specified"),
        ("Jurisdictions", "; ".join(scope["jurisdictions"]) or "Not specified"),
        ("Review period", f"{scope['period_start'] or 'Unspecified'} to {scope['period_end'] or 'unspecified'}"),
    )
    for label, value in event_fields:
        paragraph = document.add_paragraph()
        paragraph.add_run(f"{label}: ").bold = True
        paragraph.add_run(str(value))

    document.add_heading("Assessment summary", level=1)
    if not report["assessments"]:
        document.add_paragraph("No assessments recorded.")
    for item in report["assessments"]:
        document.add_heading(f"{item['category']} — {item['outcome']}", level=2)
        for label, value in (
            ("Severity", item["severity"]),
            ("Confidence", item["confidence"]),
            ("Rationale", item["rationale"]),
            ("Affected actor", item["affected_actor"]),
            ("Affected activity", item["affected_activity"]),
            ("Suggested follow-up", item["recommendation"]),
        ):
            if value:
                paragraph = document.add_paragraph()
                paragraph.add_run(f"{label}: ").bold = True
                paragraph.add_run(str(value))

        if item["claim_ids"]:
            document.add_heading("Linked claims", level=3)
            for claim_id in item["claim_ids"]:
                claim = claims_by_id[claim_id]
                document.add_paragraph(
                    f"[{claim_id}] ({claim['claim_type']}) {claim['statement']}",
                    style="List Bullet",
                )

        for heading, field in (
            ("Supporting evidence", "evidence_ids"),
            ("Contrary evidence", "contrary_evidence_ids"),
        ):
            if not item[field]:
                continue
            document.add_heading(heading, level=3)
            for evidence_id in item[field]:
                evidence = evidence_by_id[evidence_id]
                document.add_paragraph(
                    f"[{evidence_id}] {evidence['location']}; language: {evidence['language']}; "
                    f"translation: {evidence['translation_status']}. “{evidence['excerpt']}”",
                    style="List Bullet",
                )

        if item["legal_proposition_ids"]:
            document.add_heading("Legal basis (not a legal conclusion)", level=3)
            for proposition_id in item["legal_proposition_ids"]:
                proposition = propositions_by_id[proposition_id]
                provision = proposition["provision_reference"] or "No provision specified"
                document.add_paragraph(
                    f"[{proposition_id}] {proposition['statement']} "
                    f"(provision: {provision}; status: {proposition['binding_status']}; "
                    f"checked: {proposition['checked_at']}).",
                    style="List Bullet",
                )
                for authority_id in proposition["authority_ids"]:
                    authority = authorities_by_id[authority_id]
                    citation = authority["citation"] or "No citation supplied"
                    url = authority["official_url"] or "No official URL supplied"
                    document.add_paragraph(
                        f"Authority [{authority_id}]: {authority['title']}; {authority['issuer']}; "
                        f"{authority['jurisdiction']}; citation: {citation}; status: {authority['status']}; "
                        f"URL: {url}; checked {authority['checked_at']}.",
                        style="List Bullet 2",
                    )

        reviews = [review for review in report["human_reviews"]
                   if review["target_id"] == item["assessment_id"]]
        document.add_heading("Human review", level=3)
        if reviews:
            for review in reviews:
                document.add_paragraph(
                    f"{review['decision']} by {review['reviewer_role']} on {review['reviewed_at']}; "
                    f"report revision {review['report_revision']}. {review['rationale']}",
                    style="List Bullet",
                )
        else:
            document.add_paragraph("No review recorded.")

    document.add_heading("Claims register", level=1)
    if not report["claims"]:
        document.add_paragraph("No claims recorded.")
    for claim in report["claims"]:
        document.add_paragraph(
            f"[{claim['claim_id']}] ({claim['claim_type']}) {claim['statement']} "
            f"Actor: {claim['actor'] or 'unspecified'}; activity: {claim['activity'] or 'unspecified'}; "
            f"evidence IDs: {', '.join(claim['evidence_ids']) or 'none'}.",
            style="List Bullet",
        )

    document.add_heading("Evidence register", level=1)
    if not report["evidence"]:
        document.add_paragraph("No evidence recorded.")
    for evidence in report["evidence"]:
        document.add_paragraph(
            f"[{evidence['evidence_id']}] Source {evidence['source_id']}; {evidence['location']}; "
            f"captured {evidence['captured_at']}; language: {evidence['language']}; "
            f"translation: {evidence['translation_status']}. “{evidence['excerpt']}”",
            style="List Bullet",
        )

    document.add_heading("Legal authorities and propositions", level=1)
    if not report["legal_authorities"] and not report["legal_propositions"]:
        document.add_paragraph("No legal authorities or propositions recorded.")
    for authority in report["legal_authorities"]:
        document.add_paragraph(
            f"Authority [{authority['authority_id']}] {authority['title']}; issuer: {authority['issuer']}; "
            f"jurisdiction: {authority['jurisdiction']}; type: {authority['authority_type']}; "
            f"citation: {authority['citation'] or 'not supplied'}; status: {authority['status']}; "
            f"effective: {authority['effective_date'] or 'unspecified'}; "
            f"URL: {authority['official_url'] or 'not supplied'}; checked {authority['checked_at']}.",
            style="List Bullet",
        )
    for proposition in report["legal_propositions"]:
        document.add_paragraph(
            f"Proposition [{proposition['proposition_id']}] {proposition['statement']} "
            f"Provision: {proposition['provision_reference'] or 'unspecified'}; "
            f"legal force: {proposition['binding_status']}; authorities: "
            f"{', '.join(proposition['authority_ids'])}; checked {proposition['checked_at']}.",
            style="List Bullet",
        )

    document.add_heading("Sources", level=1)
    if not report["sources"]:
        document.add_paragraph("No sources recorded.")
    for source in report["sources"]:
        document.add_paragraph(
            f"[{source['source_id']}] {source['title']}; URL: {source['url']}; "
            f"publisher: {source['publisher']}; type: {source['source_type']}; "
            f"officiality: {source['officiality']}; retrieved: {source['retrieved_at']}; "
            f"language: {source['language']}; SHA-256: {source['content_sha256']}; "
            f"notes: {source['notes'] or 'None'}.",
            style="List Bullet",
        )

    document.add_heading("Limitations", level=1)
    for limitation in report["limitations"]:
        if limitation != DISCLAIMER:
            document.add_paragraph(limitation, style="List Bullet")
    if len(report["limitations"]) == 1:
        document.add_paragraph("No additional scope limitations recorded.")

    for heading, field in (("Assumptions", "assumptions"),
                           ("Unresolved questions", "unresolved_questions")):
        if report[field]:
            document.add_heading(heading, level=1)
            for value in report[field]:
                document.add_paragraph(value, style="List Bullet")

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()
