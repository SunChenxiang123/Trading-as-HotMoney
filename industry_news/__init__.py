"""industry_news — automated, first-hand industry intel ingestion.

Run: `python -m industry_news.run_once --industry petrochemical`
"""
from .base import BaseFetcher, DataPoint, NewsItem          # noqa: F401
from .config import RuntimeConfig, get_profile, PROFILES    # noqa: F401
from .storage import Storage                                # noqa: F401

__version__ = "0.1.0"
