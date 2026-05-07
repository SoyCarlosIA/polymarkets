<script lang="ts">
	import { page } from '$app/stores';
	import { onMount } from 'svelte';
	import { fetchWallet, followWallet, unfollowWallet, type Wallet } from '$lib/api/wallets';

	let wallet: Wallet | null = null;
	let loading = true;
	let error = '';
	let following = false;

	$: address = $page.params.address as string;

	onMount(async () => {
		try {
			wallet = await fetchWallet(address);
		} catch (err) {
			error = err instanceof Error ? err.message : 'Wallet not found';
		} finally {
			loading = false;
		}
	});

	async function toggleFollow() {
		if (!wallet) return;
		following = true;
		try {
			if (wallet.is_followed) {
				await unfollowWallet(address);
				wallet.is_followed = false;
			} else {
				await followWallet(address);
				wallet.is_followed = true;
			}
		} finally {
			following = false;
		}
	}

	function fmtPct(v: number | null): string {
		if (v === null) return '—';
		const sign = v >= 0 ? '+' : '';
		return `${sign}${(v * 100).toFixed(1)}%`;
	}
	function fmtVol(v: number | null): string {
		if (v === null) return '—';
		if (v >= 1_000_000) return `$${(v / 1_000_000).toFixed(2)}M`;
		if (v >= 1_000) return `$${(v / 1_000).toFixed(1)}K`;
		return `$${v.toFixed(2)}`;
	}
</script>

<svelte:head>
	<title>{address.slice(0, 10)}… · Polymarket Intelligence</title>
</svelte:head>

<div class="page">
	<div class="breadcrumb"><a href="/wallets">← Leaderboard</a></div>

	{#if loading}
		<div class="loading">Loading wallet…</div>
	{:else if error}
		<div class="error">{error}</div>
	{:else if wallet}
		<div class="profile-header">
			<div class="avatar">
				{address.slice(2, 4).toUpperCase()}
			</div>
			<div class="profile-meta">
				<h1 class="mono">{address}</h1>
				{#if wallet.scored_at}
					<span class="scored-at">Scored {new Date(wallet.scored_at).toLocaleDateString()}</span>
				{/if}
			</div>
			<button
				class="follow-btn"
				class:following={wallet.is_followed}
				on:click={toggleFollow}
				disabled={following}
			>
				{wallet.is_followed ? '✓ Following' : '+ Follow'}
			</button>
		</div>

		<div class="metrics-grid">
			<div class="metric-card">
				<div class="metric-label">Composite Score</div>
				<div class="metric-value accent">
					{wallet.score !== null ? (wallet.score * 100).toFixed(0) : '—'}
				</div>
				{#if wallet.score !== null}
					<div class="score-bar">
						<div class="score-fill" style="width: {wallet.score * 100}%"></div>
					</div>
				{/if}
			</div>
			<div class="metric-card">
				<div class="metric-label">Win Rate (30d)</div>
				<div class="metric-value" class:positive={wallet.win_rate_30d !== null && wallet.win_rate_30d > 0.5}>
					{wallet.win_rate_30d !== null ? `${(wallet.win_rate_30d * 100).toFixed(0)}%` : '—'}
				</div>
			</div>
			<div class="metric-card">
				<div class="metric-label">ROI (30d)</div>
				<div class="metric-value" class:positive={wallet.roi_30d !== null && wallet.roi_30d > 0} class:negative={wallet.roi_30d !== null && wallet.roi_30d < 0}>
					{fmtPct(wallet.roi_30d)}
				</div>
			</div>
			<div class="metric-card">
				<div class="metric-label">Total Volume</div>
				<div class="metric-value">{fmtVol(wallet.total_volume)}</div>
			</div>
			<div class="metric-card">
				<div class="metric-label">Total Trades</div>
				<div class="metric-value">{wallet.trade_count.toLocaleString()}</div>
			</div>
			<div class="metric-card">
				<div class="metric-label">Kelly Edge</div>
				<div class="metric-value" class:positive={wallet.kelly_edge !== null && wallet.kelly_edge > 0}>
					{wallet.kelly_edge !== null ? fmtPct(wallet.kelly_edge) : '—'}
				</div>
			</div>
		</div>

		<div class="panel">
			<div class="panel-header"><h2>Open Positions</h2></div>
			<div class="empty-state">Position tracking available after Phase 3</div>
		</div>
	{/if}
</div>

<style>
	.page { display: flex; flex-direction: column; gap: 20px; max-width: 900px; }
	.breadcrumb a { font-size: 13px; color: var(--text-secondary); }
	.breadcrumb a:hover { color: var(--accent); }
	.loading, .error { padding: 40px; text-align: center; color: var(--text-secondary); }
	.error { color: var(--red); }

	.profile-header {
		display: flex;
		align-items: center;
		gap: 16px;
	}
	.avatar {
		width: 52px;
		height: 52px;
		border-radius: var(--radius);
		background: var(--accent-dim);
		color: var(--accent);
		font-weight: 700;
		font-size: 18px;
		display: flex;
		align-items: center;
		justify-content: center;
		flex-shrink: 0;
	}
	.profile-meta { flex: 1; min-width: 0; }
	h1 { font-size: 15px; font-weight: 600; margin: 0 0 4px; overflow: hidden; text-overflow: ellipsis; }
	.scored-at { font-size: 12px; color: var(--text-dim); }

	.follow-btn {
		background: var(--bg-elevated);
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		color: var(--text-secondary);
		font-size: 13px;
		font-weight: 600;
		padding: 8px 16px;
		flex-shrink: 0;
		transition: all 0.12s;
	}
	.follow-btn:hover:not(:disabled) { border-color: var(--accent); color: var(--accent); }
	.follow-btn.following { background: var(--accent-dim); border-color: var(--accent); color: var(--accent); }
	.follow-btn:disabled { opacity: 0.5; cursor: not-allowed; }

	.metrics-grid {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 12px;
	}
	.metric-card {
		background: var(--bg-surface);
		border: 1px solid var(--border);
		border-radius: var(--radius);
		padding: 16px;
	}
	.metric-label {
		font-size: 11px;
		font-weight: 600;
		text-transform: uppercase;
		letter-spacing: 0.08em;
		color: var(--text-dim);
		margin-bottom: 8px;
	}
	.metric-value {
		font-size: 22px;
		font-weight: 700;
		color: var(--text-primary);
	}
	.metric-value.accent { color: var(--accent); }
	.positive { color: var(--green) !important; }
	.negative { color: var(--red) !important; }

	.score-bar {
		height: 4px;
		background: var(--bg-elevated);
		border-radius: 2px;
		margin-top: 8px;
		overflow: hidden;
	}
	.score-fill {
		height: 100%;
		background: var(--accent);
		border-radius: 2px;
	}

	.panel {
		background: var(--bg-surface);
		border: 1px solid var(--border);
		border-radius: var(--radius);
		padding: 16px;
	}
	.panel-header { margin-bottom: 12px; }
	h2 { font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.08em; color: var(--text-secondary); margin: 0; }
	.empty-state { color: var(--text-dim); font-size: 13px; text-align: center; padding: 24px 0; }
</style>
