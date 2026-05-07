<script lang="ts">
	import { settings } from '$lib/stores/settings';
	import { apiFetch } from '$lib/api/client';

	let polygonKey = '';
	let clobApiKey = '';
	let clobSecret = '';
	let clobPassphrase = '';
	let saving = false;
	let savedMsg = '';

	async function saveCredentials() {
		saving = true;
		savedMsg = '';
		try {
			await apiFetch('/settings/credentials', {
				method: 'PUT',
				body: JSON.stringify({
					polygon_private_key: polygonKey || undefined,
					clob_api_key: clobApiKey || undefined,
					clob_secret: clobSecret || undefined,
					clob_passphrase: clobPassphrase || undefined,
				}),
			});
			savedMsg = 'Credentials saved securely.';
			polygonKey = clobApiKey = clobSecret = clobPassphrase = '';
		} catch (err) {
			savedMsg = err instanceof Error ? err.message : 'Save failed';
		} finally {
			saving = false;
		}
	}
</script>

<svelte:head><title>Settings · Polymarket Intelligence</title></svelte:head>

<div class="page">
	<h1>Settings</h1>

	<section class="section">
		<h2>Trading Configuration</h2>
		<div class="config-row">
			<div class="config-item">
				<label for="max-size">Max position size (USDC)</label>
				<input id="max-size" type="number" min="1" bind:value={$settings.maxPositionSize} />
			</div>
			<div class="config-item">
				<label for="slippage">Slippage guard (%)</label>
				<input id="slippage" type="number" min="0" max="10" step="0.1" bind:value={$settings.slippageGuardPct} />
			</div>
		</div>
	</section>

	<section class="section">
		<h2>Polymarket Credentials</h2>
		<p class="desc">Credentials are encrypted with AES-256 (Fernet) before storage. They are never returned by the API.</p>
		<div class="cred-grid">
			<label>
				Polygon Private Key
				<input type="password" bind:value={polygonKey} placeholder="0x…" autocomplete="off" />
			</label>
			<label>
				CLOB API Key
				<input type="password" bind:value={clobApiKey} placeholder="Enter key…" autocomplete="off" />
			</label>
			<label>
				CLOB Secret
				<input type="password" bind:value={clobSecret} placeholder="Enter secret…" autocomplete="off" />
			</label>
			<label>
				CLOB Passphrase
				<input type="password" bind:value={clobPassphrase} placeholder="Enter passphrase…" autocomplete="off" />
			</label>
		</div>
		{#if savedMsg}
			<div class="save-msg">{savedMsg}</div>
		{/if}
		<button class="save-btn" on:click={saveCredentials} disabled={saving}>
			{saving ? 'Saving…' : 'Save credentials'}
		</button>
	</section>
</div>

<style>
	.page { display: flex; flex-direction: column; gap: 28px; max-width: 700px; }
	h1 { font-size: 24px; font-weight: 700; margin: 0; }
	.section {
		background: var(--bg-surface);
		border: 1px solid var(--border);
		border-radius: var(--radius);
		padding: 24px;
	}
	h2 { font-size: 15px; font-weight: 600; margin: 0 0 18px; }
	.config-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
	.config-item, label {
		display: flex;
		flex-direction: column;
		gap: 6px;
		font-size: 13px;
		color: var(--text-secondary);
		font-weight: 500;
	}
	input {
		background: var(--bg-elevated);
		border: 1px solid var(--border);
		border-radius: var(--radius-sm);
		color: var(--text-primary);
		font-size: 14px;
		padding: 9px 12px;
		outline: none;
	}
	input:focus { border-color: var(--accent); }
	.desc { font-size: 12px; color: var(--text-dim); margin: -8px 0 16px; line-height: 1.6; }
	.cred-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }
	.save-msg {
		font-size: 13px;
		color: var(--green);
		margin-bottom: 12px;
	}
	.save-btn {
		background: var(--accent);
		border: none;
		border-radius: var(--radius-sm);
		color: white;
		font-size: 13px;
		font-weight: 600;
		padding: 9px 18px;
	}
	.save-btn:hover:not(:disabled) { background: var(--accent-hover); }
	.save-btn:disabled { opacity: 0.6; cursor: not-allowed; }
</style>
