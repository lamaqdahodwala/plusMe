import type { DateRange, ScheduleItem } from './types';

/* All helpers here work in the viewer's local time. */

export function startOfDay(date: Date): Date {
	return new Date(date.getFullYear(), date.getMonth(), date.getDate());
}

export function addDays(date: Date, days: number): Date {
	return new Date(date.getFullYear(), date.getMonth(), date.getDate() + days);
}

export function isSameDay(a: Date, b: Date): boolean {
	return startOfDay(a).getTime() === startOfDay(b).getTime();
}

/** True when the item takes up any time inside the range. */
export function overlaps(item: DateRange, range: DateRange): boolean {
	const startsBeforeRangeEnds = item.start < range.end;
	const endsAfterRangeStarts = item.end > range.start || item.start >= range.start;
	return startsBeforeRangeEnds && endsAfterRangeStarts;
}

const byStart = (a: ScheduleItem, b: ScheduleItem) => a.start.getTime() - b.start.getTime();

/** Sunday-first weeks covering every day of the anchor's month. */
export function monthGrid(anchor: Date): Date[][] {
	const firstOfMonth = new Date(anchor.getFullYear(), anchor.getMonth(), 1);
	const lastOfMonth = new Date(anchor.getFullYear(), anchor.getMonth() + 1, 0);
	const gridStart = addDays(firstOfMonth, -firstOfMonth.getDay());
	const gridEnd = addDays(lastOfMonth, 6 - lastOfMonth.getDay());

	const weeks: Date[][] = [];
	for (let day = gridStart; day <= gridEnd; day = addDays(day, 7)) {
		weeks.push(Array.from({ length: 7 }, (_, i) => addDays(day, i)));
	}
	return weeks;
}

export function itemsOnDay(items: ScheduleItem[], day: Date): ScheduleItem[] {
	const start = startOfDay(day);
	const dayRange = { start, end: addDays(start, 1) };
	return items.filter((item) => overlaps(item, dayRange)).sort(byStart);
}

export interface DayGroup {
	day: Date;
	items: ScheduleItem[];
}

/** Groups items under the day they start on, in chronological order. */
export function groupByDay(items: ScheduleItem[]): DayGroup[] {
	const groups = new Map<number, DayGroup>();
	for (const item of [...items].sort(byStart)) {
		const day = startOfDay(item.start);
		const group = groups.get(day.getTime()) ?? { day, items: [] };
		group.items.push(item);
		groups.set(day.getTime(), group);
	}
	return [...groups.values()];
}
