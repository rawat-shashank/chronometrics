<script lang="ts">
  type Theme = 'light' | 'dark' | 'system';

  let currentTheme = $state<Theme>(
    (localStorage.getItem('theme') as Theme) || 'system'
  );

  function applyTheme(theme: Theme) {
    currentTheme = theme;
    localStorage.setItem('theme', theme);

    const root = document.documentElement;
    root.classList.remove('light', 'dark');

    if (theme === 'system') {
      const systemDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
      root.classList.add(systemDark ? 'dark' : 'light');
    } else {
      root.classList.add(theme);
    }
  }

  // Initialize theme on mount
  import { onMount } from 'svelte';
  onMount(() => {
    applyTheme(currentTheme);

    // Listen for system theme changes if set to 'system'
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => {
      if (currentTheme === 'system') {
        document.documentElement.classList.toggle('dark', e.matches);
        document.documentElement.classList.toggle('light', !e.matches);
      }
    });
  });
</script>

<div class="theme-switcher">
  <button
    class:active={currentTheme === 'light'}
    onclick={() => applyTheme('light')}
    title="Light Mode"
  >
    ☀️
  </button>
  <button
    class:active={currentTheme === 'dark'}
    onclick={() => applyTheme('dark')}
    title="Dark Mode"
  >
    🌙
  </button>
  <button
    class:active={currentTheme === 'system'}
    onclick={() => applyTheme('system')}
    title="System Preference"
  >
    💻
  </button>
</div>

<style>
  .theme-switcher {
    display: flex;
    background: var(--bg-surface-subtle);
    border: 1px solid var(--border-color);
    border-radius: 9999px;
    padding: 0.25rem;
    gap: 0.25rem;
  }

  .theme-switcher button {
    background: transparent;
    border: none;
    border-radius: 9999px;
    padding: 0.35rem 0.65rem;
    cursor: pointer;
    font-size: 0.85rem;
    transition: background 0.2s, color 0.2s;
    opacity: 0.6;
  }

  .theme-switcher button.active {
    background: var(--bg-active);
    opacity: 1;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
  }
</style>
