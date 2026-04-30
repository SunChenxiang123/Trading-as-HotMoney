"""AKShare 包装器.

AKShare 聚合了大量国内财经数据接口（期货、宏观、新闻、研报），适合
快速覆盖那些没有官方公开 API 的国内信息。它是免费的开源 Python 库。

Install: pip install akshare
"""
from __future__ import annotations

import logging
from datetime import datetime

from ..base import BaseFetcher, DataPoint, NewsItem

logger = logging.getLogger(__name__)


class AkshareFetcher(BaseFetcher):
    name = "akshare"

    def __init__(self, profile, runtime, **opts):
        super().__init__(profile, **opts)

    def fetch(self):
        try:
            import akshare as ak                   # noqa: WPS433
        except ImportError:
            logger.info("[akshare] akshare not installed; skipping. "
                        "pip install akshare to enable.")
            return

        for label, fn_name, kwargs in self.profile.akshare_calls:
            fn = getattr(ak, fn_name, None)
            if fn is None:
                logger.warning("[akshare] function %s not found in akshare", fn_name)
                continue
            try:
                df = fn(**kwargs)
            except Exception as exc:                        # noqa: BLE001
                logger.warning("[akshare] %s(%s) failed: %s", fn_name, kwargs, exc)
                continue
            if df is None or getattr(df, "empty", False):
                continue
            yield from self._normalize(label, fn_name, df)

    def _normalize(self, label, fn_name, df):
        """Best-effort conversion of an AKShare DataFrame into our records."""
        cols = [str(c) for c in df.columns]

        # News-shaped frames
        if any(c in cols for c in ("title", "新闻标题", "标题")):
            for _, row in df.head(50).iterrows():
                title = (row.get("title") or row.get("新闻标题")
                         or row.get("标题") or "")
                url = (row.get("url") or row.get("新闻链接")
                       or row.get("链接") or "")
                published = (row.get("datetime") or row.get("发布时间")
                             or row.get("date") or "")
                yield NewsItem(
                    source=f"{self.name}:{fn_name}",
                    industry=self.profile.name,
                    title=str(title),
                    url=str(url),
                    published_at=str(published),
                    summary=label,
                )
            return

        # Time-series frames: try to detect a date col + a numeric col
        date_col = next((c for c in cols if c in ("date", "日期", "时间", "month")), None)
        if date_col is None:
            return
        numeric_cols = [c for c in cols if c != date_col]
        for _, row in df.tail(60).iterrows():
            date = str(row[date_col])
            for col in numeric_cols:
                try:
                    value = float(row[col])
                except (TypeError, ValueError):
                    continue
                yield DataPoint(
                    source=f"{self.name}:{fn_name}",
                    industry=self.profile.name,
                    series_id=f"{fn_name}.{col}",
                    series_name=f"{label} - {col}",
                    date=date[:10],
                    value=value,
                )
