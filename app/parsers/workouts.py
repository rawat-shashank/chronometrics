import re
from pathlib import Path

import frontmatter

from app.database import get_db_connection


def parse_workout_section(content):
    """Parses the markdown ## Workout section to extract heading, exercises, weights, and reps."""
    exercises = []
    heading = None

    if "## Workout" not in content:
        return heading, exercises

    parts = content.split("## Workout")
    if len(parts) < 2:
        return heading, exercises

    workout_block = parts[1]

    # Stop at the next markdown heading if one exists
    next_heading_match = re.search(r'\n#+\s', workout_block)
    if next_heading_match:
        workout_block = workout_block[:next_heading_match.start()]

    lines = workout_block.splitlines()

    ex_pattern = re.compile(r'^\s*-\s*\[[ x]\]\s*(.*?)\s*\(Reps:\s*(.*?)\)\s*$', re.IGNORECASE)
    set_item_pattern = re.compile(r'([\d\.]+)\s*x\s*(\d+)', re.IGNORECASE)

    for line in lines:
        line_str = line.strip()
        if not line_str or line_str.startswith("##"):
            continue

        match = ex_pattern.match(line_str)
        if match:
            ex_name = match.group(1).strip()
            sets_raw = match.group(2).strip()

            sets = []
            set_parts = re.split(r'\\+', sets_raw)
            for sp in set_parts:
                s_match = set_item_pattern.search(sp)
                if s_match:
                    weight = float(s_match.group(1))
                    reps = int(s_match.group(2))
                    sets.append({"weight": weight, "reps": reps})

            if sets:
                exercises.append({
                    "name": ex_name,
                    "sets": sets
                })
        else:
            if heading is None:
                cleaned_heading = re.sub(r'^\s*-\s*', '', line_str).strip()
                if cleaned_heading:
                    heading = cleaned_heading

    return heading, exercises

def process_workout_file(md_file_path, watch_dir):
    md_file = Path(md_file_path)
    if md_file.name.startswith(".") or ".syncthing" in md_file.name:
        return

    try:
        post = frontmatter.load(md_file)
        metadata = post.metadata

        if "workout" in metadata or "## Workout" in post.content:
            date_str = str(metadata.get("date", md_file.stem))
            workout_meta = metadata.get("workout", {})

            heading, exercises = parse_workout_section(post.content)

            total_volume = workout_meta.get("volume_kg", sum(
                s["weight"] * s["reps"] for ex in exercises for s in ex["sets"]
            ))
            completed = workout_meta.get("completed", bool(exercises))
            rel_path = str(md_file.relative_to(watch_dir))

            conn = get_db_connection()
            cursor = conn.cursor()

            # 1. Update File Registry
            cursor.execute("""
                INSERT INTO file_registry (file_path, dataset_type, last_modified)
                VALUES (?, 'workouts', CURRENT_TIMESTAMP)
                ON CONFLICT(file_path) DO UPDATE SET last_modified = CURRENT_TIMESTAMP
            """, (rel_path,))

            # 2. Upsert Workout Header Record
            # Clean up existing entry for this file if present to replace sets cleanly
            cursor.execute("SELECT id FROM workouts WHERE file_path = ?", (rel_path,))
            existing = cursor.fetchone()

            if existing:
                workout_id = existing["id"]
                cursor.execute("""
                    UPDATE workouts
                    SET workout_date = ?, heading = ?, total_volume_kg = ?, completed = ?
                    WHERE id = ?
                """, (date_str, heading, round(total_volume, 2), completed, workout_id))
                cursor.execute("DELETE FROM workout_exercises WHERE workout_id = ?", (workout_id,))
            else:
                cursor.execute("""
                    INSERT INTO workouts (file_path, workout_date, heading, total_volume_kg, completed)
                    VALUES (?, ?, ?, ?, ?)
                """, (rel_path, date_str, heading, round(total_volume, 2), completed))
                workout_id = cursor.lastrowid

            # 3. Insert Normalized Sets/Exercises
            for ex in exercises:
                for idx, s in enumerate(ex["sets"], start=1):
                    cursor.execute("""
                        INSERT INTO workout_exercises (workout_id, exercise_name, set_number, weight, reps)
                        VALUES (?, ?, ?, ?, ?)
                    """, (workout_id, ex["name"], idx, s["weight"], s["reps"]))

            conn.commit()
            conn.close()
            print(f"[Parser] Successfully processed workout file: {rel_path}")

    except Exception as e:
        print(f"[Parser Error] Could not process {md_file_path}: {e}")
