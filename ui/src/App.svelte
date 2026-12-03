<script lang="ts">
  import { onMount } from "svelte";
  import { fetchWorkouts, type WorkoutRecord } from "./lib/api";
  import ChartCard from "./lib/ChartCard.svelte";
  import VolumeLineChart from "./lib/charts/VolumeLineChart.svelte";
  import WeeklyVolumeChart from "./lib/charts/WeeklyVolumeChart.svelte";
  import ThemeSwitcher from "./lib/ThemeSwitcher.svelte";
  import ExerciseDashboardSection from "./lib/ExerciseDashboardSection.svelte";

  let workouts = $state<WorkoutRecord[]>([]);

  onMount(async () => {
    workouts = await fetchWorkouts();
  });
</script>

<main class="dashboard-container">
  <header class="top-bar">
    <h1>LifeOS Dashboard</h1>
    <ThemeSwitcher />
  </header>

  <section class="bento-grid">
    <ChartCard title="Overall Volume Progress (kg)" size="m">
      <VolumeLineChart {workouts} />
    </ChartCard>

    <ChartCard title="Weekly Total Training Volume Consistency" size="s">
      <WeeklyVolumeChart {workouts} />
    </ChartCard>

    <ExerciseDashboardSection {workouts} />
  </section>
</main>
