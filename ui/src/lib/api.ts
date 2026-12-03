export interface WorkoutSet {
  weight: number;
  reps: number;
}

export interface WorkoutExercise {
  exercise_name: string;
  set_number: number;
  weight: number;
  reps: number;
}

export interface WorkoutRecord {
  id: number;
  file_path: string;
  workout_date: string;
  heading: string | null;
  total_volume_kg: number;
  completed: boolean;
  exercises: WorkoutExercise[];
}

export async function fetchWorkouts(): Promise<WorkoutRecord[]> {
  try {
    const res = await fetch("/api/workouts");
    if (!res.ok) throw new Error("Failed to fetch workouts");
    return await res.json();
  } catch (err) {
    console.error(err);
    return [];
  }
}
