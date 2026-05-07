<svelte:head><title>Signals · Polymarket Intelligence</title></svelte:head>

<div class="page">
	<div class="page-header"><h1>Quant Signals</h1></div>
	<div class="panel">
		<div class="coming-soon">
			<div class="icon">◍</div>
			<h2>Signal Pipeline</h2>
			<p>Coming in Phase 3 — 8 quantitative strategies monitoring all markets.</p>
			<ul class="strategy-list">
				<li>Smart Money Flow</li>
				<li>Wallet Convergence</li>
				<li>Volume Spike</li>
				<li>Order Book Imbalance</li>
				<li>Price Impact Anomaly</li>
				<li>Liquidity Withdrawal</li>
				<li>Price Momentum / Hurst</li>
				<li>Resolution Drift</li>
			</ul>
		</div>
	</div>
</div>

<style>
	.page { display: flex; flex-direction: column; gap: 20px; }
	h1 { font-size: 24px; font-weight: 700; margin: 0; }
	.panel {
		background: var(--bg-surface);
		border: 1px solid var(--border);
		border-radius: var(--radius);
		padding: 60px 40px;
	}
	.coming-soon { text-align: center; max-width: 440px; margin: 0 auto; }
	.icon { font-size: 40px; margin-bottom: 16px; color: var(--text-dim); }
	h2 { font-size: 18px; font-weight: 600; margin: 0 0 12px; }
	p { color: var(--text-secondary); font-size: 13px; line-height: 1.6; margin: 0 0 16px; }
	.strategy-list {
		list-style: none;
		padding: 0;
		margin: 0;
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 8px;
		text-align: left;
	}
	.strategy-list li {
		background: var(--bg-elevated);
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		padding: 8px 12px;
		font-size: 12px;
		color: var(--text-secondary);
	}
</style>
