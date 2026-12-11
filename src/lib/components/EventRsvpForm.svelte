<script lang="ts">
	import { enhance, type SubmitFunction } from '$app/forms';
	import { untrack } from 'svelte';

	type RsvpSuccess = { success: true; attending: boolean; eid: string };
	type RsvpFailure = { success: false; message: string };

	let { eventId, attending = false }: { eventId: string; attending?: boolean } = $props();

	let rsvped = $state(untrack(() => attending));
	let pending = $state(false);
	let message = $state('');

	const handleEnhance: SubmitFunction<RsvpSuccess, RsvpFailure> = () => {
		pending = true;
		message = '';

		return async ({ result }) => {
			pending = false;

			if (result.type === 'success') {
				const attending = result.data?.attending ?? !rsvped;
				rsvped = attending;
				message = attending ? 'You are going!' : 'Removed from your schedule.';
			} else if (result.type === 'failure') {
				message = result.data?.message ?? 'Could not RSVP.';
			} else if (result.type === 'error') {
				message = 'Could not RSVP.';
			}
		};
	};
</script>

<form
	method="POST"
	action={rsvped ? '/schedule?/unrsvp' : '/schedule?/rsvp'}
	use:enhance={handleEnhance}
	class="rsvp-form"
>
	<input type="hidden" name="eid" value={eventId} />
	<button type="submit" disabled={pending} aria-pressed={rsvped} class={{ going: rsvped }}>
		{pending ? 'Saving…' : rsvped ? 'Going' : '+me'}
	</button>
	{#if message}
		<p class="rsvp-message" role="status">{message}</p>
	{/if}
</form>

<style>
	.rsvp-form {
		display: flex;
		flex-direction: column;
		gap: 8px;
		margin-top: auto;
	}

	.rsvp-form button {
		width: 100%;
		padding: 10px 14px;
		border: none;
		border-radius: 8px;
		background: #6535a8;
		color: white;
		font-size: 0.9rem;
		font-weight: 600;
		cursor: pointer;
		transition:
			background 0.2s,
			opacity 0.2s;
	}

	.rsvp-form button:hover:not(:disabled) {
		background: #52298a;
	}

	.rsvp-form button.going {
		background: #f1eaff;
		color: #6535a8;
	}

	.rsvp-form button.going:hover:not(:disabled) {
		background: #e5d9fb;
	}

	.rsvp-form button:disabled {
		background: #f1eaff;
		color: #6535a8;
		cursor: default;
		opacity: 0.8;
	}

	.rsvp-message {
		margin: 0;
		color: #6535a8;
		font-size: 0.8rem;
		line-height: 1.4;
	}
</style>
