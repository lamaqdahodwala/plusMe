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
	import { invalidateAll } from '$app/navigation';

	let { data } = $props();
	let showImport = $state(false);
	let selectedFile = $state<File | null>(null);
	let isParsing = $state(false);
	let parseError = $state('');
	let parsedSchedule = $state<any>(null);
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

	function handleFileChange(event: Event) {
		const input = event.currentTarget as HTMLInputElement;
		const file = input.files?.[0];

		if (!file) return;

		parseError = '';
		parsedSchedule = null;

		const allowedTypes = [
			'application/pdf',
			'image/png',
			'image/jpeg',
			'image/webp'
		];

		if (!allowedTypes.includes(file.type)) {
			parseError = 'Please select a PDF, PNG, JPG, or WEBP file.';
			selectedFile = null;
			return;
		}

		if (file.size > 15 * 1024 * 1024) {
			parseError = 'Your file must be 15 MB or smaller.';
			selectedFile = null;
			return;
		}

		selectedFile = file;
	}

	async function parseSelectedFile() {
		if (!selectedFile) return;

		isParsing = true;
		parseError = '';
		parsedSchedule = null;

		const formData = new FormData();
		formData.append('file', selectedFile);

		try {
			const response = await fetch('/api/schedule/parse', {
				method: 'POST',
				body: formData
			});

			const result = await response.json();

			if (!response.ok) {
				throw new Error(result.error ?? 'Schedule parsing failed.');
			}

			console.log('PARSED SCHEDULE:', JSON.stringify(result, null, 2));

			parsedSchedule = result;
		} catch (error) {
			parseError =
				error instanceof Error
					? error.message
					: 'Could not parse the schedule.';
		} finally {
			isParsing = false;
		}
	}


let isSavingSchedule = false;
let saveError = '';
let saveSuccess = '';

async function saveParsedSchedule() {
    if (!parsedSchedule?.schedule?.courses?.length) return;

    isSavingSchedule = true;
    saveError = '';
    saveSuccess = '';

	const weekdayMap: Record<string, number> = {
		Monday: 1,
		Tuesday: 2,
		Wednesday: 3,
		Thursday: 4,
		Friday: 5,
		Saturday: 6,
		Sunday: 7
	};

	const semesterStart = '2026-09-01';
	const semesterEnd = '2026-12-10';

    try {
        const timezone =
            Intl.DateTimeFormat().resolvedOptions().timeZone;

        const blocks = parsedSchedule.schedule.courses.flatMap((course) =>
            (course.meetings ?? []).map((meeting) => ({
                title: course.course_name,
                days_of_week: [weekdayMap[meeting.day]],
				recur_start_date: semesterStart,
				recur_end_date: semesterEnd,
                start_time: meeting.start_time,
                end_time: meeting.end_time,
                location: meeting.location ?? course.location ?? null,
                timezone
            }))
        );

        if (blocks.length === 0) {
            throw new Error('No class meetings were found to save.');
        }

        const response = await fetch('/api/schedule/save', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ blocks })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error ?? 'Could not save schedule.');
        }

        saveSuccess = result.inserted > 0
			? `Added ${result.inserted} meetings to your calendar!`
			: 'All meetings were already in your calendar!';

		// Refresh calendar data and close the popup.
		await invalidateAll();
		showImport = false;
		} catch (error) {
			saveError =
				error instanceof Error
					? error.message
					: 'Could not save your schedule.';
		} finally {
			isSavingSchedule = false;
		}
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
		<div class="flex items-center gap-3">
			<button
				type="button"
				class="rounded-full bg-[#8065bd] px-5 py-2 text-sm font-semibold text-white transition hover:bg-[#6e53a8]"
				onclick={() => {
					showImport = true;
					saveError = '';
					saveSuccess = '';
				}}
			>
				+ Import Schedule
			</button>

			<ViewSwitcher {view} onchange={(next) => (view = next)} />
		</div>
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

	{#if showImport}
		<div class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
			<div class="flex max-h-[85vh] w-full max-w-lg flex-col overflow-hidden rounded-2xl bg-white shadow-xl">
				<div class="flex shrink-0 items-center justify-between border-b border-slate-100 p-6">
					<h2 class="text-xl font-bold text-slate-900">
						Import Your Schedule
					</h2>

					<button
						type="button"
						class="text-2xl text-slate-400 hover:text-slate-700"
						onclick={() => (showImport = false)}
						aria-label="Close import dialog"
					>
						&times;
					</button>
				</div>

				<div class="min-h-0 flex-1 overflow-y-auto p-6">

					<p class="mb-5 text-sm text-slate-500">
						Upload your college schedule and +me will extract your classes and meeting times.
						You can review everything before adding it to your calendar.
					</p>

					<label
						for="schedule-file"
						class="flex cursor-pointer flex-col items-center rounded-xl border-2 border-dashed border-slate-300 p-8 text-center transition hover:border-[#8065bd]"
					>
						<span class="mb-2 text-3xl">📄</span>
						<span class="font-semibold text-slate-700">
							Choose your schedule file
						</span>
						<span class="mt-1 text-xs text-slate-400">
							PDF, PNG, JPG, or WEBP · Maximum 15 MB
						</span>
					</label>

					<input
						id="schedule-file"
						type="file"
						accept=".pdf,.png,.jpg,.jpeg,.webp"
						class="hidden"
						onchange={handleFileChange}
					/>

					{#if selectedFile}
						<p class="mt-3 text-sm font-medium text-slate-700">
							Selected: {selectedFile.name}
						</p>
					{/if}

					{#if parseError}
						<p class="mt-3 text-sm text-red-600">{parseError}</p>
					{/if}

					{#if parsedSchedule}
						<div class="mt-6 rounded-xl border border-slate-200 p-4">
							<h3 class="mb-3 font-bold text-slate-900">
								Extracted Schedule
							</h3>

							{#if parsedSchedule.schedule?.courses?.length}
								<div class="space-y-4">
									{#each parsedSchedule.schedule.courses as course}
										<div class="rounded-lg bg-slate-50 p-3">
											<p class="font-semibold text-slate-800">
												{course.course_name}
											</p>

											{#if course.course_code}
												<p class="text-xs text-slate-500">
													{course.course_code}
												</p>
											{/if}

											<div class="mt-2 space-y-2">
												{#each course.meetings ?? [] as meeting}
													<div class="text-sm text-slate-600">
														<p>
															<strong>{meeting.day}</strong>
															· {meeting.start_time} – {meeting.end_time}
														</p>

														{#if meeting.location || course.location}
															<p class="text-xs text-slate-400">
																{meeting.location ?? course.location}
															</p>
														{/if}
													</div>
												{/each}
											</div>
										</div>
									{/each}
								</div>
							{:else}
								<p class="text-sm text-amber-700">
									The parser returned a result, but no complete courses were detected.
								</p>

								<div class="mt-3 space-y-2 text-sm text-slate-600">
									<p>
										<strong>Document type:</strong>
										{JSON.stringify(parsedSchedule.document_type)}
									</p>

									<p>
										<strong>Detected courses:</strong>
										{parsedSchedule.courses?.length ?? 0}
									</p>

									<p>
										<strong>Detected events:</strong>
										{parsedSchedule.events?.length ?? 0}
									</p>

									<p>
										<strong>Schedule courses:</strong>
										{parsedSchedule.schedule?.courses?.length ?? 0}
									</p>

									<p>
										<strong>Notes:</strong>
									</p>

									<p class="mt-3 font-semibold">Raw detected courses:</p>
									<pre class="max-h-40 overflow-y-auto whitespace-pre-wrap rounded-lg bg-slate-100 p-3 text-xs">{JSON.stringify(parsedSchedule.courses ?? [], null, 2)}</pre>

									<p class="mt-3 font-semibold">Incomplete class events:</p>
									<pre class="max-h-60 overflow-y-auto whitespace-pre-wrap rounded-lg bg-slate-100 p-3 text-xs">{JSON.stringify(
										(parsedSchedule.events ?? []).filter(
											(event) => event.event_type === 'class' || event.needs_review
										),
										null,
										2
									)}</pre>

									<pre class="max-h-40 overflow-y-auto whitespace-pre-wrap rounded-lg bg-slate-100 p-3 text-xs">{JSON.stringify(parsedSchedule.notes ?? parsedSchedule.schedule?.notes ?? [], null, 2)}</pre>
								</div>
							{/if}
							<div class="mt-5 border-t border-slate-200 pt-4">
								<button
									type="button"
									onclick={saveParsedSchedule}
									disabled={isSavingSchedule}
									class="w-full rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
								>
									{isSavingSchedule ? 'Adding to Calendar...' : 'Confirm & Add to Calendar'}
								</button>

								{#if saveSuccess}
									<p class="mt-3 text-sm text-green-600">{saveSuccess}</p>
								{/if}

								{#if saveError}
									<p class="mt-3 text-sm text-red-600">{saveError}</p>
								{/if}
							</div>
						</div>
					{/if}

					<div class="mt-6 flex justify-end gap-3">
						<button
							type="button"
							class="rounded-full bg-[#8065bd] px-5 py-2 text-sm font-semibold text-white transition hover:bg-[#6e53a8] disabled:cursor-not-allowed disabled:opacity-50"
							onclick={parseSelectedFile}
							disabled={!selectedFile || isParsing}
						>
							{isParsing ? 'Parsing...' : 'Parse Schedule'}
						</button>
						<button
							type="button"
							class="rounded-full px-5 py-2 text-sm font-semibold text-slate-600 hover:bg-slate-100"
							onclick={() => (showImport = false)}
						>
							Cancel
						</button>
					</div>
				</div>
			</div>
		</div>
	{/if}
</div>
