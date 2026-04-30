"""US Energy Information Administration — Open Data v2.

Docs: https://www.eia.gov/opendata/
Need free API key from https://www.eia.gov/opendata/register.php
Series for petrochemicals are listed in config.PETROCHEMICAL.eia_series.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from ..base import BaseFetcher, DataPoint
from ..utils import http_get, polite_sleep

logger = logging.getLogger(__name__)
ENDPOINT = "https://api.eia.gov/v2/seriesid/{series_id}/data/"


class EiaFetcher(BaseFetcher):
    name = "eia"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)
        self.api_key = runtime.eia_api_key
        self.delay = runtime.request_delay
        self.history_days = max(runtime.history_days, 30)   # need a window for weekly series

    def fetch(self):
        if not self.api_key:
            logger.info("[eia] EIA_API_KEY not set; skipping")
            return
        start = (datetime.utcnow() - timedelta(days=self.history_days)).strftime("%Y-%m-%d")
        for series_id, label in self.profile.eia_series:
            try:
                resp = http_get(
                    ENDPOINT.format(series_id=series_id),
                    params={"api_key": self.api_key, "start": start, "length": 200},
                ).json()
            except Exception as exc:                        # noqa: BLE001
                logger.warning("[eia] %s failed: %s", series_id, exc)
                continue
            for row in resp.get("response", {}).get("data", []):
                date = row.get("period")
                value = row.get("value")
                try:
                    value = float(value) if value is not None else None
                except (TypeError, ValueError):
                    value = None
                yield DataPoint(
                    source=self.name,
                    industry=self.profile.name,
                    series_id=series_id,
                    series_name=label,
                    date=date,
                    value=value,
                    unit=row.get("units", ""),
                )
            polite_sleep(self.delay)
