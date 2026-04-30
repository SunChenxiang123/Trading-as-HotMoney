"""SEC EDGAR full-text search — covers every 10-K, 10-Q, 8-K, S-1.

Docs: https://efts.sec.gov/LATEST/search-index?q=...
SEC asks every API consumer to set a contact email in User-Agent
(see https://www.sec.gov/os/accessing-edgar-data).
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from ..base import BaseFetcher, NewsItem
from ..utils import http_get, polite_sleep

logger = logging.getLogger(__name__)
ENDPOINT = "https://efts.sec.gov/LATEST/search-index"


class SecEdgarFetcher(BaseFetcher):
    name = "sec_edgar"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)
        self.user_agent = runtime.sec_user_agent
        self.delay = runtime.request_delay
        self.history_days = runtime.history_days

    def fetch(self):
        if not self.user_agent:
            logger.info("[sec_edgar] SEC_USER_AGENT not set; skipping "
                        "(SEC requires a contact-email UA)")
            return
        end = datetime.utcnow().date()
        start = end - timedelta(days=max(self.history_days, 30))
        terms = list(self.profile.sec_search_terms or self.profile.keywords_en)
        # Also pull anything filed by the industry's tickers
        ticker_query = " OR ".join(self.profile.us_tickers)
        if ticker_query:
            terms.append(ticker_query)
        headers = {"User-Agent": self.user_agent}
        for term in terms:
            try:
                resp = http_get(ENDPOINT, params={
                    "q": f'"{term}"',
                    "dateRange": "custom",
                    "startdt": start.isoformat(),
                    "enddt": end.isoformat(),
                    "forms": "10-K,10-Q,8-K",
                }, headers=headers, timeout=20).json()
            except Exception as exc:                        # noqa: BLE001
                logger.warning("[sec_edgar] term %r failed: %s", term, exc)
                continue
            hits = (resp.get("hits") or {}).get("hits", [])
            for hit in hits:
                src = hit.get("_source") or {}
                cik = (src.get("ciks") or ["?"])[0]
                accession = (hit.get("_id") or "").split(":")[0]
                form = src.get("form") or ""
                title = f"[{form}] {src.get('display_names', ['?'])[0]} — {term}"
                doc_url = ("https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany"
                           f"&CIK={cik}&type={form}&dateb=&owner=include&count=10")
                yield NewsItem(
                    source=self.name,
                    industry=self.profile.name,
                    title=title,
                    url=doc_url,
                    published_at=src.get("file_date") or "",
                    summary=", ".join(src.get("display_names", [])[:3]),
                )
            polite_sleep(self.delay)
