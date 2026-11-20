<script lang="ts">
	import type { ScheduleView } from '#lib/schedule/types.ts';

	let { view, onchange }: { view: ScheduleView; onchange: (view: ScheduleView) => void } = $props();

	const options: { value: ScheduleView; label: string }[] = [
		{ value: 'month', label: 'Calendar' },
		{ value: 'day', label: 'Day' },
		{ value: 'list', label: 'List' }
	];
</script>

<div
	class="inline-flex rounded-full border border-slate-200 bg-white p-1"
	role="group"
	aria-label="Schedule view"
>
	{#each options as option (option.value)}
		<button
			type="button"
			aria-pressed={view === option.value}
			onclick={() => onchange(option.value)}
			class={[
				'rounded-full px-4 py-1.5 text-sm font-semibold transition-colors',
				view === option.value ? 'bg-[#8065bd] text-white' : 'text-slate-600 hover:text-[#8065bd]'
			]}
		>
			{option.label}
		</button>
	{/each}
</div>
