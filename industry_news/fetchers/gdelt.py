"""GDELT 2.0 — global news event stream.

We use the DOC 2.0 ArtList endpoint, which returns recent articles matching
a query. Free, no key. Useful for catching geopolitical/supply-chain events
(refinery fires, sanctions, pipeline incidents) the Chinese press misses.

Docs: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
"""
from __future__ import annotations

import logging

from ..base import BaseFetcher, NewsItem
from ..utils import http_get, polite_sleep

logger = logging.getLogger(__name__)
ENDPOINT = "https://api.gdeltproject.org/api/v2/doc/doc"


class GdeltFetcher(BaseFetcher):
    name = "gdelt"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)
        self.delay = runtime.request_delay
        self.history_days = runtime.history_days

    def fetch(self):
        terms = self.profile.keywords_en[:5]                # API has length limit
        if not terms:
            return
        timespan = f"{max(self.history_days, 1)}d"
        for term in terms:
            try:
                resp = http_get(ENDPOINT, params={
                    "query": f'"{term}" sourcelang:eng',
                    "mode": "ArtList",
                    "format": "json",
                    "timespan": timespan,
                    "maxrecords": "50",
                    "sort": "datedesc",
                }, timeout=30).json()
            except Exception as exc:                        # noqa: BLE001
                logger.warning("[gdelt] %r failed: %s", term, exc)
                continue
            for art in resp.get("articles", []):
                yield NewsItem(
                    source=self.name,
                    industry=self.profile.name,
                    title=art.get("title", ""),
                    url=art.get("url", ""),
                    published_at=art.get("seendate", ""),
                    summary=art.get("domain", ""),
                )
            polite_sleep(self.delay)
