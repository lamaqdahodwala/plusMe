import { overlaps } from './calendar';
import { zonedTimeToUtc } from './timezone';
import type { DateRange, ScheduleBlockRow, ScheduleItem } from './types';

const MS_PER_DAY = 86_400_000;

/** Turns stored schedule blocks (e.g. classes) into the concrete occurrences inside `range`. */
export function expandBlocks(blocks: ScheduleBlockRow[], range: DateRange): ScheduleItem[] {
	return blocks.flatMap((block) =>
		block.type === 'weekly' ? weeklyOccurrences(block, range) : oneTimeOccurrence(block, range)
	);
}

function oneTimeOccurrence(block: ScheduleBlockRow, range: DateRange): ScheduleItem[] {
	if (!block.once_start || !block.once_end) return [];
	const item = toItem(
		block,
		`class:${block.seid}`,
		new Date(block.once_start),
		new Date(block.once_end)
	);
	return overlaps(item, range) ? [item] : [];
}

function weeklyOccurrences(block: ScheduleBlockRow, range: DateRange): ScheduleItem[] {
	const { days_of_week, recur_start_date, recur_end_date, start_time, end_time, timezone } = block;
	if (!days_of_week || !recur_start_date || !recur_end_date || !start_time || !end_time) return [];

	// Pad by a day on each side: the block's timezone may differ from UTC by up to ~14 hours.
	const first = Math.max(Date.parse(recur_start_date), range.start.getTime() - MS_PER_DAY);
	const last = Math.min(Date.parse(recur_end_date), range.end.getTime() + MS_PER_DAY);

	const items: ScheduleItem[] = [];
	for (let day = utcMidnight(first); day <= last; day += MS_PER_DAY) {
		if (!days_of_week.includes(isoWeekday(day))) continue;

		const date = new Date(day).toISOString().slice(0, 10);
		const start = zonedTimeToUtc(date, start_time, timezone);
		const end = zonedTimeToUtc(date, end_time, timezone);
		const item = toItem(block, `class:${block.seid}:${date}`, start, end);
		if (overlaps(item, range)) items.push(item);
	}
	return items;
}

function utcMidnight(timestamp: number): number {
	return timestamp - (timestamp % MS_PER_DAY);
}

/** 1 = Monday … 7 = Sunday */
function isoWeekday(utcDay: number): number {
	return new Date(utcDay).getUTCDay() || 7;
}

function toItem(block: ScheduleBlockRow, id: string, start: Date, end: Date): ScheduleItem {
    return {
        id,
        title: block.title,
        kind: 'class',
        start,
        end,
        location: block.location
    };
}