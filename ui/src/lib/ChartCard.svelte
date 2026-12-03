<script lang="ts">
  import type { Snippet } from 'svelte';

  interface Props {
    title: string;
    size?: 's' | 'm' | 'l';
    children?: Snippet;
  }

  let { title, size = 'm', children }: Props = $props();
</script>

<div class="bento-card {size}">
  <div class="card-header">
    <h3>{title}</h3>
  </div>
  <div class="card-body">
    {#if children}
      {@render children()}
    {/if}
  </div>
</div>

<style>
  .bento-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-color);
    border-radius: 1rem;
    padding: 1.25rem;
    display: flex;
    flex-direction: column;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    transition: background-color 0.3s ease, border-color 0.3s ease;
  }

  .bento-card.s {
    grid-column: span 1;
    grid-row: span 1;
    min-height: 220px;
  }
  .bento-card.m {
    grid-column: span 2;
    grid-row: span 1;
    min-height: 320px;
  }
  .bento-card.l {
    grid-column: span 3;
    grid-row: span 2;
    min-height: 450px;
  }

  .card-header h3 {
    margin: 0 0 1rem 0;
    font-size: 1rem;
    font-weight: 500;
    color: var(--text-muted);
    letter-spacing: -0.025em;
  }

  .card-body {
    flex: 1;
    position: relative;
    width: 100%;
    height: 100%;
  }
</style>
