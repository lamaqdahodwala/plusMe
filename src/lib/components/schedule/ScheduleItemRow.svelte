<script lang="ts">
	import { formatTimeRange } from '#lib/schedule/format.ts';
	import type { ScheduleItem } from '#lib/schedule/types.ts';
	import { kindStyles } from './kindStyles';

	let { item }: { item: ScheduleItem } = $props();

	const style = $derived(kindStyles[item.kind]);
</script>

<article class="flex gap-4 rounded-xl border border-slate-200 bg-white p-4">
	<div class={['w-1 shrink-0 rounded-full', style.accent]}></div>
	<div class="min-w-0 flex-1">
		<div class="flex items-start justify-between gap-2">
			<h3 class="font-semibold text-slate-900">{item.title}</h3>
			<span class={['shrink-0 rounded-full px-2.5 py-0.5 text-xs font-bold', style.badge]}>
				{style.label}
			</span>
		</div>
		<p class="mt-1 text-sm text-slate-600">{formatTimeRange(item.start, item.end)}</p>
		{#if item.location}
			<p class="text-sm text-slate-500">{item.location}</p>
		{/if}
	</div>
</article>
