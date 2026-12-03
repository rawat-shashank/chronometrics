import sys

from app.config import get_workout_watch_path
from app.database import init_db
from app.parsers.workouts import process_workout_file


def run_ingestion():
    print("[Ingest] Starting data ingestion job...")
    init_db()

    workout_path = get_workout_watch_path()

    count = 0
    if workout_path.exists():
        print(f"[Ingest] Scanning workout directory: {workout_path.resolve()}")
        for md_file in workout_path.rglob("*.md"):
            process_workout_file(md_file, workout_path)
            count += 1
        print("[Ingest] Completed. Processed files in target directory.")
    else:
        print(
            f"[Ingest Error] Workout subdirectory {workout_path} not found.",
            file=sys.stderr
        )

if __name__ == "__main__":
    run_ingestion()
