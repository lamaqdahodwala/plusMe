<script lang="ts">
	import type { ScheduleItem } from '#lib/schedule/types.ts';
	import { kindStyles } from './kindStyles';

	interface Props {
		day: Date;
		items: ScheduleItem[];
		inMonth: boolean;
		isToday: boolean;
		onselect: () => void;
	}

	let { day, items, inMonth, isToday, onselect }: Props = $props();

	const MAX_VISIBLE = 3;
	const hidden = $derived(items.length - MAX_VISIBLE);
	const label = $derived(
		`${day.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}, ` +
			`${items.length} ${items.length === 1 ? 'item' : 'items'}`
	);
</script>

<button
	type="button"
	onclick={onselect}
	aria-label={label}
	class={[
		'flex min-h-24 min-w-0 flex-col gap-1 border-r border-b border-slate-100 p-1 text-left hover:bg-violet-50 sm:p-1.5',
		!inMonth && 'bg-slate-50 text-slate-400'
	]}
>
	<span
		class={[
			'flex size-6 items-center justify-center rounded-full text-xs font-semibold',
			isToday && 'bg-[#8065bd] text-white'
		]}
	>
		{day.getDate()}
	</span>
	{#each items.slice(0, MAX_VISIBLE) as item (item.id)}
		<span
			class={[
				'block truncate rounded px-1 py-0.5 text-[10px] font-medium sm:text-xs',
				kindStyles[item.kind].badge
			]}
		>
			{item.title}
		</span>
	{/each}
	{#if hidden > 0}
		<span class="text-[10px] text-slate-500 sm:text-xs">+{hidden} more</span>
	{/if}
</button>
