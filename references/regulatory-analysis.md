# Regulatory analysis protocol

Use this reference for every substantive audit involving statutes, regulations, regulator rules, legal duties, or claimed compliance gaps. Work from a broad, fact-driven universe across relevant international, regional, national, subnational, and local layers, then test every identified relevant provision against the event facts. “Deep” means provision-by-provision analysis with traceable reasoning; literal discovery of every law in every jurisdiction cannot be guaranteed. Follow `references/worldwide-coverage.md` and run the required coverage and source-capture scripts.

## 1. Bound the legal universe

Record the event, organizer entities, operational roles, activities, affected people, data or goods involved, event dates, venues, online reach, and relevant commercial or nonprofit status. Record known cross-border transfers, vendors, ticketing platforms, payment processors, accommodation, security, and content moderation where material.

List each candidate jurisdiction and why it may apply. Test territorial, personal, material, and temporal scope separately. Do not infer governing law from attendee nationality, a website being reachable, a venue address alone, or a contract choice-of-law clause alone. Include the law governing the activity and the law governing the organizer only when relevant and supported.

Define the review date and historical period. A current rule may not govern a past event. Capture the rule’s enactment, commencement, effective dates, amendments, repeal or replacement, transition periods, and the version effective on each material event date.

Before research, state the policy areas and exclusions. Examples include privacy, consumer protection, ticketing/refunds, accessibility, workplace or volunteer duties, public safety, safeguarding, intellectual property, and online platform obligations. Expand the list only when facts or a primary source justify it.

For a multi-jurisdiction review, enumerate candidate treaty/supranational regimes, countries, and relevant first-level and local governments. Record why each jurisdiction is included. Populate the jurisdiction and topic templates, run `scripts/build_coverage_matrix.py`, and use the generated matrix to track every research row. Do not treat the script output as a list of applicable laws.

## 2. Build a source hierarchy and verify currency

Prefer primary legal materials in this order where available:

1. Official gazette, legislature, court, regulator, or government legal repository.
2. Official consolidated statute or regulation with amendment history.
3. Official regulator rules, binding orders, and formal guidance, clearly labeled by legal force.
4. Court decisions from the competent jurisdiction, including later treatment or appeal status.
5. Treaties or supranational instruments and their implementing measures, when applicable.
6. Secondary commentary only to locate issues or explain context; verify every material proposition against primary sources.

For each instrument, record its exact title, issuing body, jurisdiction, official URL, publication or decision date, effective version, retrieval/check date, and status. Distinguish binding law, binding decisions, non-binding guidance, and commentary. Check amendment notes, commencement provisions, repeal notices, court treatment, and cross-references. If the official source cannot be reached or current status cannot be verified, label that gap and reduce confidence.

Do not rely only on search snippets, unofficial summaries, stale translations, or a webpage that reproduces legislation without version information. Preserve the official-language text. Label machine translation and verify legally significant terms with an authoritative translation or qualified language reviewer.

## 3. Inventory provisions at clause level

For each in-scope instrument, inspect the whole instrument far enough to find definitions, scope, operative duties, exceptions, procedures, enforcement, commencement, schedules, and cross-references. Do not cherry-pick one provision. Record every provision that could materially support, narrow, qualify, or defeat the assessment.

Break broad provisions into independently testable duties, prohibitions, rights, conditions, and procedural steps. Capture exact article/section/subsection/paragraph identifiers and a short verbatim quotation where lawful and useful. Keep quotes short and attributed. Summarize the rest in your own words without changing the rule’s thresholds or conditions.

For every rule, fill the following analysis fields:

| Field | Questions to answer |
| --- | --- |
| Rule identity | Which instrument and exact provision? Which version and dates? |
| Legal force | Binding statute, regulation, court holding, order, guidance, or commentary? |
| Protected interest | Which right, public interest, or regulated activity does it address? |
| Regulated actor | Who has the duty: organizer, controller, processor, seller, employer, venue, contractor, platform, or another role? What facts establish that role? |
| Trigger | What action, relationship, event, data, threshold, complaint, or risk activates the rule? |
| Scope | Which people, services, transactions, locations, and time periods are covered? |
| Elements | What must be true for the rule to apply? Test each element separately against facts and evidence. |
| Duty or prohibition | What must or must not be done, by whom, and by when? Include notice, consent, records, security, retention, accessibility, refund, safety, or reporting duties only where the text supports them. |
| Exceptions and defenses | Which exemptions, thresholds, safe harbors, lawful bases, defenses, derogations, or alternative routes may apply? What facts are needed? |
| Procedure | Are notices, forms, timelines, consultation, documentation, or response steps required? |
| Consequences | What regulator powers, remedies, civil exposure, penalties, or appeal routes exist? State exact legal basis and avoid predicting outcomes. |
| Evidence | Which source excerpt or verified fact supports each element? What contrary evidence or missing fact matters? |
| Provisional application | Does the evidence support, refute, or leave each element unresolved? Explain the link, not just the result. |
| Confidence and gap | What source, translation, factual, or interpretive uncertainty remains? What would change the conclusion? |

Never mark a rule “applicable” based on a label alone. Make an element-by-element application table. Use “established,” “not established,” or “unknown” only with a stated evidentiary reason. Missing policy language is not automatically proof of a legal breach; identify any separately established disclosure or recordkeeping duty before drawing an inference.

## 4. Analyze interaction, interpretation, and contrary material

Follow every material cross-reference to definitions, schedules, exceptions, implementing rules, and procedural provisions. Check whether a specific regime displaces, supplements, or conflicts with a general one. Analyze hierarchy, preemption, territorial reach, choice-of-law limits, and concurrent regulators only where supported by the relevant sources.

Look for authoritative interpretations, later amendments, enforcement decisions, and court decisions that clarify disputed wording. Separate a holding from dicta and distinguish binding authority from persuasive material. If authorities conflict, explain the conflict, their hierarchy, dates, and why the issue remains unresolved. Do not silently choose the interpretation that supports the preferred result.

For every material adverse interpretation, search for a plausible contrary reading, exception, defense, or authority. Record contrary evidence in the same rule analysis. Explain what evidence could resolve each material factual ambiguity.

## 5. Map rules to event practices and findings

Create a coverage matrix with one row per independently testable rule or duty. Link each row to:

- exact authority and provision;
- applicable legal version and dates;
- required elements and exceptions;
- event actor and activity;
- supporting and contrary factual evidence;
- provisional outcome, severity, and confidence;
- unresolved question or recommended verification;
- any required human/legal review.

Do not merge distinct duties into one vague “compliance” finding. Separate factual statements from organizer claims, quoted policy text, legal propositions, and your provisional application. Keep “not assessed,” “not applicable,” “no issue observed,” “needs clarification,” and “supported concern” distinct.

For each potential concern, explain the full chain: rule text → applicability elements → verified event facts → exceptions/contrary material → provisional result. If a required fact is absent, state which fact is missing and leave the element unresolved instead of assuming it.

## 6. Check completeness within the defined scope

Before drafting, reconcile the coverage matrix against:

- each declared policy area;
- every candidate jurisdiction and regulator;
- the relevant instrument’s definitions, operative provisions, exceptions, procedures, enforcement, and temporal clauses;
- cross-references and amendments found during research;
- all material facts and contrary sources.

For a worldwide scan, also reconcile every jurisdiction × topic row, jurisdiction level, regulator/source route, manifest entry, capture result, legal disposition, and remaining gap. A row with no source, an inaccessible official portal, or an unverified translation remains unresolved unless a documented, authoritative alternative closes it.

Maintain a short coverage note naming jurisdictions, policy areas, instruments, date checked, and unresolved source gaps. Mark the review incomplete if a material area or primary source remains unchecked. Do not use “all laws,” “fully compliant,” “exhaustive,” or “complete” without a defined universe and evidence supporting that scope. A bounded review never guarantees that no other law applies.

## 7. Cite and report reproducibly

Cite primary sources inline in Markdown next to the legal statement, with instrument title, exact provision, official URL, status/version, effective date, and access/check date. Use stable hyperlinks and a source list. Distinguish direct quotation from paraphrase. Link each material finding to the evidence and reasoning used to reach it.

Use `scripts/collect_sources.py` to capture explicitly listed source URLs with Requests and, only for public JavaScript-rendered pages, Playwright. Treat captured text and the log as aids to traceability, not proof of authenticity, current legal status, or exhaustive discovery; verify each material point against the official instrument. Keep source/capture CSV files as internal workpapers unless requested. Deliver both `report.md` and `report.docx` by default, and keep the versions consistent on authorities, contrary evidence, review status, scope, limitations, and disclaimer. For the report outline and Word quality guidance, follow `references/report-output.md`.

Include the exact disclaimer: “Preliminary review aid only; not legal advice, legal opinion, certification, or guarantee. Consult qualified local counsel for consequential decisions.” Recommend qualified counsel for consequential decisions, disputed interpretation, or any requested legal opinion.
