import os
from pathlib import Path

# Server configuration
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8080"))
APP_ENV = os.getenv("APP_ENV", "DEV")

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent
LIVE_UI_DIST = Path(os.getenv("LIVE_UI_DIST_PATH", str(BASE_DIR / "dist"))).resolve()

# Database path configuration
DEFAULT_DB_PATH = BASE_DIR / "data" / "lifeos.db"
DB_PATH = os.getenv("DB_PATH", str(DEFAULT_DB_PATH))

# Watch directory configuration for markdown files
DEFAULT_WATCH_DIR = "/lifeos"
DATA_PATH = os.getenv("LIFEOS_DATA_PATH", str(DEFAULT_WATCH_DIR))

DEFAULT_WORKOUT_SUBDIR = os.getenv("WORKOUT_SUBDIR", "10-19_Inbox_&_Journals/12_Journal")

def get_workout_watch_path() -> Path:
    """Returns the full resolved path for workout files by appending the subdirectory."""
    root = Path(DATA_PATH)
    sub = Path(DEFAULT_WORKOUT_SUBDIR)
    if sub.is_absolute():
        return sub
    return root / sub
