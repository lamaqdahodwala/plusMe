<script lang="ts">
	import type { ScheduleItem } from '#lib/schedule/types.ts';
	import EmptyState from './EmptyState.svelte';
	import ScheduleItemRow from './ScheduleItemRow.svelte';

	/** The items happening on the selected day, earliest first. */
	let { items }: { items: ScheduleItem[] } = $props();
</script>

{#if items.length > 0}
	<ol class="flex flex-col gap-3">
		{#each items as item (item.id)}
			<li><ScheduleItemRow {item} /></li>
		{/each}
	</ol>
{:else}
	<EmptyState message="Nothing scheduled for this day." />
{/if}
