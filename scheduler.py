import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

RUN_HOUR = 15
RUN_MINUTE = 0
WINDOW_MINUTES = 10
SEND_DELAY_SECONDS = 120
MAX_EMAILS_PER_RUN = (WINDOW_MINUTES * 60) // SEND_DELAY_SECONDS


AUTOMATE_ARGS = [str(MAX_EMAILS_PER_RUN)]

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
    print(
        f"Daily window: {RUN_HOUR:02d}:{RUN_MINUTE:02d} to "
        f"{RUN_HOUR:02d}:{RUN_MINUTE + WINDOW_MINUTES:02d}; "
        f"max emails per run: {MAX_EMAILS_PER_RUN}"
    )

    last_run_date = None
    while True:
        now = datetime.now()
        window_start = now.replace(hour=RUN_HOUR, minute=RUN_MINUTE, second=0, microsecond=0)
        window_end = window_start + timedelta(minutes=WINDOW_MINUTES)

        in_window = window_start <= now < window_end
        if in_window and last_run_date != now.date():
            run_automate()
            last_run_date = now.date()
            time.sleep(1)
            continue

        next_run = get_next_run(now)
        wait_seconds = int((next_run - now).total_seconds())
        print(f"[{now:%Y-%m-%d %H:%M:%S}] Next run at {next_run:%Y-%m-%d %H:%M:%S}")
        time.sleep(max(wait_seconds, 1))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nScheduler stopped.")
