<script lang="ts">
	import { onMount } from 'svelte';
	import { fetchMarkets } from '$lib/api/markets';
	import { marketList, totalMarkets } from '$lib/stores/markets';
	import AnomalyFeed from '$lib/components/anomalies/AnomalyFeed.svelte';
	import MarketTable from '$lib/components/markets/MarketTable.svelte';

	let loading = true;
	let error = '';

	onMount(async () => {
		try {
			const data = await fetchMarkets({ status: 'active', limit: 50 });
			marketList.set(data.items);
			totalMarkets.set(data.total);
		} catch (err) {
			error = err instanceof Error ? err.message : 'Failed to load markets';
		} finally {
			loading = false;
		}
	});
</script>

<svelte:head><title>Dashboard · Polymarket Intelligence</title></svelte:head>

<div class="dashboard">
	<div class="page-header">
		<h1>Dashboard</h1>
		<p class="subtitle">Real-time prediction market intelligence</p>
	</div>

	<div class="grid-top">
		<div class="panel anomaly-panel">
			<AnomalyFeed />
		</div>
		<div class="panel signals-panel">
			<div class="panel-header">
				<h2>Active Signals</h2>
			</div>
			<div class="empty-state">
				Quant strategies active — signals appear here
			</div>
		</div>
	</div>

	<div class="panel markets-panel">
		<div class="panel-header">
			<h2>Market Watchlist</h2>
			{#if !loading}<span class="count">{$totalMarkets} total</span>{/if}
			<a href="/markets" class="view-all">View all →</a>
		</div>

		{#if loading}
			<div class="loading">Loading markets…</div>
		{:else if error}
			<div class="error">{error}</div>
		{:else}
			<MarketTable markets={$marketList} />
		{/if}
	</div>
</div>

<style>
	.dashboard {
		display: flex;
		flex-direction: column;
		gap: 20px;
	}
	.page-header { margin-bottom: 4px; }
	h1 {
		font-size: 24px;
		font-weight: 700;
		margin: 0 0 4px;
	}
	.subtitle {
		font-size: 13px;
		color: var(--text-secondary);
		margin: 0;
	}
	.grid-top {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 20px;
	}
	.panel {
		background: var(--bg-surface);
		border: 1px solid var(--border);
		border-radius: var(--radius);
	}
	.anomaly-panel { overflow: hidden; }
	.signals-panel { padding: 16px; }
	.markets-panel { padding: 16px; }

	.panel-header {
		display: flex;
		align-items: center;
		gap: 8px;
		margin-bottom: 16px;
	}
	h2 {
		font-size: 13px;
		font-weight: 600;
		text-transform: uppercase;
		letter-spacing: 0.08em;
		color: var(--text-secondary);
		margin: 0;
	}
	.count {
		background: var(--bg-elevated);
		color: var(--text-dim);
		font-size: 11px;
		padding: 1px 6px;
		border-radius: 100px;
	}
	.view-all {
		margin-left: auto;
		font-size: 12px;
		color: var(--accent);
	}
	.empty-state {
		color: var(--text-dim);
		font-size: 13px;
		text-align: center;
		padding: 40px 0;
	}
	.loading, .error {
		text-align: center;
		padding: 40px;
		color: var(--text-secondary);
		font-size: 13px;
	}
	.error { color: var(--red); }
</style>
