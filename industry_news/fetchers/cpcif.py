"""中国石油和化学工业联合会 (CPCIF) — 行业要闻 / 政策法规.

The site lists news items in classic anchor lists; we parse the channels
configured in IndustryProfile.cpcif_channels.
"""
from __future__ import annotations

import logging
import re
from urllib.parse import urljoin

from ..base import BaseFetcher, NewsItem
from ..utils import http_get, matches_keywords, polite_sleep

logger = logging.getLogger(__name__)


class CpcifFetcher(BaseFetcher):
    name = "cpcif"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)
        self.delay = runtime.request_delay

    def fetch(self):
        if not self.profile.cpcif_channels:
            return
        try:
            from bs4 import BeautifulSoup                  # noqa: WPS433
        except ImportError:
            logger.info("[cpcif] beautifulsoup4 not installed; skipping")
            return

        for url in self.profile.cpcif_channels:
            try:
                resp = http_get(url, timeout=20)
                resp.encoding = resp.apparent_encoding
                soup = BeautifulSoup(resp.text, "html.parser")
            except Exception as exc:                        # noqa: BLE001
                logger.warning("[cpcif] %s failed: %s", url, exc)
                continue
            for a in soup.select("a"):
                title = (a.get_text() or "").strip()
                href = a.get("href", "")
                if len(title) < 8 or not href:
                    continue
                if not matches_keywords(title, self.profile.keywords_cn):
                    continue
                full = urljoin(url, href)
                # try to find a date next to the link (常见样式 [2024-04-29])
                date_match = re.search(r"(20\d{2}[-/]\d{1,2}[-/]\d{1,2})",
                                       a.parent.get_text() if a.parent else "")
                published = ""
                if date_match:
                    raw = date_match.group(1).replace("/", "-")
                    parts = raw.split("-")
                    published = f"{parts[0]}-{int(parts[1]):02d}-{int(parts[2]):02d}"
                yield NewsItem(
                    source=self.name,
                    industry=self.profile.name,
                    title=title,
                    url=full,
                    published_at=published,
                )
            polite_sleep(self.delay)
