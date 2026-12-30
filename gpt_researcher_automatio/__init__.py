"""Automatio search and page reading for GPT Researcher.

``RETRIEVER=automatio`` searches the web, ``SCRAPER=automatio`` reads the pages.
Credential: ``AUTOMATIO_API_KEY``. API reference: https://automatio.ai/openapi.json
"""

from __future__ import annotations

import logging
import os
from typing import Any

import requests
from gpt_researcher.retrievers.base import BaseRetriever

__version__ = "1.0.0"
BASE_URL = "https://automatio.ai"
TIMEOUT = 90
logger = logging.getLogger(__name__)


def _call(tool: str, body: dict[str, Any]) -> dict[str, Any]:
    """Run one Automatio tool and return its ``data``. Raises ValueError with the API's own words."""
    key = os.environ.get("AUTOMATIO_API_KEY", "").strip()
    if not key:
        raise ValueError("AUTOMATIO_API_KEY is not set")
    response = requests.post(
        f"{BASE_URL}/api/v1/tools/{tool}",
        json=body,
        headers={"Authorization": f"Bearer {key}", "User-Agent": f"gpt-researcher-automatio/{__version__}"},
        timeout=TIMEOUT,
        allow_redirects=False,
    )
    try:
        payload = response.json()
    except ValueError:
        payload = {}
    if response.status_code != 200 or payload.get("success") is False:
        remedy = payload.get("remedy")
        said = [payload.get("error"), remedy.get("action") if isinstance(remedy, dict) else None]
        raise ValueError(" ".join(str(part) for part in said if part) or f"HTTP {response.status_code}")
    data = payload.get("data")
    return data if isinstance(data, dict) else {}


class AutomatioSearch(BaseRetriever):
    """``RETRIEVER=automatio``: links with a snippet; GPT Researcher reads each page."""

    requires_scraping = True

    def __init__(self, query: str, query_domains: list[str] | None = None):
        self.query = query
        self.query_domains = query_domains or []

    def search(self, max_results: int = 7) -> list[dict[str, str]]:
        query = self.query
        if self.query_domains:
            query += " " + " OR ".join(f"site:{domain}" for domain in self.query_domains)
        try:
            data = _call("web_search", {"query": query})
        except (ValueError, requests.RequestException) as exc:
            logger.warning("Automatio search failed: %s", exc)
            return []
        rows = [
            {"href": str(row["url"]), "title": str(row.get("title") or ""), "body": str(row.get("description") or "")}
            for row in data.get("results") or []
            if isinstance(row, dict) and str(row.get("url") or "").startswith(("http://", "https://"))
        ]
        return rows[: max(0, max_results)]


class AutomatioScraper:
    """``SCRAPER=automatio``: the text of one page."""

    def __init__(self, link: str, session: Any = None):
        self.link = link
        self.session = session
        self.failure_reason: str | None = None

    def scrape(self) -> tuple[str, list, str]:
        try:
            data = _call("web_read_url", {"url": self.link})
        except (ValueError, requests.RequestException) as exc:
            self.failure_reason = str(exc)
            logger.warning("Automatio could not read a page: %s", exc)
            return "", [], ""
        return str(data.get("content") or ""), [], str(data.get("title") or "")
