"""Long-running scheduler. Periodically calls run_once.main().

Usage:
  python -m industry_news.schedule --industry petrochemical --interval-minutes 60
"""
from __future__ import annotations

import argparse
import logging
import signal
import sys
import time

from .run_once import configure_logging, main as run_once_main


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Periodic industry news collector.")
    p.add_argument("--industry", default="petrochemical")
    p.add_argument("--interval-minutes", type=int, default=60)
    p.add_argument("--only", default="")
    p.add_argument("--skip", default="")
    p.add_argument("--db", default=None)
    p.add_argument("-v", "--verbose", action="store_true")
    return p.parse_args(argv)


_STOP = False


def _handle_signal(signum, _frame):
    global _STOP                                            # noqa: PLW0603
    _STOP = True
    logging.getLogger("schedule").info("received signal %s, exiting", signum)


def main(argv=None) -> int:
    args = parse_args(argv)
    configure_logging(args.verbose)
    log = logging.getLogger("schedule")

    signal.signal(signal.SIGINT, _handle_signal)
    signal.signal(signal.SIGTERM, _handle_signal)

    interval = max(args.interval_minutes, 1) * 60
    once_args = ["--industry", args.industry]
    if args.only:
        once_args += ["--only", args.only]
    if args.skip:
        once_args += ["--skip", args.skip]
    if args.db:
        once_args += ["--db", args.db]
    if args.verbose:
        once_args += ["--verbose"]

    while not _STOP:
        t0 = time.time()
        try:
            run_once_main(once_args)
        except Exception as exc:                            # noqa: BLE001
            log.error("run_once raised: %s", exc, exc_info=True)
        elapsed = time.time() - t0
        wait = max(interval - elapsed, 5)
        log.info("sleeping %.0fs until next cycle", wait)
        # broken sleep so SIGINT exits promptly
        for _ in range(int(wait)):
            if _STOP:
                break
            time.sleep(1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
