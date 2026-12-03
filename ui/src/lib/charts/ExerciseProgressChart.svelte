<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { Chart, registerables } from 'chart.js';
  import type { WorkoutRecord } from '../api';

  Chart.register(...registerables);

  interface Props {
    workouts: WorkoutRecord[];
  }

  let { workouts, selectedExercise }: { workouts: WorkoutRecord[]; selectedExercise: string } = $props();
  let canvasRef: HTMLCanvasElement;
  let chartInstance: Chart | null = null;

  // Helper to get ISO week string (e.g., "2026-W23") from a date string
  function getISOWeek(dateStr: string): string {
    const d = new Date(dateStr);
    if (isNaN(d.getTime())) return dateStr;
    const target = new Date(d.valueOf());
    const dayNr = (d.getDay() + 6) % 7;
    target.setDate(target.getDate() - dayNr + 3);
    const firstThursday = new Date(target.getFullYear(), 0, 4);
    const firstDayNr = (firstThursday.getDay() + 6) % 7;
    firstThursday.setDate(firstThursday.getDate() - firstDayNr + 3);
    const weekNr = Math.round(((target.getTime() - firstThursday.getTime()) / 86400000 - 3) / 7) + 1;
    return `${target.getFullYear()}-W${String(weekNr).padStart(2, '0')}`;
  }

  // Calculate week-on-week total volume for the selected exercise
  let weeklyVolumeData = $derived.by(() => {
    if (!selectedExercise) return { weeks: [], volumes: [] };

    const weeklyMap: Record<string, number> = {};

    workouts.forEach(w => {
      const weekKey = getISOWeek(w.workout_date);
      w.exercises.forEach(e => {
        if (e.exercise_name === selectedExercise) {
          const setVolume = e.weight * e.reps;
          weeklyMap[weekKey] = (weeklyMap[weekKey] || 0) + setVolume;
        }
      });
    });

    // Sort weeks chronologically
    const sortedWeeks = Object.keys(weeklyMap).sort();
    const volumes = sortedWeeks.map(wk => weeklyMap[wk]);

    return { weeks: sortedWeeks, volumes };
  });

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: '#27272a',
        titleColor: '#f4f4f5',
        bodyColor: '#a1a1aa',
        borderColor: '#3f3f46',
        borderWidth: 1,
        callbacks: {
          label: (context: any) => ` Weekly Volume: ${context.parsed.y} kg`
        }
      }
    },
    scales: {
      x: { grid: { display: false }, ticks: { color: '#71717a' } },
      y: { grid: { color: '#27272a' }, ticks: { color: '#71717a' } }
    }
  };

  function updateChart() {
    if (!chartInstance) return;
    chartInstance.data.labels = weeklyVolumeData.weeks;
    chartInstance.data.datasets[0].data = weeklyVolumeData.volumes;
    chartInstance.update();
  }

  onMount(() => {
    chartInstance = new Chart(canvasRef, {
      type: 'bar', // Bar charts cleanly illustrate weekly aggregate totals
      data: {
        labels: weeklyVolumeData.weeks,
        datasets: [{
          data: weeklyVolumeData.volumes,
          backgroundColor: 'rgba(59, 130, 246, 0.6)',
          borderColor: '#3b82f6',
          borderWidth: 1,
          borderRadius: 4,
        }]
      },
      options: chartOptions
    });
  });

  onDestroy(() => {
    if (chartInstance) chartInstance.destroy();
  });

  $effect(() => {
    if (selectedExercise || workouts) {
      updateChart();
    }
  });
</script>

<div class="canvas-container">
  <canvas bind:this={canvasRef}></canvas>
</div>

<style>
  .chart-wrapper {
    display: flex;
    flex-direction: column;
    height: 100%;
    width: 100%;
  }

  .controls {
    margin-bottom: 0.75rem;
  }

  .exercise-select {
    background: var(--bg-surface-subtle);
    color: var(--text-main);
    border: 1px solid var(--border-color);
    border-radius: 0.5rem;
    padding: 0.35rem 0.75rem;
    font-size: 0.85rem;
    outline: none;
    cursor: pointer;
  }

  .canvas-container {
    flex: 1;
    position: relative;
    width: 100%;
    min-height: 180px;
  }
</style>
