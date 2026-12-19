#!/usr/bin/env python3
"""Fetch explicitly listed legal sources, preserving extracted text and provenance.

This is a source-capture helper, not a legal search engine or completeness checker.
It never follows links found in pages, submits forms, logs in, or bypasses access controls.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import ipaddress
import re
import socket
import sys
import time
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from urllib.parse import urljoin, urlparse, urlunparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

USER_AGENT = "FurConComplianceAuditResearch/1.0"
MAX_BYTES = 12 * 1024 * 1024
MAX_REDIRECTS = 5
REQUIRED_COLUMNS = ("source_id", "jurisdiction", "level", "topic", "authority_type", "title", "url")


class FetchError(Exception):
    pass


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def safe_url(url: str, allow_http: bool) -> str:
    parsed = urlparse(url.strip())
    allowed = {"https"} | ({"http"} if allow_http else set())
    if parsed.scheme.lower() not in allowed:
        raise FetchError("URL scheme is not allowed; HTTPS is required by default")
    if not parsed.hostname or parsed.username or parsed.password:
        raise FetchError("URL must have a public hostname and no embedded credentials")
    expected_port = 443 if parsed.scheme.lower() == "https" else 80
    if parsed.port not in (None, expected_port):
        raise FetchError("Non-standard ports are not allowed")
    host = parsed.hostname.rstrip(".").lower()
    if host in {"localhost", "localhost.localdomain"} or host.endswith((".localhost", ".local", ".internal")):
        raise FetchError("Local and internal hosts are not allowed")
    try:
        addresses = {entry[4][0].split("%")[0] for entry in socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80), type=socket.SOCK_STREAM)}
    except OSError as exc:
        raise FetchError(f"Hostname could not be resolved: {exc}") from exc
    if not addresses or any(not ipaddress.ip_address(address).is_global for address in addresses):
        raise FetchError("Private, reserved, or non-global IP destinations are not allowed")
    return urlunparse(parsed._replace(fragment=""))


def read_limited(response: requests.Response) -> bytes:
    declared = response.headers.get("Content-Length")
    if declared and declared.isdigit() and int(declared) > MAX_BYTES:
        raise FetchError(f"Response exceeds {MAX_BYTES} bytes")
    chunks: list[bytes] = []
    total = 0
    for chunk in response.iter_content(chunk_size=64 * 1024):
        if not chunk:
            continue
        total += len(chunk)
        if total > MAX_BYTES:
            raise FetchError(f"Response exceeds {MAX_BYTES} bytes")
        chunks.append(chunk)
    return b"".join(chunks)


def robots_allowed(session: requests.Session, url: str, allow_unknown: bool, allow_http: bool) -> tuple[bool, str]:
    parsed = urlparse(url)
    robots_url = urlunparse((parsed.scheme, parsed.netloc, "/robots.txt", "", "", ""))
    try:
        robots_url = safe_url(robots_url, allow_http)
        response = session.get(robots_url, timeout=(10, 20), allow_redirects=False, stream=True)
        try:
            if response.status_code == 404:
                return True, "robots-404"
            if response.status_code != 200:
                return (allow_unknown, f"robots-unknown-http-{response.status_code}")
            data = read_limited(response)
        finally:
            response.close()
        parser = RobotFileParser()
        parser.set_url(robots_url)
        parser.parse(data.decode("utf-8", errors="replace").splitlines())
        if not parser.can_fetch(USER_AGENT, url):
            return False, "disallowed-by-robots"
        return True, "allowed-by-robots"
    except Exception as exc:  # fail closed unless the operator opts in
        return (allow_unknown, f"robots-unknown-{type(exc).__name__}")


def extract_text(payload: bytes, content_type: str, encoding: str | None) -> tuple[str, str]:
    if "pdf" in content_type.lower() or payload.lstrip().startswith(b"%PDF-"):
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise FetchError("PDF detected; install pypdf from requirements.txt") from exc
        try:
            reader = PdfReader(BytesIO(payload))
            extracted = "\n\n".join((page.extract_text() or "") for page in reader.pages).strip()
            if not extracted:
                raise FetchError("PDF has no extractable text; manual review or OCR is required")
            return extracted, "pdf-text"
        except Exception as exc:
            raise FetchError(f"PDF text extraction failed: {exc}") from exc
    if "html" in content_type.lower() or "application/xhtml+xml" in content_type.lower() or b"<html" in payload[:2048].lower() or b"<!doctype html" in payload[:2048].lower():
        html = payload.decode(encoding or "utf-8", errors="replace")
        try:
            import trafilatura

            extracted = trafilatura.extract(html, include_tables=True, include_links=True, output_format="txt")
        except ImportError as exc:
            raise FetchError("HTML extraction requires trafilatura; install requirements.txt") from exc
        if extracted and extracted.strip():
            return extracted.strip(), "trafilatura"
        soup = BeautifulSoup(html, "html.parser")
        for node in soup(["script", "style", "noscript", "svg", "iframe"]):
            node.decompose()
        return soup.get_text("\n", strip=True), "beautifulsoup-html"
    if content_type.lower().startswith(("text/", "application/xml", "application/xhtml+xml")):
        return payload.decode(encoding or "utf-8", errors="replace").strip(), "plain-text"
    raise FetchError(f"Unsupported content type: {content_type or 'unknown'}")


def playwright_text(url: str, allow_http: bool) -> tuple[str, str]:
    # This fallback renders a public page only. It does not click, log in, solve
    # challenges, or interact with forms. 401/403/429 responses never reach here.
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise FetchError("Page appears JavaScript-rendered; install Playwright and Chromium") from exc
    safe_url(url, allow_http)
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            try:
                page = browser.new_page(user_agent=USER_AGENT, accept_downloads=False)
                response = page.goto(url, wait_until="domcontentloaded", timeout=30000)
                if response and response.status in (401, 403, 429):
                    raise FetchError(f"Browser returned HTTP {response.status}; access was not bypassed")
                if response and response.url != url:
                    raise FetchError("Browser followed a redirect; verify its destination and robots policy, then list it explicitly")
                page.wait_for_timeout(1200)
                return page.locator("body").inner_text(timeout=10000).strip(), "playwright-rendered"
            finally:
                browser.close()
    except FetchError:
        raise
    except Exception as exc:
        raise FetchError(f"Playwright rendering failed: {exc}") from exc


def fetch_source(session: requests.Session, initial_url: str, allow_http: bool, allow_robots_unknown: bool) -> tuple[str, str, str, str]:
    url = safe_url(initial_url, allow_http)
    robots_status = ""
    for _ in range(MAX_REDIRECTS + 1):
        allowed, robots_status = robots_allowed(session, url, allow_robots_unknown, allow_http)
        if not allowed:
            raise FetchError(f"Robots policy prevents retrieval ({robots_status})")
        response = session.get(url, timeout=(15, 35), allow_redirects=False, stream=True)
        try:
            if response.is_redirect or response.is_permanent_redirect:
                location = response.headers.get("Location")
                if not location:
                    raise FetchError("Redirect did not provide a Location")
                url = safe_url(urljoin(url, location), allow_http)
                continue
            if response.status_code in (401, 403, 429):
                raise FetchError(f"HTTP {response.status_code}; authentication, access denial, or rate limit respected")
            if response.status_code < 200 or response.status_code >= 300:
                raise FetchError(f"HTTP {response.status_code}")
            payload = read_limited(response)
            content_type = response.headers.get("Content-Type", "")
            text, method = extract_text(payload, content_type, response.encoding)
            if method in {"trafilatura", "beautifulsoup-html"} and len(text) < 180:
                text, method = playwright_text(url, allow_http)
            if not text.strip():
                raise FetchError("No extractable text; review the official source manually")
            return text, url, method, robots_status
        finally:
            response.close()
    raise FetchError("Too many redirects")



def slug(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip()).strip(".-_")
    suffix = hashlib.sha256(value.encode("utf-8")).hexdigest()[:8]
    return f"{cleaned[:80] or 'source'}-{suffix}"

def load_manifest(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = set(reader.fieldnames or [])
        missing = [name for name in REQUIRED_COLUMNS if name not in fields]
        if missing:
            raise FetchError("Manifest missing columns: " + ", ".join(missing))
        rows = [dict(row) for row in reader]
    if not rows:
        raise FetchError("Manifest contains no source rows")
    seen: set[str] = set()
    for number, row in enumerate(rows, start=2):
        source_id = (row.get("source_id") or "").strip()
        if not source_id:
            raise FetchError(f"Manifest row {number}: source_id is required")
        if source_id in seen:
            raise FetchError(f"Manifest row {number}: duplicate source_id {source_id!r}")
        seen.add(source_id)
        if not (row.get("url") or "").strip():
            raise FetchError(f"Manifest row {number}: url is required")
        if None in row:
            raise FetchError(f"Manifest row {number}: extra CSV columns")
        for key in row:
            row[key] = (row[key] or "").strip()
    return rows


def write_markdown(target: Path, row: dict[str, str], final_url: str, text: str, method: str, captured: str, digest: str) -> None:
    body = f"""# {row['title'] or row['source_id']}\n\n- **Source ID:** {row['source_id']}\n- **Jurisdiction:** {row['jurisdiction']}\n- **Level:** {row['level']}\n- **Topic:** {row['topic']}\n- **Authority type:** {row['authority_type']}\n- **Original URL:** {row['url']}\n- **Retrieved URL:** {final_url}\n- **Captured (UTC):** {captured}\n- **Capture method:** {method}\n- **SHA-256 of retrieved bytes/text:** {digest}\n\n> Captured text is a research aid. Verify the official source, legal status, complete context, and applicable version before relying on it.\n\n---\n\n{text}\n"""
    target.write_text(body, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture explicitly listed official legal sources with provenance.")
    parser.add_argument("--manifest", required=True, type=Path, help="CSV with source_id,jurisdiction,level,topic,authority_type,title,url")
    parser.add_argument("--out", required=True, type=Path, help="Output directory for source text and source-log.csv")
    parser.add_argument("--delay", type=float, default=1.0, help="Minimum seconds between requests to the same host (default: 1)")
    parser.add_argument("--allow-http", action="store_true", help="Allow public HTTP URLs; HTTPS is otherwise required")
    parser.add_argument("--allow-robots-unknown", action="store_true", help="Permit fetch if robots.txt cannot be checked; disclose in log")
    args = parser.parse_args()
    if args.delay < 0:
        parser.error("--delay must be non-negative")
    try:
        rows = load_manifest(args.manifest)
    except (OSError, FetchError) as exc:
        print(f"Manifest error: {exc}", file=sys.stderr)
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    docs_dir = args.out / "documents"
    docs_dir.mkdir(exist_ok=True)
    log_path = args.out / "source-log.csv"
    fields = ["source_id", "jurisdiction", "topic", "requested_url", "retrieved_url", "captured_utc", "capture_method", "robots_status", "sha256_extracted_text", "status", "note"]
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,application/pdf,text/plain,application/xml;q=0.9,*/*;q=0.5"})
    last_host_request: dict[str, float] = {}
    results: list[dict[str, str]] = []
    for row in rows:
        record = {field: "" for field in fields}
        record.update(source_id=row["source_id"], jurisdiction=row["jurisdiction"], topic=row["topic"], requested_url=row["url"], status="failed")
        try:
            parsed = urlparse(row["url"])
            host = (parsed.hostname or "").lower()
            wait = args.delay - (time.monotonic() - last_host_request.get(host, 0.0))
            if wait > 0:
                time.sleep(wait)
            text, final_url, method, robots_status = fetch_source(session, row["url"], args.allow_http, args.allow_robots_unknown)
            last_host_request[host] = time.monotonic()
            captured = utc_now()
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            doc_path = docs_dir / f"{slug(row['source_id'])}.md"
            write_markdown(doc_path, row, final_url, text, method, captured, digest)
            record.update(retrieved_url=final_url, captured_utc=captured, capture_method=method, robots_status=robots_status, sha256_extracted_text=digest, status="captured", note=str(doc_path))
            print(f"Captured {row['source_id']} -> {doc_path}")
        except Exception as exc:
            record["note"] = str(exc)
            print(f"Skipped {row['source_id']}: {exc}", file=sys.stderr)
        results.append(record)
    with log_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    captured_count = sum(row["status"] == "captured" for row in results)
    print(f"Captured {captured_count}/{len(results)} sources. Log: {log_path}")
    return 0 if captured_count == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
