<script lang="ts">
	import { goto } from '$app/navigation';
	import { login } from '$lib/api/auth';

	let email = '';
	let password = '';
	let error = '';
	let loading = false;

	async function handleSubmit(e: SubmitEvent) {
		e.preventDefault();
		loading = true;
		error = '';
		try {
			await login(email, password);
			goto('/');
		} catch (err) {
			error = err instanceof Error ? err.message : 'Login failed';
		} finally {
			loading = false;
		}
	}
</script>

<svelte:head><title>Login · Polymarket Intelligence</title></svelte:head>

<div class="auth-page">
	<div class="auth-card">
		<div class="brand">
			<svg width="28" height="28" viewBox="0 0 28 28" fill="none">
				<circle cx="14" cy="14" r="14" fill="var(--accent)"/>
				<path d="M8 14.5L12.5 19L20 10" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
			</svg>
			<span>Polymarket Intelligence</span>
		</div>
		<h1>Sign in</h1>
		<form on:submit={handleSubmit}>
			<label>
				Email
				<input type="email" bind:value={email} required autocomplete="email" placeholder="you@example.com" />
			</label>
			<label>
				Password
				<input type="password" bind:value={password} required autocomplete="current-password" placeholder="••••••••" />
			</label>
			{#if error}
				<div class="error">{error}</div>
			{/if}
			<button type="submit" disabled={loading}>
				{loading ? 'Signing in…' : 'Sign in'}
			</button>
		</form>
		<p class="footer-link">No account? <a href="/register">Create one</a></p>
	</div>
</div>

<style>
	.auth-page {
		min-height: 100vh;
		display: flex;
		align-items: center;
		justify-content: center;
		background: var(--bg-primary);
	}
	.auth-card {
		width: 360px;
		background: var(--bg-surface);
		border: 1px solid var(--border);
		border-radius: var(--radius-lg);
		padding: 36px 32px;
	}
	.brand {
		display: flex;
		align-items: center;
		gap: 10px;
		font-weight: 600;
		font-size: 15px;
		margin-bottom: 28px;
		color: var(--text-primary);
	}
	h1 {
		font-size: 22px;
		font-weight: 700;
		margin: 0 0 24px;
	}
	form {
		display: flex;
		flex-direction: column;
		gap: 16px;
	}
	label {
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
		padding: 10px 12px;
		outline: none;
		transition: border-color 0.15s;
	}
	input:focus {
		border-color: var(--accent);
	}
	.error {
		background: var(--red-dim);
		border: 1px solid var(--red);
		border-radius: var(--radius-sm);
		color: var(--red);
		font-size: 13px;
		padding: 8px 12px;
	}
	button[type="submit"] {
		background: var(--accent);
		border: none;
		border-radius: var(--radius-sm);
		color: white;
		font-size: 14px;
		font-weight: 600;
		padding: 11px;
		margin-top: 4px;
		transition: background 0.15s;
	}
	button[type="submit"]:hover:not(:disabled) {
		background: var(--accent-hover);
	}
	button:disabled {
		opacity: 0.6;
		cursor: not-allowed;
	}
	.footer-link {
		text-align: center;
		margin: 20px 0 0;
		font-size: 13px;
		color: var(--text-secondary);
	}
</style>
