<script lang="ts">
	import { onMount } from 'svelte';
	import { fetchLeaderboard, type Wallet } from '$lib/api/wallets';
	import LeaderboardTable from '$lib/components/wallets/LeaderboardTable.svelte';

	let wallets: Wallet[] = [];
	let total = 0;
	let loading = true;
	let error = '';
	let sortBy = 'score';
	let offset = 0;
	const LIMIT = 50;

	async function load() {
		loading = true;
		error = '';
		try {
			const data = await fetchLeaderboard({ sort_by: sortBy, limit: LIMIT, offset });
			wallets = data.items;
			total = data.total;
		} catch (err) {
			error = err instanceof Error ? err.message : 'Failed to load';
		} finally {
			loading = false;
		}
	}

	onMount(load);

	function onSort(col: string) {
		sortBy = col;
		offset = 0;
		load();
	}
</script>

<svelte:head><title>Wallet Leaderboard · Polymarket Intelligence</title></svelte:head>

<div class="page">
	<div class="page-header">
		<div>
			<h1>Wallet Leaderboard</h1>
			{#if !loading}<p class="subtitle">{total} scored wallets</p>{/if}
		</div>
		<div class="sort-controls">
			<span class="sort-label">Sort by</span>
			{#each ['score', 'roi_30d', 'win_rate_30d', 'total_volume'] as col}
				<button
					class="sort-btn"
					class:active={sortBy === col}
					on:click={() => onSort(col)}
				>
					{col.replace('_30d', '').replace('_', ' ')}
				</button>
			{/each}
		</div>
	</div>

	{#if loading}
		<div class="loading">Scoring wallets…</div>
	{:else if error}
		<div class="error">{error}</div>
	{:else if wallets.length === 0}
		<div class="panel empty">
			<div class="empty-icon">◉</div>
			<h2>No wallets scored yet</h2>
			<p>The wallet scoring engine runs every 10 minutes after trade data starts accumulating from The Graph.</p>
		</div>
	{:else}
		<div class="panel">
			<LeaderboardTable {wallets} />
		</div>
		<div class="pagination">
			<button disabled={offset === 0} on:click={() => { offset -= LIMIT; load(); }}>← Previous</button>
			<span>{Math.min(offset + 1, total)}–{Math.min(offset + LIMIT, total)} of {total}</span>
			<button disabled={offset + LIMIT >= total} on:click={() => { offset += LIMIT; load(); }}>Next →</button>
		</div>
	{/if}
</div>

<style>
	.page { display: flex; flex-direction: column; gap: 20px; }
	.page-header { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
	h1 { font-size: 24px; font-weight: 700; margin: 0 0 4px; }
	.subtitle { font-size: 13px; color: var(--text-secondary); margin: 0; }
	.sort-controls { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
	.sort-label { font-size: 12px; color: var(--text-dim); }
	.sort-btn {
		background: var(--bg-elevated);
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		color: var(--text-secondary);
		font-size: 12px;
		padding: 5px 10px;
		text-transform: capitalize;
		transition: all 0.12s;
	}
	.sort-btn.active {
		background: var(--accent-dim);
		border-color: var(--accent);
		color: var(--accent);
	}
	.panel {
		background: var(--bg-surface);
		border: 1px solid var(--border);
		border-radius: var(--radius);
		overflow: hidden;
	}
	.empty {
		padding: 60px 40px;
		text-align: center;
	}
	.empty-icon { font-size: 40px; margin-bottom: 16px; color: var(--text-dim); }
	h2 { font-size: 18px; font-weight: 600; margin: 0 0 10px; }
	p { font-size: 13px; color: var(--text-secondary); line-height: 1.6; margin: 0; }
	.loading, .error {
		text-align: center;
		padding: 60px;
		color: var(--text-secondary);
	}
	.error { color: var(--red); }
	.pagination {
		display: flex;
		align-items: center;
		justify-content: center;
		gap: 16px;
		font-size: 13px;
		color: var(--text-secondary);
	}
	.pagination button {
		background: var(--bg-elevated);
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		color: var(--text-secondary);
		font-size: 13px;
		padding: 6px 12px;
	}
	.pagination button:hover:not(:disabled) { color: var(--text-primary); }
	.pagination button:disabled { opacity: 0.4; cursor: not-allowed; }
</style>
