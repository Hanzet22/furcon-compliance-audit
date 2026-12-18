"""Local-only command line interface; never performs network retrieval."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

from .report import create_report, dumps_report, render_docx, render_markdown
from .validation import release_check, validate_report

MAX_REPORT_BYTES = 10_000_000


class DuplicateJSONKeyError(ValueError):
    """Raised when a JSON object repeats a member name."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJSONKeyError(f"duplicate JSON object key: {key!r}")
        result[key] = value
    return result


def _read_json(path: Path) -> Any:
    try:
        size = path.stat().st_size
    except OSError as exc:
        raise ValueError(f"cannot read JSON report: {exc}") from exc
    if size > MAX_REPORT_BYTES:
        raise ValueError(f"cannot read JSON report: exceeds {MAX_REPORT_BYTES}-byte limit")
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
    except DuplicateJSONKeyError as exc:
        raise ValueError(f"cannot read JSON report: {exc}") from exc
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError(f"cannot read JSON report: {exc}") from exc


def _write(path: Path, text: str, *, overwrite: bool = False) -> None:
    try:
        mode = "w" if overwrite else "x"
        with path.open(mode, encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    except FileExistsError as exc:
        raise ValueError(f"output already exists (use --force to replace it): {path}") from exc
    except OSError as exc:
        raise ValueError(f"cannot write output: {exc}") from exc


def _write_bytes(path: Path, data: bytes, *, overwrite: bool = False) -> None:
    try:
        mode = "wb" if overwrite else "xb"
        with path.open(mode) as stream:
            stream.write(data)
    except FileExistsError as exc:
        raise ValueError(f"output already exists (use --force to replace it): {path}") from exc
    except OSError as exc:
        raise ValueError(f"cannot write output: {exc}") from exc


def _output_path(path: Path, suffix: str) -> Path:
    existing_suffix = path.suffix.lower()
    if existing_suffix == ".doc":
        raise ValueError("legacy .doc output is not supported; use .docx")
    if existing_suffix in {".md", ".docx"}:
        if existing_suffix != suffix:
            raise ValueError(f"output extension {existing_suffix} conflicts with selected format {suffix}")
        return path
    return Path(f"{path}{suffix}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="furcon-audit",
        description="Validate and render local convention-policy audit reports (no network access).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help="create a blank v2 draft report")
    init.add_argument("--event", required=True, help="event name")
    init.add_argument("--scope", required=True, help="review scope description")
    init.add_argument("--year", type=int)
    init.add_argument("--location")
    init.add_argument("--output", type=Path, required=True)
    init.add_argument("--force", action="store_true", help="replace an existing output file")

    digest = subparsers.add_parser("hash", help="compute SHA-256 for a local captured file")
    digest.add_argument("file", type=Path)

    for command, help_text in (("validate", "validate a report"),
                               ("release-check", "check final status and required human approvals")):
        sub = subparsers.add_parser(command, help=help_text)
        sub.add_argument("report", type=Path)

    render = subparsers.add_parser("render", help="render a valid report as Markdown, DOCX, or both")
    render.add_argument("report", type=Path)
    render.add_argument("--output", type=Path, required=True,
                        help="output path or filename prefix when --format both is used")
    render.add_argument("--format", choices=("md", "docx", "both"),
                        help="output format; inferred from .md/.docx, otherwise defaults to md")
    render.add_argument("--force", action="store_true", help="replace an existing output file")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "hash":
            try:
                hasher = hashlib.sha256()
                with args.file.open("rb") as stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b""):
                        hasher.update(block)
                digest = hasher.hexdigest()
            except OSError as exc:
                raise ValueError(f"cannot read file for hashing: {exc}") from exc
            print(digest)
            return 0

        if args.command == "init":
            report = create_report(args.event, args.scope, event_year=args.year,
                                   event_location=args.location)
            errors = validate_report(report)
            if errors:
                print("Internal report template failed validation:", file=sys.stderr)
                for error in errors:
                    print(f"- {error}", file=sys.stderr)
                return 2
            _write(args.output, dumps_report(report), overwrite=args.force)
            print(f"Created draft report: {args.output}")
            return 0

        report = _read_json(args.report)
        requires_release = args.command == "release-check" or (
            args.command == "render" and isinstance(report, dict)
            and report.get("status") == "final"
        )
        errors = release_check(report) if requires_release else validate_report(report)
        if errors:
            for error in errors:
                print(error, file=sys.stderr)
            return 1
        if args.command == "render":
            selected_format = args.format or (
                "docx" if args.output.suffix.lower() == ".docx" else "md"
            )
            if selected_format == "both":
                if args.output.suffix.lower() == ".doc":
                    raise ValueError("legacy .doc output is not supported; use .docx")
                base = args.output.with_suffix("") if args.output.suffix.lower() in {".md", ".docx"} else args.output
                markdown_path = Path(f"{base}.md")
                docx_path = Path(f"{base}.docx")
                if not args.force:
                    existing = [path for path in (markdown_path, docx_path) if path.exists()]
                    if existing:
                        raise ValueError(
                            "output already exists (use --force to replace it): "
                            + ", ".join(str(path) for path in existing)
                        )
                _write(markdown_path, render_markdown(report), overwrite=args.force)
                _write_bytes(docx_path, render_docx(report), overwrite=args.force)
                print(f"Rendered Markdown: {markdown_path}")
                print(f"Rendered DOCX: {docx_path}")
            elif selected_format == "docx":
                output_path = _output_path(args.output, ".docx")
                _write_bytes(output_path, render_docx(report), overwrite=args.force)
                print(f"Rendered DOCX: {output_path}")
            else:
                output_path = _output_path(args.output, ".md")
                _write(output_path, render_markdown(report), overwrite=args.force)
                print(f"Rendered Markdown: {output_path}")
        elif args.command == "release-check":
            print("Release check passed.")
        else:
            print("Report is valid.")
        return 0
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
