"""Generic RSS / Atom fetcher.

Reads feeds defined in `IndustryProfile.rss_feeds`. Filters items by
`profile.all_keywords` so only industry-relevant headlines are kept.
"""
from __future__ import annotations

import logging
from email.utils import parsedate_to_datetime

from ..base import BaseFetcher, NewsItem
from ..utils import matches_keywords, polite_sleep

logger = logging.getLogger(__name__)


class RssFetcher(BaseFetcher):
    name = "rss"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)
        self.delay = runtime.request_delay

    def fetch(self):
        try:
            import feedparser                              # noqa: WPS433
        except ImportError:
            logger.info("[rss] feedparser not installed; skipping")
            return

        for label, url in self.profile.rss_feeds:
            try:
                parsed = feedparser.parse(url, request_headers={
                    "User-Agent": "industry-news-bot/0.1"
                })
            except Exception as exc:                        # noqa: BLE001
                logger.warning("[rss:%s] parse failed: %s", label, exc)
                continue
            if parsed.bozo and not parsed.entries:
                logger.warning("[rss:%s] empty / malformed", label)
                continue
            for entry in parsed.entries[:50]:
                title = entry.get("title", "")
                summary = entry.get("summary", "") or entry.get("description", "")
                blob = f"{title}\n{summary}"
                if not matches_keywords(blob, self.profile.all_keywords):
                    continue
                published = entry.get("published") or entry.get("updated") or ""
                try:
                    if published:
                        published = parsedate_to_datetime(published)\
                            .strftime("%Y-%m-%dT%H:%M:%SZ")
                except (TypeError, ValueError):
                    pass
                yield NewsItem(
                    source=f"rss:{label}",
                    industry=self.profile.name,
                    title=title,
                    url=entry.get("link", ""),
                    published_at=str(published),
                    summary=summary[:500],
                )
            polite_sleep(self.delay)
