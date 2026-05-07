<script lang="ts">
	import { anomalyFeed } from '$lib/stores/anomalies';
	import { formatDistanceToNow } from 'date-fns';

	const typeLabels: Record<string, string> = {
		VOLUME_SPIKE: 'Volume Spike',
		OB_IMBALANCE: 'Order Book Imbalance',
		PRICE_IMPACT: 'Price Impact Anomaly',
	};

	let filterSeverity = 0;
	$: filtered = $anomalyFeed.filter((a) => a.severity >= (filterSeverity || 1));
</script>

<svelte:head><title>Anomalies · Polymarket Intelligence</title></svelte:head>

<div class="page">
	<div class="page-header">
		<h1>Anomaly Feed</h1>
		<div class="filters">
			<select bind:value={filterSeverity}>
				<option value={0}>All severities</option>
				<option value={3}>Severity ≥ 3</option>
				<option value={4}>Severity ≥ 4</option>
				<option value={5}>Severity 5 only</option>
			</select>
		</div>
	</div>

	<div class="panel">
		{#if filtered.length === 0}
			<div class="empty">No anomalies detected yet. Monitoring all markets…</div>
		{:else}
			<table>
				<thead>
					<tr>
						<th>Type</th>
						<th>Severity</th>
						<th>Z-score</th>
						<th>Market</th>
						<th>Time</th>
					</tr>
				</thead>
				<tbody>
					{#each filtered as event (event.id)}
						<tr class="severity-{event.severity}">
							<td class="type-cell">{typeLabels[event.anomaly_type] ?? event.anomaly_type}</td>
							<td><span class="sev-badge sev-{event.severity}">S{event.severity}</span></td>
							<td class="mono">{event.z_score?.toFixed(2) ?? '—'}</td>
							<td class="mono market">{event.market_id?.slice(0, 14) ?? '—'}</td>
							<td class="time">{formatDistanceToNow(new Date(event.ts), { addSuffix: true })}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		{/if}
	</div>
</div>

<style>
	.page { display: flex; flex-direction: column; gap: 20px; }
	.page-header { display: flex; align-items: center; gap: 16px; }
	h1 { font-size: 24px; font-weight: 700; margin: 0; }
	.filters { margin-left: auto; }
	select {
		background: var(--bg-elevated);
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		color: var(--text-primary);
		font-size: 13px;
		padding: 7px 10px;
		outline: none;
	}
	.panel {
		background: var(--bg-surface);
		border: 1px solid var(--border);
		border-radius: var(--radius);
		overflow: hidden;
	}
	.empty { padding: 60px; text-align: center; color: var(--text-dim); }
	table { width: 100%; border-collapse: collapse; font-size: 13px; }
	thead th {
		text-align: left;
		padding: 10px 14px;
		font-size: 11px;
		font-weight: 600;
		text-transform: uppercase;
		letter-spacing: 0.08em;
		color: var(--text-dim);
		border-bottom: 1px solid var(--border-subtle);
	}
	tbody tr {
		border-bottom: 1px solid var(--border-subtle);
		transition: background 0.1s;
	}
	tbody tr:hover { background: var(--bg-hover); }
	td { padding: 10px 14px; color: var(--text-secondary); }
	.type-cell { color: var(--text-primary); font-weight: 500; }
	.sev-badge {
		font-size: 11px;
		font-weight: 700;
		padding: 2px 6px;
		border-radius: 4px;
		background: var(--bg-elevated);
		color: var(--text-dim);
	}
	.sev-3 { color: var(--severity-3); }
	.sev-4 { color: var(--severity-4); }
	.sev-5 { color: var(--severity-5); background: var(--red-dim); }
	.mono { font-family: var(--font-mono); }
	.market { color: var(--text-dim); font-size: 12px; }
	.time { color: var(--text-dim); font-size: 12px; }
</style>
