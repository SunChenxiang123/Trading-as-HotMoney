"""生意社 (sci99 / 100ppi.com) — 化工/能源现货价 RSS.

生意社 在每个商品分类页上都暴露了一个 RSS feed，URL 形如:
   http://www.100ppi.com/rss/{category}.xml
default categories: 'nyhg' (化工), 'nengyuan' (能源).
"""
from __future__ import annotations

import logging
from email.utils import parsedate_to_datetime

from ..base import BaseFetcher, NewsItem
from ..utils import polite_sleep

logger = logging.getLogger(__name__)
FEED_TPL = "http://www.100ppi.com/rss/{category}.xml"


class Sci99Fetcher(BaseFetcher):
    name = "sci99"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)
        self.delay = runtime.request_delay

    def fetch(self):
        if not self.profile.sci99_categories:
            return
        try:
            import feedparser                              # noqa: WPS433
        except ImportError:
            logger.info("[sci99] feedparser not installed; skipping")
            return

        for cat in self.profile.sci99_categories:
            url = FEED_TPL.format(category=cat)
            try:
                parsed = feedparser.parse(url)
            except Exception as exc:                        # noqa: BLE001
                logger.warning("[sci99:%s] failed: %s", cat, exc)
                continue
            for entry in parsed.entries[:30]:
                published = entry.get("published") or entry.get("updated") or ""
                try:
                    if published:
                        published = parsedate_to_datetime(published)\
                            .strftime("%Y-%m-%dT%H:%M:%SZ")
                except (TypeError, ValueError):
                    pass
                yield NewsItem(
                    source=f"sci99:{cat}",
                    industry=self.profile.name,
                    title=entry.get("title", ""),
                    url=entry.get("link", ""),
                    published_at=str(published),
                    summary=(entry.get("summary") or "")[:500],
                )
            polite_sleep(self.delay)
