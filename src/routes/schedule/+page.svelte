<script lang="ts">
	import DayView from '#lib/components/schedule/DayView.svelte';
	import ListView from '#lib/components/schedule/ListView.svelte';
	import MonthView from '#lib/components/schedule/MonthView.svelte';
	import PeriodNav from '#lib/components/schedule/PeriodNav.svelte';
	import ViewSwitcher from '#lib/components/schedule/ViewSwitcher.svelte';
	import { expandBlocks } from '#lib/schedule/blocks.ts';
	import { itemsOnDay, overlaps } from '#lib/schedule/calendar.ts';
	import { eventsToItems } from '#lib/schedule/events.ts';
	import { periodLabel, shiftAnchor, visibleRange } from '#lib/schedule/navigation.ts';
	import type { ScheduleView } from '#lib/schedule/types.ts';

	let { data } = $props();

	let view = $state<ScheduleView>('month');
	let anchor = $state(new Date());

	const range = $derived(visibleRange(view, anchor));
	const items = $derived(
		[...eventsToItems(data.events), ...expandBlocks(data.blocks, range)].filter((item) =>
			overlaps(item, range)
		)
	);

	function openDay(day: Date) {
		anchor = day;
		view = 'day';
	}
</script>

<svelte:head>
	<title>Schedule | +me</title>
</svelte:head>

<div class="mx-auto flex max-w-5xl flex-col gap-6 px-4 py-8 sm:px-6">
	<header class="flex flex-wrap items-end justify-between gap-4">
		<div>
			<p class="text-[11px] font-extrabold tracking-[1.5px] text-[#8065bd]">YOUR WEEK, ORGANIZED</p>
			<h1 class="text-3xl font-bold text-slate-900">My Schedule</h1>
			<p class="text-slate-500">Your classes and the events you've signed up for.</p>
		</div>
		<ViewSwitcher {view} onchange={(next) => (view = next)} />
	</header>

	<PeriodNav
		label={periodLabel(view, anchor)}
		onprev={() => (anchor = shiftAnchor(view, anchor, -1))}
		onnext={() => (anchor = shiftAnchor(view, anchor, 1))}
		ontoday={() => (anchor = new Date())}
	/>

	{#if view === 'month'}
		<MonthView {anchor} {items} onselectday={openDay} />
	{:else if view === 'day'}
		<DayView items={itemsOnDay(items, anchor)} />
	{:else}
		<ListView {items} />
	{/if}
</div>
