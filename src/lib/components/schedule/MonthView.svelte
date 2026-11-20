<script lang="ts">
	import { isSameDay, itemsOnDay, monthGrid } from '#lib/schedule/calendar.ts';
	import type { ScheduleItem } from '#lib/schedule/types.ts';
	import MonthDayCell from './MonthDayCell.svelte';

	interface Props {
		anchor: Date;
		items: ScheduleItem[];
		onselectday: (day: Date) => void;
	}

	let { anchor, items, onselectday }: Props = $props();

	const WEEKDAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
	const days = $derived(monthGrid(anchor).flat());
	const today = new Date();
</script>

<div class="overflow-hidden rounded-xl border border-slate-200 bg-white">
	<div
		class="grid grid-cols-7 border-b border-slate-200 bg-slate-50 text-center text-xs font-semibold text-slate-500 uppercase"
	>
		{#each WEEKDAYS as weekday (weekday)}
			<div class="py-2">{weekday}</div>
		{/each}
	</div>
	<div class="grid grid-cols-7">
		{#each days as day (day.getTime())}
			<MonthDayCell
				{day}
				items={itemsOnDay(items, day)}
				inMonth={day.getMonth() === anchor.getMonth()}
				isToday={isSameDay(day, today)}
				onselect={() => onselectday(day)}
			/>
		{/each}
	</div>
</div>
