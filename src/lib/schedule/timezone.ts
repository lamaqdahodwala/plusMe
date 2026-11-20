const formatters = new Map<string, Intl.DateTimeFormat>();

function formatterFor(timeZone: string): Intl.DateTimeFormat {
	let formatter = formatters.get(timeZone);
	if (!formatter) {
		formatter = new Intl.DateTimeFormat('en-US', {
			timeZone,
			hourCycle: 'h23',
			year: 'numeric',
			month: 'numeric',
			day: 'numeric',
			hour: 'numeric',
			minute: 'numeric',
			second: 'numeric'
		});
		formatters.set(timeZone, formatter);
	}
	return formatter;
}

/** Milliseconds the zone's wall clock is ahead of UTC at the given instant. */
function offsetAt(timeZone: string, timestamp: number): number {
	const parts = formatterFor(timeZone).formatToParts(new Date(timestamp));
	const part = (type: Intl.DateTimeFormatPartTypes) =>
		Number(parts.find((p) => p.type === type)?.value);
	const wallClockAsUtc = Date.UTC(
		part('year'),
		part('month') - 1,
		part('day'),
		part('hour'),
		part('minute'),
		part('second')
	);
	return wallClockAsUtc - Math.floor(timestamp / 1000) * 1000;
}

/**
 * Converts a wall-clock date and time in `timeZone` to the actual instant.
 * e.g. ('2026-11-16', '10:20:00', 'America/New_York') → 2026-11-16T15:20:00Z
 */
export function zonedTimeToUtc(date: string, time: string, timeZone: string): Date {
	const [year, month, day] = date.split('-').map(Number);
	const [hour, minute, second = 0] = time.split(':').map(Number);
	const wallClock = Date.UTC(year, month - 1, day, hour, minute, second);

	// Re-check the offset at the first guess so DST transitions resolve correctly.
	const firstGuess = wallClock - offsetAt(timeZone, wallClock);
	return new Date(wallClock - offsetAt(timeZone, firstGuess));
}
