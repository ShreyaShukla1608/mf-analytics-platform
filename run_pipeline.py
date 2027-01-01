"""Master execution script for the Bluestock Mutual Fund Analytics Platform."""

from __future__ import annotations

import argparse
import logging
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent


def configure_logging() -> None:
    """Configure clean pipeline logging for reproducible CLI runs."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def run_step(name: str, script_rel_path: str, optional: bool = False) -> None:
    """Execute a pipeline script as a subprocess and fail fast on errors."""
    script_path = ROOT_DIR / script_rel_path
    if not script_path.exists():
        msg = f"Step '{name}' skipped: {script_rel_path} not found."
        if optional:
            logging.warning(msg)
            return
        raise FileNotFoundError(msg)

    logging.info("Starting step: %s (%s)", name, script_rel_path)
    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=ROOT_DIR,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Step '{name}' failed with exit code {result.returncode}.")
    logging.info("Completed step: %s", name)


def parse_args() -> argparse.Namespace:
    """Parse CLI flags for full or partial pipeline execution."""
    parser = argparse.ArgumentParser(
        description="Run the Mutual Fund Analytics ETL, analytics, and verification pipeline."
    )
    parser.add_argument(
        "--skip-verify",
        action="store_true",
        help="Skip the final deliverable verification check.",
    )
    return parser.parse_args()


def main() -> None:
    """Orchestrate ingestion, SQLite loading, recommender exports, and verification."""
    configure_logging()
    args = parse_args()

    run_step("Extract & Validate", "src/data_ingestion.py")
    run_step("Load SQLite DB", "src/load_sqlite.py")
    run_step("Recommender & Exports", "src/recommender.py", optional=True)

    if not args.skip_verify:
        run_step("Verify Deliverables", "src/verify_dashboard_deliverables.py", optional=True)

    logging.info("Pipeline run completed successfully.")


if __name__ == "__main__":
    main()