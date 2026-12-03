<script lang="ts">
  import type { WorkoutRecord } from './api';
  import ChartCard from './ChartCard.svelte';
  import Estimated1RMChart from './charts/Estimated1RMChart.svelte';
  import PeakWeightChart from './charts/PeakWeightChart.svelte';
  import ExerciseProgressChart from './charts/ExerciseProgressChart.svelte';

  interface Props {
    workouts: WorkoutRecord[];
  }

  let { workouts }: Props = $props();
  let selectedExercise = $state<string>('');

  // Extract all unique exercise names and sort them alphabetically
  let availableExercises = $derived.by(() => {
    const set = new Set<string>();
    workouts.forEach(w => w.exercises.forEach(e => set.add(e.exercise_name)));
    return Array.from(set).sort((a, b) => a.localeCompare(b));
  });

  // Auto-select the first exercise when data loads
  $effect(() => {
    if (availableExercises.length > 0 && !selectedExercise) {
      selectedExercise = availableExercises[0];
    }
  });
</script>

<div class="exercise-section-container">
  <!-- Master Control Header for this group of charts -->
  <div class="section-header">
    <h2>Exercise Analysis Focus</h2>
    {#if availableExercises.length > 0}
      <div class="selector-wrapper">
        <label for="exercise-focus">Select Exercise:</label>
        <select id="exercise-focus" bind:value={selectedExercise} class="master-select">
          {#each availableExercises as ex}
            <option value={ex}>{ex}</option>
          {/each}
        </select>
      </div>
    {/if}
  </div>

  <!-- Bento Grid for the Child Charts (None contain dropdowns) -->
  <div class="bento-subgrid">
    <ChartCard title="Estimated 1-Rep Max (1RM): {selectedExercise}" size="s">
      <Estimated1RMChart {workouts} {selectedExercise} />
    </ChartCard>

    <ChartCard title="Peak Working Weight: {selectedExercise}" size="s">
      <PeakWeightChart {workouts} {selectedExercise} />
    </ChartCard>

    <ChartCard title="Week-on-Week Volume Growth: {selectedExercise}" size="s">
      <ExerciseProgressChart {workouts} {selectedExercise} />
    </ChartCard>
  </div>
</div>

<style>
  .exercise-section-container {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
    grid-column: span 3; /* Spans full width of the bento grid */
    background: var(--bg-surface);
    border: 1px solid var(--border-color);
    border-radius: 1.25rem;
    padding: 1.5rem;
  }

  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--border-color);
    padding-bottom: 1rem;
  }

  .section-header h2 {
    font-size: 1.15rem;
    font-weight: 600;
    margin: 0;
    color: var(--text-main);
  }

  .selector-wrapper {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    font-size: 0.875rem;
    color: var(--text-muted);
  }

  .master-select {
    background: var(--bg-surface-subtle);
    color: var(--text-main);
    border: 1px solid var(--border-color);
    border-radius: 0.5rem;
    padding: 0.4rem 0.8rem;
    font-size: 0.875rem;
    font-weight: 500;
    outline: none;
    cursor: pointer;
  }

  .bento-subgrid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1.5rem;
  }

  @media (max-width: 1024px) {
    .bento-subgrid {
      grid-template-columns: repeat(1, minmax(0, 1fr));
    }
    .section-header {
      flex-direction: column;
      align-items: flex-start;
      gap: 0.75rem;
    }
  }
</style>
