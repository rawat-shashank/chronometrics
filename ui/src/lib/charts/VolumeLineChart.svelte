<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { Chart, registerables } from 'chart.js';
  import type { WorkoutRecord } from '../api';

  Chart.register(...registerables);

  interface Props {
    workouts: WorkoutRecord[];
  }

  let { workouts }: Props = $props();
  let canvasRef: HTMLCanvasElement;
  let chartInstance: Chart | null = null;

  // Minimalist minimal chart configurations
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
      }
    },
    scales: {
      x: { grid: { display: false }, ticks: { color: '#71717a' } },
      y: { grid: { color: '#27272a' }, ticks: { color: '#71717a' } }
    }
  };

  function getChartData(data: WorkoutRecord[]) {
    const sorted = [...data].sort((a, b) => a.workout_date.localeCompare(b.workout_date));
    return {
      labels: sorted.map(w => w.workout_date),
      datasets: [{
        data: sorted.map(w => w.total_volume_kg),
        borderColor: '#6366f1',
        backgroundColor: 'rgba(99, 102, 241, 0.1)',
        borderWidth: 2,
        tension: 0.3,
        fill: true,
      }]
    };
  }

  onMount(() => {
    chartInstance = new Chart(canvasRef, {
      type: 'line',
      data: getChartData(workouts),
      options: chartOptions
    });
  });

  onDestroy(() => {
    if (chartInstance) chartInstance.destroy();
  });

  $effect(() => {
    if (chartInstance && workouts) {
      chartInstance.data = getChartData(workouts);
      chartInstance.update();
    }
  });
</script>

<canvas bind:this={canvasRef}></canvas>
