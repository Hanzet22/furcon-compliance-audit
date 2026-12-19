# Audit report output guide

Produce two user-facing files from the same reviewed content: `report.md` and `report.docx`. The required Python scripts support jurisdiction/topic coverage and official-source capture; their CSV matrix and source logs are internal evidence unless the user requests them. Markdown is the source-of-truth draft. Create the Word file through available document-authoring or Word tools. Keep conclusions, citations, coverage limits, and the required disclaimer consistent between files.

## Recommended report structure

1. **Title and review metadata** — event and edition, organizer (as known), review date, event dates, version/date of the policies examined, report status, and authoring context.
2. **Executive summary** — review scope, key supported concerns or unresolved issues, major evidence limitations, and the fact that conclusions are preliminary. Do not label the event “compliant” or “non-compliant” globally.
3. **Scope and assumptions** — activities, entities and roles, people, locations, online services, policy areas, candidate international, regional, national, subnational, and local jurisdictions, review period, assumptions, and explicit exclusions.
4. **Method and status key** — source hierarchy, currency checks, evidence method, analysis date, status terms, and confidence scale if one is used.
5. **Event materials and verified facts** — identify each reviewed policy, notice, terms page, or other supplied source with its version/date and access date. Separate observed text from organizer claims and reviewer inferences.
6. **Jurisdiction and applicability** — explain why each candidate jurisdiction is in or out of scope, applying territorial, personal, material, and temporal factors separately. Mark unresolved applicability questions.
7. **Provision-by-provision findings** — use one finding per distinct duty or prohibition. For each, state the authority and exact provision; legal force and applicable version; rule and elements; actor and trigger; exceptions or defenses; verified supporting and contrary facts; element-by-element application; provisional outcome and confidence; missing facts; and follow-up needed. Include short quotations only when useful and lawful.
8. **Cross-cutting analysis** — discuss interactions among regimes, definitions, cross-references, amendments, procedures, enforcement, and conflicting or contrary authority where material.
9. **Coverage and limitations** — summarize each policy area and jurisdiction level in the generated coverage matrix; list instruments, provisions, source-capture failures, checked dates, inaccessible or unchecked primary sources, translation limitations, factual gaps, exclusions, and remaining work. State whether review is incomplete within its defined scope. Never imply that a bounded worldwide scan proves every global rule was found.
10. **Practical follow-up** — identify questions, records, or expert review that could resolve material uncertainty. Keep suggestions factual and proportionate; do not present them as legal advice.
11. **Sources** — provide stable links to official sources first. For each legal authority, state the instrument’s exact title, issuing body, jurisdiction, provision, status/version, effective date relevant to the event, and access/check date. Distinguish primary law, decisions, binding orders, guidance, and secondary commentary.
12. **Disclaimer** — include the exact sentence below in both files.

> Preliminary review aid only; not legal advice, legal opinion, certification, or guarantee. Consult qualified local counsel for consequential decisions.

## Citation and evidence practices

Place a citation next to each material legal proposition. Link directly to an official source and identify the exact article, section, subsection, paragraph, or decision pinpoint. State when the law was checked and which version applies to the event dates. Distinguish verbatim text from paraphrase, label unofficial translations, and do not rely on search-result snippets as authority.

For every finding, make the reasoning traceable from provision text, through each applicability element and exception, to verified facts and a provisional result. Preserve evidence that cuts against the finding. Use precise statuses such as “not assessed,” “not applicable,” “no issue observed,” “needs clarification,” and “supported concern”; explain the basis for each. An unsuccessful search or missing policy clause alone does not prove a breach.

## Markdown and DOCX quality

Use semantic Markdown headings, readable lists, short tables, and descriptive hyperlinks. Avoid overly wide tables; place long element analyses in subsections or compact finding blocks. Do not include credentials, unnecessary personal data, or raw material unrelated to the review.

In the Word document, apply a consistent title and heading hierarchy, readable typography, page numbers when supported, sensible table widths, and working hyperlinks. Keep long tables from splitting awkwardly when the document tool allows it. Preserve citations, quotations, lists, and status labels. Compare the DOCX against the Markdown draft before delivery and correct any missing, altered, or truncated material. If a document preview or inspection is unavailable, disclose that limitation rather than claiming the file was checked.

## Suggested finding block

### Finding [ID]: [short, neutral title]

- **Provisional outcome:** [status and confidence]
- **Authority:** [instrument, exact provision, legal force, applicable version, official source]
- **Rule and elements:** [duty/prohibition and each testable condition]
- **Actor and trigger:** [who is regulated and what activates the rule]
- **Exceptions or contrary authority:** [relevant qualification]
- **Evidence:** [verified supporting and contrary facts, with source links]
- **Application:** [element-by-element reasoning]
- **Uncertainty and follow-up:** [missing facts or checks that could change the result]
