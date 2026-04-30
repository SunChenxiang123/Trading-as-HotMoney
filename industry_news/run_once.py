"""One-shot collection runner.

Usage:
  python -m industry_news.run_once --industry petrochemical
  python -m industry_news.run_once --only eia,fred,cninfo
  python -m industry_news.run_once --export news.json
"""
from __future__ import annotations

import argparse
import logging
import sys

from .config import RuntimeConfig, get_profile
from .fetchers import ALL_FETCHERS
from .storage import Storage


def configure_logging(verbose: bool) -> None:
    logging.basicConfig(
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
        level=logging.DEBUG if verbose else logging.INFO,
    )


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Fetch industry news/data once.")
    p.add_argument("--industry", default="petrochemical",
                   help="profile name (default: petrochemical)")
    p.add_argument("--only", default="",
                   help="comma-separated fetcher names to run")
    p.add_argument("--skip", default="",
                   help="comma-separated fetcher names to skip")
    p.add_argument("--db", default=None,
                   help="override sqlite path")
    p.add_argument("--export", default=None,
                   help="after run, dump latest news to this JSON path")
    p.add_argument("--list-sources", action="store_true",
                   help="list available fetchers and exit")
    p.add_argument("-v", "--verbose", action="store_true")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    configure_logging(args.verbose)
    log = logging.getLogger("run_once")

    if args.list_sources:
        for cls in ALL_FETCHERS:
            print(f"  {cls.name:<12} {cls.__module__}")
        return 0

    profile = get_profile(args.industry)
    runtime = RuntimeConfig.from_env()
    if args.db:
        runtime.db_path = args.db
    storage = Storage(runtime.db_path)

    only = {s.strip() for s in args.only.split(",") if s.strip()}
    skip = {s.strip() for s in args.skip.split(",") if s.strip()}

    selected = []
    for cls in ALL_FETCHERS:
        if only and cls.name not in only:
            continue
        if cls.name in skip:
            continue
        selected.append(cls)

    log.info("industry=%s, db=%s, fetchers=%s",
             profile.display_name, runtime.db_path,
             [c.name for c in selected])

    total_news, total_series = 0, 0
    for cls in selected:
        fetcher = cls(profile=profile, runtime=runtime)
        items = fetcher.safe_fetch()
        if not items:
            continue
        n, s = storage.save(items)
        total_news += n
        total_series += s
        log.info("[%s] +%d news, +%d series", cls.name, n, s)

    log.info("DONE: %d new news rows, %d new/updated data points",
             total_news, total_series)

    if args.export:
        n = storage.export_news_json(args.export, industry=profile.name)
        log.info("exported %d news rows -> %s", n, args.export)

    return 0


if __name__ == "__main__":
    sys.exit(main())
