<script lang="ts">
	import { invalidateAll } from '$app/navigation';
	import { ingestInstagramEvent } from '#lib/instagram/ingestEvent.ts';

	let status = $state<'idle' | 'loading' | 'success' | 'error'>('idle');
	let message = $state('');

	async function handleClick() {
		status = 'loading';
		message = '';

		try {
			const result = await ingestInstagramEvent();

			if (!result.ok) {
				status = 'error';
				message = result.message;
				return;
			}

			status = 'success';
			message = result.event ? `Created “${result.event.name}”.` : 'Demo event created.';
			await invalidateAll();
		} catch {
			status = 'error';
			message = 'Network error while creating the demo event.';
		}
	}
</script>

<div class="demo-ingest">
	<button type="button" onclick={handleClick} disabled={status === 'loading'}>
		{status === 'loading' ? 'Ingesting event…' : 'Demo: ingest Instagram event'}
	</button>

	<p class={['demo-message', { error: status === 'error' }]} role="status" aria-live="polite">
		{message}
	</p>
</div>

<style>
	.demo-ingest {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 12px;
		margin-bottom: 24px;
		padding: 12px 16px;
		border: 1px dashed #d8cff0;
		border-radius: 10px;
		background: #faf8ff;
	}

	button {
		padding: 10px 16px;
		border: none;
		border-radius: 8px;
		background: #7354bd;
		color: white;
		font-size: 13px;
		font-weight: 600;
		cursor: pointer;
	}

	button:hover:not(:disabled) {
		background: #6344a8;
	}

	button:disabled {
		opacity: 0.6;
		cursor: wait;
	}

	.demo-message {
		margin: 0;
		font-size: 13px;
		color: #555;
	}

	.demo-message.error {
		color: #b3261e;
	}
</style>
