<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { Chart, registerables } from 'chart.js';
  import type { WorkoutRecord } from '../api';

  Chart.register(...registerables);
  let { workouts }: { workouts: WorkoutRecord[] } = $props();
  let canvasRef: HTMLCanvasElement;
  let chartInstance: Chart | null = null;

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

  let weeklyData = $derived.by(() => {
    const map: Record<string, number> = {};
    workouts.forEach(w => {
      const wk = getISOWeek(w.workout_date);
      map[wk] = (map[wk] || 0) + w.total_volume_kg;
    });
    const sortedWeeks = Object.keys(map).sort();
    return {
      weeks: sortedWeeks,
      volumes: sortedWeeks.map(wk => Math.round(map[wk]))
    };
  });

  onMount(() => {
    chartInstance = new Chart(canvasRef, {
      type: 'bar',
      data: {
        labels: weeklyData.weeks,
        datasets: [{
          data: weeklyData.volumes,
          backgroundColor: 'rgba(59, 130, 246, 0.6)',
          borderColor: '#3b82f6',
          borderWidth: 1,
          borderRadius: 4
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
    if (chartInstance && weeklyData) {
      chartInstance.data.labels = weeklyData.weeks;
      chartInstance.data.datasets[0].data = weeklyData.volumes;
      chartInstance.update();
    }
  });
</script>

<div class="canvas-container"><canvas bind:this={canvasRef}></canvas></div>

<style>
  .canvas-container { flex: 1; position: relative; width: 100%; height: 100%; min-height: 200px; }
</style>
