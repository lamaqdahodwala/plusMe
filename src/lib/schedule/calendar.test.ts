import { describe, expect, it } from 'vitest';
import { groupByDay, itemsOnDay, monthGrid } from './calendar';
import type { ScheduleItem } from './types';

// Dates are built with the local-time constructor so tests pass in any timezone.
const at = (day: number, hour: number, minutes = 0) => new Date(2026, 10, day, hour, minutes);

const item = (id: string, start: Date, end: Date): ScheduleItem => ({
	id,
	title: id,
	kind: 'event',
	start,
	end,
	location: null
});

describe('monthGrid', () => {
	it('lays out November 2026 as Sunday-first weeks that cover the whole month', () => {
		const weeks = monthGrid(new Date(2026, 10, 19));

		expect(weeks).toHaveLength(5);
		expect(weeks.every((week) => week.length === 7)).toBe(true);
		expect(weeks[0][0]).toEqual(new Date(2026, 10, 1)); // Nov 1, 2026 is a Sunday
		expect(weeks[4][6]).toEqual(new Date(2026, 11, 5)); // trailing days from December
	});
});

describe('itemsOnDay', () => {
	it('returns the items happening that day, earliest first', () => {
		const late = item('late', at(19, 18), at(19, 19));
		const early = item('early', at(19, 9), at(19, 10));
		const tomorrow = item('tomorrow', at(20, 9), at(20, 10));

		expect(itemsOnDay([late, tomorrow, early], new Date(2026, 10, 19))).toEqual([early, late]);
	});

	it('includes an item that runs past midnight on both days', () => {
		const overnight = item('overnight', at(19, 22), at(20, 1));

		expect(itemsOnDay([overnight], new Date(2026, 10, 20))).toEqual([overnight]);
	});
});

describe('groupByDay', () => {
	it('groups items by the day they start, in chronological order', () => {
		const a = item('a', at(21, 9), at(21, 10));
		const b = item('b', at(19, 9), at(19, 10));
		const c = item('c', at(19, 8), at(19, 9));

		expect(groupByDay([a, b, c])).toEqual([
			{ day: new Date(2026, 10, 19), items: [c, b] },
			{ day: new Date(2026, 10, 21), items: [a] }
		]);
	});
});
