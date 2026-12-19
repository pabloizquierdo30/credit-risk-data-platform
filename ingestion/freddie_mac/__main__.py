"""Command line entry point.

    python -m ingestion.freddie_mac prepare      # real data: unzip manual downloads
    python -m ingestion.freddie_mac synthetic    # fake data with the same layout
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from . import prepare, synthetic

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RAW = REPO_ROOT / "data" / "raw" / "freddie_mac"
DEFAULT_LANDING = REPO_ROOT / "data" / "landing" / "freddie_mac"


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m ingestion.freddie_mac")
    parser.add_argument("--landing-dir", type=Path, default=DEFAULT_LANDING)
    sub = parser.add_subparsers(dest="command", required=True)

    p_prep = sub.add_parser("prepare", help="extract downloaded zips into the landing zone")
    p_prep.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW)
    p_prep.add_argument("--overwrite", action="store_true")

    p_syn = sub.add_parser("synthetic", help="generate synthetic data with the same layout")
    p_syn.add_argument("--loans-per-vintage", type=int, default=400)
    p_syn.add_argument("--seed", type=int, default=42)

    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    if args.command == "prepare":
        files = prepare.extract_zips(args.raw_dir, args.landing_dir, args.overwrite)
    else:
        files = synthetic.generate(
            args.landing_dir, loans_per_vintage=args.loans_per_vintage, seed=args.seed
        )

    logging.info("%d file(s) written to %s", len(files), args.landing_dir)


if __name__ == "__main__":
    main()
