"""OPEC press releases + Monthly Oil Market Report (MOMR) link discovery.

The press-release RSS is also covered by RssFetcher, but here we additionally
look up the latest MOMR PDF link from the public reports page so downstream
agents can ingest the full report.
"""
from __future__ import annotations

import logging
import re

from ..base import BaseFetcher, NewsItem
from ..utils import http_get

logger = logging.getLogger(__name__)
MOMR_PAGE = "https://www.opec.org/opec_web/en/publications/202.htm"
PDF_RE = re.compile(r'href="([^"]+\.pdf)"', re.I)


class OpecFetcher(BaseFetcher):
    name = "opec"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)

    def fetch(self):
        try:
            html = http_get(MOMR_PAGE, timeout=20).text
        except Exception as exc:                            # noqa: BLE001
            logger.warning("[opec] page fetch failed: %s", exc)
            return
        seen = set()
        for match in PDF_RE.finditer(html):
            href = match.group(1)
            if "MOMR" not in href.upper():
                continue
            url = href if href.startswith("http") else f"https://www.opec.org{href}"
            if url in seen:
                continue
            seen.add(url)
            # Try to extract YYYY-MM from filename
            m = re.search(r"(\d{4})[-_/]?([01]\d)", href)
            published = f"{m.group(1)}-{m.group(2)}-01" if m else ""
            yield NewsItem(
                source=self.name,
                industry=self.profile.name,
                title=f"OPEC Monthly Oil Market Report — {published or href.split('/')[-1]}",
                url=url,
                published_at=published,
                summary="OPEC Monthly Oil Market Report (PDF)",
            )
            if len(seen) >= 6:
                break
