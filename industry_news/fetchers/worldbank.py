"""World Bank Pink Sheet (monthly commodity prices).

No API key required. The Pink Sheet is published monthly as XLSX, but the
public commodity price API exposes the same series as JSON via the
`api.worldbank.org/v2/en/commodity` endpoint.
"""
from __future__ import annotations

import logging
from datetime import datetime

from ..base import BaseFetcher, DataPoint
from ..utils import http_get, polite_sleep

logger = logging.getLogger(__name__)
ENDPOINT = "https://api.worldbank.org/v2/en/commodity/{commodity}/data"


class WorldBankFetcher(BaseFetcher):
    name = "worldbank"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)
        self.delay = runtime.request_delay

    def fetch(self):
        for code, label in self.profile.worldbank_indicators:
            try:
                resp = http_get(
                    ENDPOINT.format(commodity=code),
                    params={"format": "json", "per_page": 36},
                ).json()
            except Exception as exc:                        # noqa: BLE001
                logger.warning("[worldbank] %s failed: %s", code, exc)
                continue
            rows = resp[1] if isinstance(resp, list) and len(resp) > 1 else resp.get("data", [])
            for row in rows or []:
                date = row.get("date") or row.get("year")
                value = row.get("value")
                try:
                    value = float(value) if value is not None else None
                except (TypeError, ValueError):
                    value = None
                if not date:
                    continue
                # World Bank dates are like "2024M03"; normalize to YYYY-MM-01
                if "M" in date:
                    y, m = date.split("M")
                    date = f"{y}-{int(m):02d}-01"
                yield DataPoint(
                    source=self.name,
                    industry=self.profile.name,
                    series_id=code,
                    series_name=label,
                    date=date,
                    value=value,
                    unit="USD",
                )
            polite_sleep(self.delay)
