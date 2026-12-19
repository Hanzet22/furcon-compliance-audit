# FurCon Compliance Audit Skill

A Skill and required research scripts for evidence-led, provision-by-provision reviews of convention policies and potentially applicable international, regional, national, subnational, and local rules. It supports a systematic global sweep of jurisdictions reasonably implicated by the event facts, with explicit coverage gaps—not a guarantee that every rule on Earth has been found.

## What it does

The Skill guides the reviewer to define the event and legal scope, build a jurisdiction/topic matrix, research current authoritative sources, discover candidates inside verified official portals with Scrapy, capture listed legal sources with Requests, extract text with Trafilatura/BeautifulSoup and pypdf, use Playwright for JavaScript-rendered pages, analyze provisions, and disclose coverage gaps.

The required scripts are `scripts/build_coverage_matrix.py`, `scripts/crawl_official_portal.py`, and `scripts/collect_sources.py`. Scrapy is limited to a user-verified official domain with robots compliance, one concurrent request, a delay, depth cap, and page cap. Manually review its candidate URLs before adding them to the source manifest. The collector fetches only manifest URLs and never bypasses access controls or makes legal judgments. The expected user-facing deliverables remain paired Markdown (`report.md`) and Word (`report.docx`) reports; CSV coverage and source logs are working evidence.

## Setup and use

Install the source-capture dependencies and browser once in the permitted workspace:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Populate `templates/jurisdictions.csv` and `templates/topics.csv` from the event facts, then create the coverage checklist:

```bash
python scripts/build_coverage_matrix.py \
  --jurisdictions templates/jurisdictions.csv \
  --topics templates/topics.csv \
  --out output/coverage-matrix.csv
```

Find official legal sources through authoritative research, record each public URL in `templates/source-manifest.csv` (one row per source), then capture them:

```bash
python scripts/collect_sources.py \
  --manifest templates/source-manifest.csv \
  --out output/source-corpus
```

Review `output/source-corpus/source-log.csv` and every failed or restricted source. These scripts do not enumerate every country’s laws automatically; use [`references/worldwide-coverage.md`](references/worldwide-coverage.md) to define and reconcile the scope.

For a large official legal portal, use the bounded Scrapy crawler to discover candidate URLs, then manually select the relevant official sources for the manifest:

```bash
# Replace the example URL/domain and scope labels with a verified official portal.
scrapy runspider scripts/crawl_official_portal.py \
  -a start_url=https://laws.example.gov/index \
  -a official_domain=laws.example.gov \
  -a jurisdiction="Example jurisdiction" \
  -a level=national \
  -a topic="event safety" \
  -a max_pages=100 \
  -a max_depth=2 \
  -O output/portal-candidates.csv
```

## Use

Add this repository as a Skill in a compatible AI assistant, then provide the event materials and ask for a compliance audit. Include the event edition and dates, organizer entities and roles, activities, venues and online services, policy topics, and relevant jurisdictions when known. The Skill will identify material gaps, bound assumptions, and guide research rather than silently guessing.

The Skill instructions are in [`SKILL.md`](SKILL.md). Global coverage is described in [`references/worldwide-coverage.md`](references/worldwide-coverage.md), with clause-level analysis in [`references/regulatory-analysis.md`](references/regulatory-analysis.md) and report guidance in [`references/report-output.md`](references/report-output.md).

## Important limitation

A literal inventory of every rule across every jurisdiction, regulator, municipality, and language cannot be verified. The workflow instead requires a broad, fact-driven worldwide scan of the defined candidate universe, and must report unchecked jurisdictions, source failures, and other gaps. Distinguish binding law from guidance, verified facts from claims, and unknown from absent. Consequential decisions and disputed interpretations should be reviewed by qualified local counsel.

> Preliminary review aid only; not legal advice, legal opinion, certification, or guarantee. Consult qualified local counsel for consequential decisions.

## License

MIT. See [LICENSE](LICENSE).
