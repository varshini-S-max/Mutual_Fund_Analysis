from pathlib import Path
import subprocess
import sys
import argparse

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"

ETL_SCRIPT = SCRIPTS_DIR / "automated_etl.py"
REPORT_SCRIPT = SCRIPTS_DIR / "weekly_email_report.py"


def run_step(name, script):
    print("\n" + "=" * 60)
    print(f"STARTING: {name}")
    print("=" * 60)

    if not script.exists():
        raise FileNotFoundError(f"Script not found: {script}")

    subprocess.run(
        [sys.executable, str(script)],
        cwd=BASE_DIR,
        check=True
    )

    print(f"\n{name} completed successfully.")


def main():
    parser = argparse.ArgumentParser(
        description="Mutual Fund Analysis Master Pipeline"
    )

    parser.add_argument(
        "--skip-etl",
        action="store_true",
        help="Skip automated NAV data ingestion"
    )

    args = parser.parse_args()

    print("\nMUTUAL FUND ANALYSIS PIPELINE")
    print("Project:", BASE_DIR)

    try:
        if not args.skip_etl:
            run_step("AUTOMATED NAV ETL", ETL_SCRIPT)

        run_step("WEEKLY HTML REPORT", REPORT_SCRIPT)

        print("\n" + "=" * 60)
        print("PIPELINE COMPLETED SUCCESSFULLY")
        print("=" * 60)

    except subprocess.CalledProcessError as error:
        print(f"\nPIPELINE FAILED. Exit code: {error.returncode}")
        sys.exit(error.returncode)

    except Exception as error:
        print(f"\nPIPELINE ERROR: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
