#!/usr/bin/env python3
"""Build a jurisdiction × policy-area coverage checklist from two CSV files."""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def read_rows(path: Path, required: tuple[str, ...]) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = [field for field in required if field not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{path}: missing columns: {', '.join(missing)}")
        rows = []
        for row_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"{path}: row {row_number} has extra CSV columns")
            rows.append({key: (value or "").strip() for key, value in row.items()})
    if not rows:
        raise ValueError(f"{path}: no data rows")
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a scoped global legal-research coverage checklist.")
    parser.add_argument("--jurisdictions", required=True, type=Path, help="CSV with jurisdiction,level,reason")
    parser.add_argument("--topics", required=True, type=Path, help="CSV with topic")
    parser.add_argument("--out", required=True, type=Path, help="Output checklist CSV")
    parser.add_argument("--force", action="store_true", help="Replace an existing output file")
    args = parser.parse_args()
    if args.out.exists() and not args.force:
        parser.error(f"output already exists: {args.out}; choose another path or pass --force")
    try:
        jurisdictions = read_rows(args.jurisdictions, ("jurisdiction", "level", "reason"))
        topics = read_rows(args.topics, ("topic",))
    except (OSError, ValueError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    seen_jurisdictions: set[tuple[str, str]] = set()
    for row in jurisdictions:
        key = (row["jurisdiction"].casefold(), row["level"].casefold())
        if not all(key) or not row["reason"] or key in seen_jurisdictions:
            print("Jurisdiction list contains a blank field/reason or duplicate jurisdiction/level row.", file=sys.stderr)
            return 2
        seen_jurisdictions.add(key)
    seen_topics: set[str] = set()
    for row in topics:
        key = row["topic"].casefold()
        if not key or key in seen_topics:
            print("Topic list contains a blank or duplicate topic row.", file=sys.stderr)
            return 2
        seen_topics.add(key)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fields = ["jurisdiction", "level", "jurisdiction_relevance", "policy_area", "source_authority_map", "primary_sources_checked", "status", "gaps_and_notes", "checked_utc"]
    with args.out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for jurisdiction in jurisdictions:
            for topic in topics:
                writer.writerow({
                    "jurisdiction": jurisdiction["jurisdiction"],
                    "level": jurisdiction["level"],
                    "jurisdiction_relevance": jurisdiction["reason"],
                    "policy_area": topic["topic"],
                    "source_authority_map": "not checked",
                    "primary_sources_checked": "",
                    "status": "not started",
                    "gaps_and_notes": "",
                    "checked_utc": "",
                })
    print(f"Created {len(jurisdictions) * len(topics)} coverage rows: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
