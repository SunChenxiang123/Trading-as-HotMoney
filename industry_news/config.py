"""Industry profiles and source configuration.

A profile bundles everything needed to point the fetchers at one industry:
keywords, API series ids, ticker lists, HS codes, RSS feeds.

Default profile = 石油化工 (petrochemicals). Add new profiles below and
select one with `--industry <name>` from the CLI.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

try:                                                # optional
    from dotenv import load_dotenv
    _ENV_PATH = Path(__file__).parent / ".env"
    if _ENV_PATH.exists():
        load_dotenv(_ENV_PATH)
except ImportError:
    pass


@dataclass
class CnStock:
    code: str          # e.g. "600028"
    market: str        # "sse" / "szse" / "hkex"
    name: str = ""

    @property
    def cninfo_stock(self) -> str:
        prefix = "gssh0" if self.market == "sse" else "gssz0"
        return f"{self.code},{prefix}{self.code}"


@dataclass
class IndustryProfile:
    name: str
    display_name: str
    keywords_cn: list[str]
    keywords_en: list[str]

    eia_series: list[tuple[str, str]] = field(default_factory=list)        # (id, label)
    fred_series: list[tuple[str, str]] = field(default_factory=list)
    worldbank_indicators: list[tuple[str, str]] = field(default_factory=list)

    cn_stocks: list[CnStock] = field(default_factory=list)
    us_tickers: list[str] = field(default_factory=list)
    sec_search_terms: list[str] = field(default_factory=list)

    hs_codes: list[str] = field(default_factory=list)        # for UN Comtrade / customs
    sci99_categories: list[str] = field(default_factory=list)

    rss_feeds: list[tuple[str, str]] = field(default_factory=list)         # (label, url)
    cpcif_channels: list[str] = field(default_factory=list)
    gdelt_themes: list[str] = field(default_factory=list)

    akshare_calls: list[tuple[str, str, dict]] = field(default_factory=list)
    # (label, akshare-function-name, kwargs)

    @property
    def all_keywords(self) -> list[str]:
        return [*self.keywords_cn, *self.keywords_en]


PETROCHEMICAL = IndustryProfile(
    name="petrochemical",
    display_name="石油化工",
    keywords_cn=[
        "石油", "原油", "成品油", "汽油", "柴油", "天然气", "LNG",
        "石化", "化工", "炼化", "炼油", "乙烯", "丙烯", "苯", "PX", "PTA",
        "MEG", "聚乙烯", "聚丙烯", "聚酯", "纯碱", "烧碱",
        "OPEC", "欧佩克", "页岩油",
    ],
    keywords_en=[
        "crude oil", "petroleum", "petrochemical", "refinery", "refining",
        "ethylene", "propylene", "naphtha", "PX", "PTA", "MEG",
        "polyethylene", "polypropylene", "OPEC", "shale", "LNG", "natural gas",
    ],
    eia_series=[
        ("PET.RWTC.D", "WTI 现货 ($/bbl, 日)"),
        ("PET.RBRTE.D", "Brent 现货 ($/bbl, 日)"),
        ("PET.WCRSTUS1.W", "美国商业原油库存 (千桶, 周)"),
        ("PET.WCRFPUS2.W", "美国炼厂原油加工量 (千桶/日, 周)"),
        ("NG.RNGWHHD.D", "Henry Hub 天然气 ($/MMBtu, 日)"),
    ],
    fred_series=[
        ("DCOILWTICO", "WTI Crude Oil"),
        ("DCOILBRENTEU", "Brent Crude Oil"),
        ("WPU0571", "PPI: Industrial Chemicals"),
        ("PCU32411324113", "PPI: Petroleum Refineries"),
    ],
    worldbank_indicators=[
        ("CRUDE_PETRO", "Crude oil, average"),
        ("CRUDE_BRENT", "Crude oil, Brent"),
        ("CRUDE_WTI", "Crude oil, WTI"),
        ("NGAS_US", "Natural gas, US"),
    ],
    cn_stocks=[
        CnStock("600028", "sse", "中国石化"),
        CnStock("601857", "sse", "中国石油"),
        CnStock("600688", "sse", "上海石化"),
        CnStock("600871", "sse", "石化油服"),
        CnStock("600346", "sse", "恒力石化"),
        CnStock("002648", "szse", "卫星化学"),
        CnStock("000301", "szse", "东方盛虹"),
        CnStock("600309", "sse", "万华化学"),
    ],
    us_tickers=["XOM", "CVX", "COP", "BP", "SHEL", "DOW", "LYB"],
    sec_search_terms=["ethylene", "naphtha cracker", "refinery margin"],
    hs_codes=["2709", "2710", "2711", "2901", "2902", "3901", "3902", "3907"],
    sci99_categories=["nyhg", "nengyuan"],          # 化工 / 能源
    rss_feeds=[
        ("OPEC Press Releases", "https://www.opec.org/opec_web/en/press_room/press_releases.xml"),
        ("Reuters Energy",      "https://www.reutersagency.com/feed/?best-sectors=energy&post_type=best"),
        ("EIA Today In Energy", "https://www.eia.gov/tools/rss/todayinenergy.xml"),
        ("国家能源局新闻",        "http://www.nea.gov.cn/rss/yaowen.xml"),
        ("中国石化新闻",          "http://www.sinopecgroup.com/group/xwzx/gsyw/rss.xml"),
    ],
    cpcif_channels=[
        "https://www.cpcif.org.cn/list_news_zh-cn_1083.html",   # 行业要闻
        "https://www.cpcif.org.cn/list_news_zh-cn_1084.html",   # 政策法规
    ],
    gdelt_themes=["ENV_OIL", "ENV_GAS", "ECON_OILSPILL", "MANUFACTURING"],
    akshare_calls=[
        ("中国 PPI",            "macro_china_ppi_yearly", {}),
        ("布伦特/WTI 期货行情",  "futures_foreign_commodity_realtime", {"subject": "BRENT"}),
        ("国内原油期货 SC",      "futures_main_sina",      {"symbol": "SC0"}),
        ("东方财富新闻",         "stock_news_em",          {"symbol": "石油"}),
    ],
)


PROFILES: dict[str, IndustryProfile] = {
    "petrochemical": PETROCHEMICAL,
}


def get_profile(name: str) -> IndustryProfile:
    if name not in PROFILES:
        raise KeyError(f"unknown profile {name!r}; known: {list(PROFILES)}")
    return PROFILES[name]


# --- runtime config (env vars) -------------------------------------------------

@dataclass
class RuntimeConfig:
    db_path: str = "industry_news.db"
    eia_api_key: Optional[str] = None
    fred_api_key: Optional[str] = None
    sec_user_agent: Optional[str] = None
    request_delay: float = 0.7
    history_days: int = 7

    @classmethod
    def from_env(cls) -> "RuntimeConfig":
        return cls(
            db_path=os.getenv("INDUSTRY_NEWS_DB", "industry_news.db"),
            eia_api_key=os.getenv("EIA_API_KEY"),
            fred_api_key=os.getenv("FRED_API_KEY"),
            sec_user_agent=os.getenv("SEC_USER_AGENT"),
            request_delay=float(os.getenv("REQUEST_DELAY", "0.7")),
            history_days=int(os.getenv("HISTORY_DAYS", "7")),
        )
