from fastapi import APIRouter

from app.database import get_db_connection

router = APIRouter(prefix="/api/workouts", tags=["workouts"])

@router.get("")
def get_workouts():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM workouts ORDER BY workout_date DESC")
    workouts = [dict(row) for row in cursor.fetchall()]

    for w in workouts:
        cursor.execute("SELECT exercise_name, set_number, weight, reps FROM workout_exercises WHERE workout_id = ?", (w["id"],))
        w["exercises"] = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return workouts

@router.get("/progress")
def get_exercise_progress():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Fetch all sets grouped by exercise name and workout date
    cursor.execute("""
        e.exercise_name,
        w.workout_date,
        AVG(e.weight) as avg_weight,
        SUM(e.weight * e.reps) as total_volume
    FROM workout_exercises e
    JOIN workouts w ON e.workout_id = w.id
    GROUP BY e.exercise_name, w.workout_date
    ORDER BY e.exercise_name ASC, w.workout_date ASC
    """)
    rows = cursor.fetchall()
    conn.close()

    # Structure data by exercise name
    exercises_data = {}
    for row in rows:
        ex_name = row["exercise_name"]
        if ex_name not in exercises_data:
            exercises_data[ex_name] = {
                "name": ex_name,
                "dates": [],
                "weights": [],
                "volumes": []
            }
        exercises_data[ex_name]["dates"].append(row["workout_date"])
        exercises_data[ex_name]["weights"].append(row["avg_weight"])
        exercises_data[ex_name]["volumes"].append(row["total_volume"])

    return list(exercises_data.values())

