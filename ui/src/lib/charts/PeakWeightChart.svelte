<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { Chart, registerables } from 'chart.js';
  import type { WorkoutRecord } from '../api';

  Chart.register(...registerables);
  let { workouts, selectedExercise }: { workouts: WorkoutRecord[]; selectedExercise: string } = $props();
  let canvasRef: HTMLCanvasElement;
  let chartInstance: Chart | null = null;

  let chartData = $derived.by(() => {
    if (!selectedExercise) return { dates: [], weights: [] };
    const sorted = [...workouts].sort((a, b) => a.workout_date.localeCompare(b.workout_date));
    const timeline: { date: string; peakWeight: number }[] = [];

    sorted.forEach(w => {
      const match = w.exercises.filter(e => e.exercise_name === selectedExercise);
      if (match.length > 0) {
        const maxW = Math.max(...match.map(m => m.weight));
        timeline.push({ date: w.workout_date, peakWeight: maxW });
      }
    });

    return { dates: timeline.map(t => t.date), weights: timeline.map(t => t.peakWeight) };
  });

  onMount(() => {
    chartInstance = new Chart(canvasRef, {
      type: 'line',
      data: {
        labels: chartData.dates,
        datasets: [{
          data: chartData.weights,
          borderColor: '#10b981',
          backgroundColor: 'rgba(16, 185, 129, 0.1)',
          borderWidth: 2,
          stepped: true,
          fill: true
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { display: false }, ticks: { color: '#71717a' } },
          y: { grid: { color: '#27272a' }, ticks: { color: '#71717a' } }
        }
      }
    });
  });

  onDestroy(() => chartInstance?.destroy());

  $effect(() => {
    if (chartInstance && chartData) {
      chartInstance.data.labels = chartData.dates;
      chartInstance.data.datasets[0].data = chartData.weights;
      chartInstance.update();
    }
  });
</script>

<div class="canvas-container"><canvas bind:this={canvasRef}></canvas></div>

<style>
  .chart-wrapper { display: flex; flex-direction: column; height: 100%; width: 100%; }
  .exercise-select { background: var(--bg-surface-subtle); color: var(--text-main); border: 1px solid var(--border-color); border-radius: 0.5rem; padding: 0.35rem 0.75rem; font-size: 0.85rem; margin-bottom: 0.75rem; outline: none; cursor: pointer; }
  .canvas-container { flex: 1; position: relative; width: 100%; min-height: 180px; }
</style>
