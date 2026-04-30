"""FRED — Federal Reserve Bank of St. Louis.

Docs: https://fred.stlouisfed.org/docs/api/fred/
Free API key: https://fredaccount.stlouisfed.org/apikeys
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from ..base import BaseFetcher, DataPoint
from ..utils import http_get, polite_sleep

logger = logging.getLogger(__name__)
ENDPOINT = "https://api.stlouisfed.org/fred/series/observations"


class FredFetcher(BaseFetcher):
    name = "fred"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)
        self.api_key = runtime.fred_api_key
        self.delay = runtime.request_delay
        self.history_days = max(runtime.history_days, 30)

    def fetch(self):
        if not self.api_key:
            logger.info("[fred] FRED_API_KEY not set; skipping")
            return
        start = (datetime.utcnow() - timedelta(days=self.history_days)).strftime("%Y-%m-%d")
        for series_id, label in self.profile.fred_series:
            try:
                resp = http_get(ENDPOINT, params={
                    "series_id": series_id,
                    "api_key": self.api_key,
                    "file_type": "json",
                    "observation_start": start,
                }).json()
            except Exception as exc:                        # noqa: BLE001
                logger.warning("[fred] %s failed: %s", series_id, exc)
                continue
            for obs in resp.get("observations", []):
                raw = obs.get("value")
                try:
                    value = None if raw in (".", None) else float(raw)
                except ValueError:
                    value = None
                yield DataPoint(
                    source=self.name,
                    industry=self.profile.name,
                    series_id=series_id,
                    series_name=label,
                    date=obs.get("date"),
                    value=value,
                )
            polite_sleep(self.delay)
