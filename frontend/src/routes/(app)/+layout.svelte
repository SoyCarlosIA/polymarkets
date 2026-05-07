<script lang="ts">
	import { browser } from '$app/environment';
	import { goto } from '$app/navigation';
	import { onMount, onDestroy } from 'svelte';
	import { connectWS, disconnectWS } from '$lib/api/ws';
	import { initMarketStore } from '$lib/stores/markets';
	import { initAnomalyStore } from '$lib/stores/anomalies';
	import { initHILStore } from '$lib/stores/hil_queue';
	import Sidebar from '$lib/components/layout/Sidebar.svelte';
	import Header from '$lib/components/layout/Header.svelte';
	import HILDrawer from '$lib/components/hil/HILDrawer.svelte';
	import '../../app.css';

	let cleanups: Array<() => void> = [];

	onMount(() => {
		if (!browser) return;
		const token = localStorage.getItem('access_token');
		if (!token) {
			goto('/login');
			return;
		}

		connectWS(token);

		cleanups.push(initMarketStore());
		cleanups.push(initAnomalyStore());
		cleanups.push(initHILStore());
	});

	onDestroy(() => {
		disconnectWS();
		cleanups.forEach((fn) => fn());
	});
</script>

<div class="app-shell">
	<Sidebar />
	<div class="main-area">
		<Header />
		<main class="content">
			<slot />
		</main>
	</div>
</div>

<HILDrawer />

<style>
	.app-shell {
		display: flex;
		min-height: 100vh;
	}
	.main-area {
		flex: 1;
		margin-left: var(--sidebar-width);
		display: flex;
		flex-direction: column;
		min-height: 100vh;
	}
	.content {
		flex: 1;
		padding: 24px;
		max-width: 1400px;
	}
</style>
