"""HTTP helpers, retry, polite delays, keyword filter."""
from __future__ import annotations

import logging
import random
import time
from typing import Any, Optional

import requests

logger = logging.getLogger(__name__)

DEFAULT_HEADERS = {
    "User-Agent": (
        "industry-news-bot/0.1 (+https://github.com/SunChenxiang123/Trading-as-HotMoney) "
        "research-only contact: ops@example.com"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.7",
}


def http_get(url: str,
             *,
             params: Optional[dict] = None,
             headers: Optional[dict] = None,
             timeout: int = 30,
             retries: int = 3,
             backoff: float = 1.5) -> requests.Response:
    """GET with retries + jittered backoff. Raises on final failure."""
    h = {**DEFAULT_HEADERS, **(headers or {})}
    last_exc: Optional[Exception] = None
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(url, params=params, headers=h, timeout=timeout)
            r.raise_for_status()
            return r
        except (requests.RequestException, ValueError) as exc:
            last_exc = exc
            if attempt == retries:
                break
            sleep = backoff ** attempt + random.uniform(0, 0.5)
            logger.debug("GET %s failed (%s); retry %d in %.1fs", url, exc, attempt, sleep)
            time.sleep(sleep)
    raise RuntimeError(f"GET {url} failed after {retries} attempts: {last_exc}")


def http_post(url: str,
              *,
              data: Any = None,
              json_body: Any = None,
              headers: Optional[dict] = None,
              timeout: int = 30,
              retries: int = 3,
              backoff: float = 1.5) -> requests.Response:
    h = {**DEFAULT_HEADERS, **(headers or {})}
    last_exc: Optional[Exception] = None
    for attempt in range(1, retries + 1):
        try:
            r = requests.post(url, data=data, json=json_body, headers=h, timeout=timeout)
            r.raise_for_status()
            return r
        except (requests.RequestException, ValueError) as exc:
            last_exc = exc
            if attempt == retries:
                break
            time.sleep(backoff ** attempt + random.uniform(0, 0.5))
    raise RuntimeError(f"POST {url} failed after {retries} attempts: {last_exc}")


def matches_keywords(text: str, keywords: list[str]) -> bool:
    """Case-insensitive substring match against any keyword."""
    if not keywords:
        return True
    if not text:
        return False
    low = text.lower()
    return any(k.lower() in low for k in keywords)


def polite_sleep(seconds: float = 0.7) -> None:
    """Small jittered delay between requests on the same host."""
    time.sleep(seconds + random.uniform(0, 0.3))
