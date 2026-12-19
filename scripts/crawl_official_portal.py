#!/usr/bin/env python3
"""Discover candidate legal-source URLs inside one explicitly allow-listed portal.

This bounded Scrapy spider produces candidate CSV rows; it does not decide that a
page is law, retrieve pages for final analysis, or crawl outside the supplied domain.
"""
from __future__ import annotations

import hashlib
import re
from urllib.parse import urlparse

import scrapy
from scrapy.http import HtmlResponse
from scrapy.linkextractors import LinkExtractor

REDIRECT_STATUSES = {301, 302, 303, 307, 308}
CANDIDATE_EXTENSIONS = {"", ".html", ".htm", ".aspx", ".asp", ".php", ".jsp", ".do", ".txt", ".xml", ".pdf"}


class OfficialPortalSpider(scrapy.Spider):
    name = "official_legal_portal_candidates"
    custom_settings = {
        "ROBOTSTXT_OBEY": True,
        "USER_AGENT": "FurConComplianceAuditResearch/1.0 (+bounded official-portal discovery)",
        "CONCURRENT_REQUESTS": 1,
        "DOWNLOAD_DELAY": 1.5,
        "AUTOTHROTTLE_ENABLED": True,
        "AUTOTHROTTLE_START_DELAY": 1.5,
        "AUTOTHROTTLE_MAX_DELAY": 15.0,
        "DEPTH_LIMIT": 4,
        "CLOSESPIDER_PAGECOUNT": 200,
        "DOWNLOAD_TIMEOUT": 30,
        "RETRY_ENABLED": False,
        "REDIRECT_ENABLED": False,
        "HTTPERROR_ALLOWED_CODES": [301, 302, 303, 307, 308],
        "TELNETCONSOLE_ENABLED": False,
        "LOG_LEVEL": "INFO",
        "FEED_EXPORT_FIELDS": [
            "source_id", "jurisdiction", "level", "topic", "authority_type",
            "title", "url", "crawl_status", "redirect_to",
        ],
        "FEED_EXPORT_ENCODING": "utf-8",
    }

    def __init__(
        self,
        start_url: str,
        official_domain: str,
        jurisdiction: str,
        level: str,
        topic: str,
        max_pages: str = "100",
        max_depth: str = "2",
        **kwargs: str,
    ) -> None:
        super().__init__(**kwargs)
        parsed = urlparse(start_url.strip())
        if parsed.scheme.lower() != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("start_url must be a public HTTPS URL without embedded credentials")
        if parsed.port not in (None, 443):
            raise ValueError("non-standard ports are not allowed")
        domain = official_domain.strip().lower().strip(".")
        host = parsed.hostname.lower().strip(".")
        if not domain or not (host == domain or host.endswith("." + domain)):
            raise ValueError("start_url host must match official_domain or one of its subdomains")
        try:
            pages = int(max_pages)
            depth = int(max_depth)
        except ValueError as exc:
            raise ValueError("max_pages and max_depth must be integers") from exc
        if not 1 <= pages <= 200:
            raise ValueError("max_pages must be between 1 and 200")
        if not 0 <= depth <= 4:
            raise ValueError("max_depth must be between 0 and 4")
        self.start_urls = [start_url.strip()]
        self.allowed_domains = [domain]
        self.jurisdiction = jurisdiction.strip()
        self.level = level.strip()
        self.topic = topic.strip()
        self.max_pages = pages
        self.max_depth = depth
        self.pages_seen = 0
        self.link_extractor = LinkExtractor(allow_domains=self.allowed_domains, deny_extensions=[])
        self.logger.info("Bounded crawl: domain=%s max_pages=%d max_depth=%d robots=obey", domain, pages, depth)

    @staticmethod
    def _title(response: scrapy.http.Response) -> str:
        if isinstance(response, HtmlResponse):
            candidates = response.css("h1::text, title::text").getall()
            title = " ".join(part.strip() for part in candidates if part.strip())
            if title:
                return re.sub(r"\s+", " ", title)[:300]
        return response.url.rsplit("/", 1)[-1] or response.url

    def parse(self, response: scrapy.http.Response):
        self.pages_seen += 1
        status = f"http-{response.status}"
        redirect_to = ""
        if response.status in REDIRECT_STATUSES:
            location = response.headers.get("Location", b"").decode("utf-8", errors="replace")
            redirect_to = response.urljoin(location) if location else ""
            status = "redirect-review-manually"
        elif response.status == 200:
            status = "candidate-url"
        elif response.status in (401, 403, 429):
            status = "restricted-or-rate-limited"

        url = response.url
        source_id = "candidate-" + hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]
        yield {
            "source_id": source_id,
            "jurisdiction": self.jurisdiction,
            "level": self.level,
            "topic": self.topic,
            "authority_type": "candidate; verify official authority",
            "title": self._title(response),
            "url": url,
            "crawl_status": status,
            "redirect_to": redirect_to,
        }

        if self.pages_seen >= self.max_pages:
            self.crawler.engine.close_spider(self, reason="page-cap")
            return
        if not isinstance(response, HtmlResponse) or response.status != 200:
            return
        current_depth = response.meta.get("depth", 0)
        if current_depth >= self.max_depth:
            return
        for link in self.link_extractor.extract_links(response):
            path = urlparse(link.url).path.lower()
            suffix = "." + path.rsplit(".", 1)[-1] if "." in path.rsplit("/", 1)[-1] else ""
            if suffix not in CANDIDATE_EXTENSIONS:
                continue
            yield response.follow(link.url, callback=self.parse)
