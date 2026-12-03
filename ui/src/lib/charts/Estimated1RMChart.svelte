<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { Chart, registerables } from 'chart.js';
  import type { WorkoutRecord } from '../api';

  Chart.register(...registerables);
  let { workouts, selectedExercise }: { workouts: WorkoutRecord[]; selectedExercise: string } = $props();
  let canvasRef: HTMLCanvasElement;
  let chartInstance: Chart | null = null;

  let chartData = $derived.by(() => {
    if (!selectedExercise) return { dates: [], rmValues: [] };
    const sorted = [...workouts].sort((a, b) => a.workout_date.localeCompare(b.workout_date));
    const timeline: { date: string; max1RM: number }[] = [];

    sorted.forEach(w => {
      const match = w.exercises.filter(e => e.exercise_name === selectedExercise);
      if (match.length > 0) {
        let best1RM = 0;
        match.forEach(set => {
          const est = set.reps === 1 ? set.weight : set.weight * (1 + set.reps / 30);
          if (est > best1RM) best1RM = est;
        });
        timeline.push({ date: w.workout_date, max1RM: Math.round(best1RM * 10) / 10 });
      }
    });

    return {
      dates: timeline.map(t => t.date),
      rmValues: timeline.map(t => t.max1RM)
    };
  });

  onMount(() => {
    chartInstance = new Chart(canvasRef, {
      type: 'line',
      data: {
        labels: chartData.dates,
        datasets: [{
          data: chartData.rmValues,
          borderColor: '#8b5cf6',
          backgroundColor: 'rgba(139, 92, 246, 0.1)',
          borderWidth: 2,
          tension: 0.2,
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
      chartInstance.data.datasets[0].data = chartData.rmValues;
      chartInstance.update();
    }
  });
</script>

<div class="canvas-container"><canvas bind:this={canvasRef}></canvas></div>

<style>
  .canvas-container { flex: 1; position: relative; width: 100%; height: 100%; min-height: 200px; }
</style>
