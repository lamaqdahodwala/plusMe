<script lang="ts">
	import { groupByDay } from '#lib/schedule/calendar.ts';
	import { formatDayHeading } from '#lib/schedule/format.ts';
	import type { ScheduleItem } from '#lib/schedule/types.ts';
	import EmptyState from './EmptyState.svelte';
	import ScheduleItemRow from './ScheduleItemRow.svelte';

	let { items }: { items: ScheduleItem[] } = $props();

	const groups = $derived(groupByDay(items));
</script>

{#if groups.length > 0}
	<div class="flex flex-col gap-6">
		{#each groups as group (group.day.getTime())}
			<section>
				<h2 class="mb-2 text-sm font-bold tracking-wide text-[#8065bd] uppercase">
					{formatDayHeading(group.day)}
				</h2>
				<ol class="flex flex-col gap-3">
					{#each group.items as item (item.id)}
						<li><ScheduleItemRow {item} /></li>
					{/each}
				</ol>
			</section>
		{/each}
	</div>
{:else}
	<EmptyState message="Nothing scheduled in this period." />
{/if}
