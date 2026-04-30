"""Source fetchers. Each module exposes one or more BaseFetcher subclasses."""
from .akshare_src import AkshareFetcher
from .cninfo import CninfoFetcher
from .cpcif import CpcifFetcher
from .eia import EiaFetcher
from .fred import FredFetcher
from .gdelt import GdeltFetcher
from .opec import OpecFetcher
from .rss import RssFetcher
from .sci99 import Sci99Fetcher
from .sec_edgar import SecEdgarFetcher
from .stats_cn import StatsCnFetcher
from .worldbank import WorldBankFetcher

ALL_FETCHERS = [
    EiaFetcher,
    FredFetcher,
    WorldBankFetcher,
    StatsCnFetcher,
    CninfoFetcher,
    SecEdgarFetcher,
    AkshareFetcher,
    OpecFetcher,
    CpcifFetcher,
    Sci99Fetcher,
    RssFetcher,
    GdeltFetcher,
]

__all__ = [c.__name__ for c in ALL_FETCHERS] + ["ALL_FETCHERS"]
