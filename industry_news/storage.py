"""SQLite-backed storage. Two tables: news_items and data_series."""
from __future__ import annotations

import json
import logging
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterable

from .base import DataPoint, NewsItem

logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS news_items (
    id           TEXT PRIMARY KEY,
    source       TEXT NOT NULL,
    industry     TEXT NOT NULL,
    title        TEXT NOT NULL,
    url          TEXT,
    published_at TEXT,
    fetched_at   TEXT NOT NULL,
    summary      TEXT,
    content      TEXT,
    raw_json     TEXT
);
CREATE INDEX IF NOT EXISTS idx_news_published ON news_items(published_at DESC);
CREATE INDEX IF NOT EXISTS idx_news_industry  ON news_items(industry);
CREATE INDEX IF NOT EXISTS idx_news_source    ON news_items(source);

CREATE TABLE IF NOT EXISTS data_series (
    id          TEXT PRIMARY KEY,
    source      TEXT NOT NULL,
    industry    TEXT,
    series_id   TEXT NOT NULL,
    series_name TEXT,
    date        TEXT NOT NULL,
    value       REAL,
    unit        TEXT,
    fetched_at  TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_series_date   ON data_series(series_id, date DESC);
CREATE INDEX IF NOT EXISTS idx_series_source ON data_series(source);
"""


class Storage:
    def __init__(self, db_path: str | Path = "industry_news.db"):
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as c:
            c.executescript(SCHEMA)

    @contextmanager
    def _conn(self):
        conn = sqlite3.connect(self.db_path, timeout=30)
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def save(self, items: Iterable) -> tuple[int, int]:
        """Insert NewsItem / DataPoint records. Returns (news_inserted, series_inserted)."""
        news, series = 0, 0
        with self._conn() as conn:
            for item in items:
                if isinstance(item, NewsItem):
                    cur = conn.execute(
                        """INSERT OR IGNORE INTO news_items
                           (id, source, industry, title, url, published_at,
                            fetched_at, summary, content, raw_json)
                           VALUES (?,?,?,?,?,?,?,?,?,?)""",
                        (item.id, item.source, item.industry, item.title,
                         item.url, item.published_at, item.fetched_at,
                         item.summary, item.content, item.raw_json),
                    )
                    news += cur.rowcount
                elif isinstance(item, DataPoint):
                    cur = conn.execute(
                        """INSERT OR REPLACE INTO data_series
                           (id, source, industry, series_id, series_name,
                            date, value, unit, fetched_at)
                           VALUES (?,?,?,?,?,?,?,?,?)""",
                        (item.id, item.source, item.industry, item.series_id,
                         item.series_name, item.date, item.value, item.unit,
                         item.fetched_at),
                    )
                    series += cur.rowcount
        return news, series

    def latest_news(self, industry: str | None = None, limit: int = 50) -> list[dict]:
        q = "SELECT * FROM news_items"
        args: list = []
        if industry:
            q += " WHERE industry = ?"
            args.append(industry)
        q += " ORDER BY COALESCE(published_at, fetched_at) DESC LIMIT ?"
        args.append(limit)
        with self._conn() as c:
            c.row_factory = sqlite3.Row
            return [dict(r) for r in c.execute(q, args).fetchall()]

    def export_news_json(self, path: str | Path, industry: str | None = None) -> int:
        rows = self.latest_news(industry=industry, limit=10_000)
        Path(path).write_text(json.dumps(rows, ensure_ascii=False, indent=2),
                              encoding="utf-8")
        return len(rows)
