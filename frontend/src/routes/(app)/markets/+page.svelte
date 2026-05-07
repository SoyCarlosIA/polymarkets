<script lang="ts">
	import { onMount } from 'svelte';
	import { fetchMarkets } from '$lib/api/markets';
	import { marketList, totalMarkets } from '$lib/stores/markets';
	import MarketTable from '$lib/components/markets/MarketTable.svelte';

	let loading = true;
	let error = '';
	let search = '';
	let category = '';
	let offset = 0;
	const LIMIT = 50;

	async function load() {
		loading = true;
		try {
			const data = await fetchMarkets({ status: 'active', q: search || undefined, category: category || undefined, limit: LIMIT, offset });
			marketList.set(data.items);
			totalMarkets.set(data.total);
		} catch (err) {
			error = err instanceof Error ? err.message : 'Failed to load';
		} finally {
			loading = false;
		}
	}

	onMount(load);

	function onSearch() { offset = 0; load(); }
</script>

<svelte:head><title>Markets · Polymarket Intelligence</title></svelte:head>

<div class="page">
	<div class="page-header">
		<h1>Markets</h1>
		<div class="filters">
			<input
				type="search"
				bind:value={search}
				placeholder="Search markets…"
				on:input={onSearch}
			/>
			<select bind:value={category} on:change={onSearch}>
				<option value="">All categories</option>
				<option value="crypto">Crypto</option>
				<option value="politics">Politics</option>
				<option value="sports">Sports</option>
			</select>
		</div>
	</div>

	{#if loading}
		<div class="loading">Loading markets…</div>
	{:else if error}
		<div class="error">{error}</div>
	{:else}
		<div class="panel">
			<MarketTable markets={$marketList} />
		</div>
		<div class="pagination">
			<button disabled={offset === 0} on:click={() => { offset -= LIMIT; load(); }}>← Previous</button>
			<span>{offset + 1}–{Math.min(offset + LIMIT, $totalMarkets)} of {$totalMarkets}</span>
			<button disabled={offset + LIMIT >= $totalMarkets} on:click={() => { offset += LIMIT; load(); }}>Next →</button>
		</div>
	{/if}
</div>

<style>
	.page { display: flex; flex-direction: column; gap: 20px; }
	.page-header { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }
	h1 { font-size: 24px; font-weight: 700; margin: 0; }
	.filters { display: flex; gap: 10px; margin-left: auto; }
	input, select {
		background: var(--bg-elevated);
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		color: var(--text-primary);
		font-size: 13px;
		padding: 7px 10px;
		outline: none;
	}
	input { width: 220px; }
	input:focus, select:focus { border-color: var(--accent); }
	.panel {
		background: var(--bg-surface);
		border: 1px solid var(--border);
		border-radius: var(--radius);
		overflow: hidden;
	}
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
