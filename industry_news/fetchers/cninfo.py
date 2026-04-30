"""巨潮资讯网 (cninfo.com.cn) — A 股全部公告.

Hits the same JSON endpoint the front-end uses:
  POST http://www.cninfo.com.cn/new/hisAnnouncement/query
The PDF/HTML attachment lives at  http://static.cninfo.com.cn/{adjunctUrl}.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from ..base import BaseFetcher, NewsItem
from ..utils import http_post, polite_sleep

logger = logging.getLogger(__name__)
ENDPOINT = "http://www.cninfo.com.cn/new/hisAnnouncement/query"
ATTACH_BASE = "http://static.cninfo.com.cn/"


class CninfoFetcher(BaseFetcher):
    name = "cninfo"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)
        self.delay = runtime.request_delay
        self.history_days = runtime.history_days

    def fetch(self):
        if not self.profile.cn_stocks:
            return
        end = datetime.utcnow().date()
        start = end - timedelta(days=max(self.history_days, 7))
        date_range = f"{start:%Y-%m-%d}~{end:%Y-%m-%d}"
        for stock in self.profile.cn_stocks:
            column = "sse" if stock.market == "sse" else "szse"
            payload = {
                "pageNum": "1",
                "pageSize": "30",
                "column": column,
                "tabName": "fulltext",
                "stock": stock.cninfo_stock,
                "seDate": date_range,
                "isHLtitle": "true",
            }
            try:
                resp = http_post(ENDPOINT, data=payload, timeout=20).json()
            except Exception as exc:                        # noqa: BLE001
                logger.warning("[cninfo] %s failed: %s", stock.code, exc)
                continue
            for ann in resp.get("announcements") or []:
                title = ann.get("announcementTitle") or ""
                adj = ann.get("adjunctUrl") or ""
                ts = ann.get("announcementTime")
                published = ""
                if ts:
                    try:
                        published = datetime.utcfromtimestamp(int(ts) / 1000)\
                                            .strftime("%Y-%m-%dT%H:%M:%SZ")
                    except (TypeError, ValueError):
                        pass
                yield NewsItem(
                    source=self.name,
                    industry=self.profile.name,
                    title=f"[{stock.name or stock.code}] {title}",
                    url=ATTACH_BASE + adj if adj else "",
                    published_at=published,
                    summary=ann.get("announcementTypeName") or "",
                )
            polite_sleep(self.delay)
