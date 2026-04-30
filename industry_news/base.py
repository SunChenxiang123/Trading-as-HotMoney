"""Base classes shared by every fetcher.

Two record types:
- NewsItem: qualitative text (announcement, press release, headline, report).
- DataPoint: a single (series, date, value) tuple from a structured time series.
"""
from __future__ import annotations

import hashlib
import logging
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Iterable, Optional

logger = logging.getLogger(__name__)


def _utcnow_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def stable_id(*parts: str) -> str:
    h = hashlib.sha1("||".join(p or "" for p in parts).encode("utf-8")).hexdigest()
    return h[:32]


@dataclass
class NewsItem:
    source: str
    industry: str
    title: str
    url: str = ""
    published_at: str = ""           # ISO8601 if known, else ""
    summary: str = ""
    content: str = ""
    raw_json: str = ""
    fetched_at: str = field(default_factory=_utcnow_iso)

    @property
    def id(self) -> str:
        return stable_id(self.source, self.url or self.title, self.published_at)

    def to_row(self) -> dict:
        d = asdict(self)
        d["id"] = self.id
        return d


@dataclass
class DataPoint:
    source: str
    series_id: str
    date: str                 # ISO date YYYY-MM-DD
    value: Optional[float]
    industry: str = ""
    series_name: str = ""
    unit: str = ""
    fetched_at: str = field(default_factory=_utcnow_iso)

    @property
    def id(self) -> str:
        return stable_id(self.source, self.series_id, self.date)

    def to_row(self) -> dict:
        d = asdict(self)
        d["id"] = self.id
        return d


class BaseFetcher(ABC):
    """One fetcher per data source.

    Subclasses implement `fetch()` and return an iterable of NewsItem / DataPoint.
    The runner is responsible for persistence and dedup.
    """

    name: str = "unnamed"

    def __init__(self, profile, **opts):
        self.profile = profile          # IndustryProfile
        self.opts = opts

    @abstractmethod
    def fetch(self) -> Iterable:
        """Yield NewsItem or DataPoint instances."""

    def safe_fetch(self) -> list:
        """Wrap fetch() so a single failing source doesn't kill the whole run."""
        try:
            items = list(self.fetch())
            logger.info("[%s] fetched %d items", self.name, len(items))
            return items
        except Exception as exc:                       # noqa: BLE001
            logger.warning("[%s] failed: %s", self.name, exc, exc_info=False)
            return []
