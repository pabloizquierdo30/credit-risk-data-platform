"""Extract downloaded Freddie Mac zip files into the landing zone read by dbt.

Freddie Mac requires a (free) registered account and acceptance of its terms
of use before downloading, so the download itself is a manual step: see
`docs/freddie_mac_download.md`. This module takes it from there:

    data/raw/freddie_mac/sample_2019.zip
        -> data/landing/freddie_mac/sample_orig_2019.txt
        -> data/landing/freddie_mac/sample_svcg_2019.txt
"""

from __future__ import annotations

import logging
import zipfile
from pathlib import Path

log = logging.getLogger(__name__)

EXPECTED_PREFIXES = ("sample_orig_", "sample_svcg_", "historical_data_")


def extract_zips(raw_dir: Path, landing_dir: Path, overwrite: bool = False) -> list[Path]:
    """Extract every .txt member of every zip in `raw_dir` into `landing_dir`.

    Returns the paths of the files written. Existing files are skipped unless
    `overwrite` is True, which makes the step idempotent (safe to re-run).
    """
    zips = sorted(raw_dir.glob("*.zip"))
    if not zips:
        raise FileNotFoundError(
            f"No zip files found in {raw_dir}. Download them first "
            "(see docs/freddie_mac_download.md)."
        )

    landing_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    for zip_path in zips:
        with zipfile.ZipFile(zip_path) as zf:
            for member in zf.infolist():
                name = Path(member.filename).name  # flatten any folders inside the zip
                if not name.endswith(".txt") or not name.startswith(EXPECTED_PREFIXES):
                    log.debug("Skipping %s in %s", member.filename, zip_path.name)
                    continue
                target = landing_dir / name
                if target.exists() and not overwrite:
                    log.info("Already extracted: %s", target.name)
                    continue
                with zf.open(member) as src, target.open("wb") as dst:
                    while chunk := src.read(1024 * 1024):
                        dst.write(chunk)
                log.info("Extracted %s -> %s", zip_path.name, target)
                written.append(target)

    return written
