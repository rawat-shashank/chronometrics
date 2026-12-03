import os
import sqlite3

from app.config import DB_PATH


def get_db_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. File Registry Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS file_registry (
            file_path TEXT PRIMARY KEY,
            dataset_type TEXT NOT NULL,
            last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 2. Modular Workouts Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS workouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_path TEXT NOT NULL,
            workout_date TEXT NOT NULL,
            heading TEXT,
            total_volume_kg REAL,
            completed BOOLEAN,
            FOREIGN KEY (file_path) REFERENCES file_registry(file_path) ON DELETE CASCADE
        )
    """)

    # 3. Normalized Workout Exercises Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS workout_exercises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            workout_id INTEGER NOT NULL,
            exercise_name TEXT NOT NULL,
            set_number INTEGER NOT NULL,
            weight REAL NOT NULL,
            reps INTEGER NOT NULL,
            FOREIGN KEY (workout_id) REFERENCES workouts(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()
    print(f"Database initialized successfully at: {DB_PATH}")
