
import argparse
import logging
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INGESTION_DIR = ROOT / "datapulse" / "ingestion"
DBT_DIR = ROOT / "novamart_dbt"
LOG_DIR = ROOT / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            LOG_DIR / "pipeline.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ],
)

logger = logging.getLogger("datapulse")


def run_step(name, command, working_directory):
    logger.info("STARTED: %s", name)
    start_time = time.time()

    result = subprocess.run(
        command,
        cwd=working_directory,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if result.stdout:
        logger.info("%s output:\n%s", name, result.stdout.strip())

    if result.stderr:
        logger.info("%s messages:\n%s", name, result.stderr.strip())

    duration = round(time.time() - start_time, 2)

    if result.returncode != 0:
        logger.error(
            "FAILED: %s | Exit code: %s | Duration: %ss",
            name,
            result.returncode,
            duration
        )
        raise RuntimeError(f"Pipeline step failed: {name}")

    logger.info(
        "SUCCESS: %s | Duration: %ss",
        name,
        duration
    )


def main():
    parser = argparse.ArgumentParser(
        description="Run the NovaMart DataPulse pipeline"
    )
    parser.add_argument(
        "--generate",
        action="store_true",
        help="Regenerate synthetic CSV data before ingestion"
    )
    args = parser.parse_args()

    dbt_executable = shutil.which("dbt")

    if not dbt_executable:
        raise RuntimeError(
            "dbt executable not found. Activate the project virtual environment."
        )

    logger.info("=" * 55)
    logger.info("DATAPULSE PIPELINE STARTED")
    logger.info("=" * 55)

    pipeline_start = time.time()

    try:
        if args.generate:
            run_step(
                "Generate synthetic data",
                [
                    sys.executable,
                    str(INGESTION_DIR / "generate_data.py")
                ],
                ROOT
            )

        run_step(
            "Load data into PostgreSQL",
            [
                sys.executable,
                str(INGESTION_DIR / "load_data.py")
            ],
            ROOT
        )

        run_step(
            "dbt transformations",
            [dbt_executable, "run"],
            DBT_DIR
        )

        run_step(
            "dbt data tests",
            [dbt_executable, "test"],
            DBT_DIR
        )

        total_duration = round(time.time() - pipeline_start, 2)

        logger.info("=" * 55)
        logger.info(
            "DATAPULSE PIPELINE SUCCESS | Total duration: %ss",
            total_duration
        )
        logger.info("=" * 55)

    except Exception:
        total_duration = round(time.time() - pipeline_start, 2)
        logger.exception(
            "DATAPULSE PIPELINE FAILED | Duration: %ss",
            total_duration
        )
        raise


if __name__ == "__main__":
    main()
