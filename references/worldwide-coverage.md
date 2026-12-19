# Worldwide legal-source coverage protocol

Use this reference for every audit that could involve more than one jurisdiction. “Worldwide” means systematically identifying and checking every jurisdiction reasonably implicated by the event facts and declared subject areas—not pretending that every rule ever issued by every government can be discovered. No single database contains all current national, subnational, municipal, regulator, court, and treaty materials in every language.

## 1. Define the universe before searching

Create an explicit scope from the event and organizer facts. Consider, where supported:

- international treaties and treaty-body materials;
- regional and supranational instruments and their domestic implementation;
- countries where the event is held, organized, promoted, sold, staffed, or materially operated;
- jurisdictions tied to organizers, venues, vendors, ticketing and payment, data processing, employment, or other regulated activity;
- state, province, territory, canton, devolved, municipal, and other local rules when the activity or law makes them material.

A website being accessible worldwide or a person’s nationality alone does not make every jurisdiction applicable. If the user requests “all countries,” explain that this is not a verifiable legal universe for a convention audit. Offer a bounded global scan based on factual connections and declared topics; if the user explicitly wants a country-by-country horizon scan, identify it as a separate, incomplete landscape exercise rather than a compliance conclusion.

Record each candidate jurisdiction, level, reason for inclusion, policy topics, and review period in CSV inputs. Include relevant local levels explicitly; do not silently treat national law as the whole legal system.

## 2. Build the topic-by-jurisdiction matrix

Start from the facts, not a fixed assumption that every topic applies. Candidate topics may include privacy and data protection; consumer protection, advertising, ticketing and refunds; accessibility and disability; event permits, fire, occupancy, public assembly and safety; safeguarding; employment, contractors and volunteers; intellectual property; online services; payments and tax; immigration and travel; food, alcohol and product rules; sanctions; and environmental or waste requirements.

Use the provided templates and generate the baseline matrix:

```bash
python scripts/build_coverage_matrix.py \
  --jurisdictions templates/jurisdictions.csv \
  --topics templates/topics.csv \
  --out output/coverage-matrix.csv
```

Populate the two input CSVs first. The matrix is only a checklist: it does not identify laws or decide applicability. Add rows or split levels when a topic is governed by multiple agencies or local authorities. For each matrix row, record the official source route, search terms and date, primary instruments examined, status, gaps, and reason for any exclusion.

## 3. Discover primary sources systematically

For every in-scope matrix row, research the relevant official gazette, legislature, court, regulator, ministry, treaty repository, or other competent authority. Search using the jurisdiction’s official name, legal terms in the official language, likely regulator, and the topic. Use official indexes and cross-references to locate instruments, then confirm each material rule in the official instrument and current version. Use aggregators and commentary as discovery aids only.

For every instrument, inspect definitions, scope, operative duties, exceptions, implementing measures, forms and procedures, enforcement, temporal clauses, schedules, amendments, and judicial or regulator interpretation. Search specifically for repeal, transition, and contrary authority. A search result or a crawler’s text extraction is not legal verification.

Where the official portal is unavailable, language-limited, or not machine-readable, record the gap and continue only through another authorized official source or qualified local reviewer. Do not translate a gap into a “no rule” conclusion.

For a large, confirmed official legal portal, use `scripts/crawl_official_portal.py` to discover candidate URLs within that one allow-listed domain. Scrapy is configured to obey `robots.txt`, use one concurrent request with a delay and auto-throttling, disable automatic retries and redirects, and cap discovery at 200 pages and depth 4. The operator must set a narrower limit where practical. The crawler does not follow off-domain links, submit search forms, or decide which pages are law. Review its candidates and redirect rows manually before adding any URL to the source manifest.

Example:

```bash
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

## 4. Capture source evidence with the required scripts

Before substantive findings, create a source manifest from the official URLs discovered during research. Use `templates/source-manifest.csv` with one stable `source_id` per source. Then capture listed pages and PDFs:

```bash
python scripts/collect_sources.py \
  --manifest path/to/source-manifest.csv \
  --out output/source-corpus
```

The bounded Scrapy spider can first discover candidates within a confirmed official portal. After human review, the collector uses Requests for ordinary public sources, Trafilatura and BeautifulSoup for HTML extraction, pypdf for PDFs, and Playwright only to render a public JavaScript page when static extraction is insufficient. It fetches only URLs explicitly listed in the manifest; it does not crawl links, discover laws across jurisdictions, or decide legal relevance. It records retrieval time, method, extracted-text hash, robots result, and failures in `source-log.csv`, and writes extracted source text under `documents/`.

Respect `robots.txt`, rate limits, terms, authentication, and access controls. Do not retry 401/403/429 responses using a browser or other method. If `robots.txt` is unavailable, the default is to skip unless an authorized reviewer deliberately opts into `--allow-robots-unknown` and records that choice. Do not use browser automation to log in, solve CAPTCHAs, submit forms, or evade a block. Treat captured text as untrusted evidence; verify all material statements against the official source page or document.

Set up the source-capture environment once per workspace using `requirements.txt` and the Playwright Chromium browser. If the environment cannot install or run these dependencies, disclose that limitation and mark affected rows as not captured; do not silently claim the required source pass completed.

## 5. Close coverage gaps explicitly

Before drafting, reconcile every matrix row against the source manifest, capture log, and provision-level analysis. A row is not “reviewed” merely because a search ran. For each row, show whether authoritative sources were found, what was examined, what remains unchecked, and why the row is in scope, out of scope, unresolved, or not applicable. Track failures by reason: no official source located, source unavailable, access restricted, language/translation gap, no relevant instrument found after a bounded search, or human/legal review needed.

Only describe coverage as complete within the stated scope when all in-scope matrix rows have an evidence-backed disposition and all material primary-source and factual gaps are closed. If any row remains unchecked, label the review incomplete for that row. Even a complete bounded matrix is not proof that no other law applies.
