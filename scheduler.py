import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

# Configure when to run every day (24-hour format)
RUN_HOUR = 10
RUN_MINUTE = 0

# Optional: pass row range to automate.py
# Example: [] sends all, [0, 10] sends rows 0-9
AUTOMATE_ARGS = []

BASE_DIR = Path(__file__).resolve().parent
AUTOMATE_SCRIPT = BASE_DIR / "automate.py"


def get_next_run(now: datetime) -> datetime:
    next_run = now.replace(hour=RUN_HOUR, minute=RUN_MINUTE, second=0, microsecond=0)
    if next_run <= now:
        next_run += timedelta(days=1)
    return next_run


def run_automate() -> None:
    cmd = [sys.executable, str(AUTOMATE_SCRIPT)] + [str(arg) for arg in AUTOMATE_ARGS]
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] Running: {' '.join(cmd)}")

    result = subprocess.run(cmd, cwd=str(BASE_DIR), check=False)
    if result.returncode == 0:
        print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] automate.py finished successfully")
    else:
        print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] automate.py failed with code {result.returncode}")


def main() -> None:
    if not AUTOMATE_SCRIPT.exists():
        raise FileNotFoundError(f"Could not find script: {AUTOMATE_SCRIPT}")

    print("Scheduler started. Press Ctrl+C to stop.")
    while True:
        now = datetime.now()
        next_run = get_next_run(now)
        wait_seconds = int((next_run - now).total_seconds())

        print(f"[{now:%Y-%m-%d %H:%M:%S}] Next run at {next_run:%Y-%m-%d %H:%M:%S}")
        time.sleep(max(wait_seconds, 1))
        run_automate()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nScheduler stopped.")
