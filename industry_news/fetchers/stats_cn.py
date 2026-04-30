"""国家统计局 data.stats.gov.cn — easyquery JSON interface.

This is the 'open' but undocumented endpoint that the official query page
uses internally. Returns monthly statistics by zb (指标) code. Codes are
visible in the query UI (e.g. A01010101 = 工业增加值).

We pull a curated set tied to the industry profile.
"""
from __future__ import annotations

import logging
import time

from ..base import BaseFetcher, DataPoint
from ..utils import http_get, polite_sleep

logger = logging.getLogger(__name__)
ENDPOINT = "https://data.stats.gov.cn/easyquery.htm"

# Curated indicator codes (zb) for petrochemicals. Add more per industry.
PETROCHEM_INDICATORS = [
    ("A01080101", "PPI 当月同比 (%)"),
    ("A0B0601",   "原油产量当月值 (万吨)"),
    ("A0B0608",   "天然气产量当月值 (亿立方米)"),
    ("A0B0J01",   "化学原料及制品当月值"),
    ("A0B0K01",   "石油加工炼焦工业当月值"),
]


class StatsCnFetcher(BaseFetcher):
    name = "stats_cn"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)
        self.delay = runtime.request_delay

    def fetch(self):
        # Currently the indicator list is fixed for petrochemical; for other
        # industries you can extend by adding a profile-level field.
        if self.profile.name != "petrochemical":
            return

        for zb, label in PETROCHEM_INDICATORS:
            params = {
                "m": "QueryData",
                "dbcode": "hgyd",                # 月度
                "rowcode": "zb",
                "colcode": "sj",
                "wds": "[]",
                "dfwds": f'[{{"wdcode":"zb","valuecode":"{zb}"}}]',
                "k1": str(int(time.time() * 1000)),
            }
            try:
                resp = http_get(ENDPOINT, params=params, timeout=20).json()
            except Exception as exc:                        # noqa: BLE001
                logger.warning("[stats_cn] %s failed: %s", zb, exc)
                continue
            datanodes = (resp.get("returndata") or {}).get("datanodes", [])
            for node in datanodes:
                try:
                    value = float(node["data"]["data"])
                except (KeyError, TypeError, ValueError):
                    continue
                # node["code"] looks like "zb.A01080101_sj.202403"
                code = node.get("code", "")
                if "_sj." not in code:
                    continue
                period = code.split("_sj.")[-1]   # 202403
                if len(period) == 6:
                    date = f"{period[:4]}-{period[4:6]}-01"
                elif len(period) == 4:
                    date = f"{period}-12-31"
                else:
                    continue
                yield DataPoint(
                    source=self.name,
                    industry=self.profile.name,
                    series_id=zb,
                    series_name=label,
                    date=date,
                    value=value,
                )
            polite_sleep(self.delay)
