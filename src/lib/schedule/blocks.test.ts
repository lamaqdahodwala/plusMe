import { describe, expect, it } from 'vitest';
import { expandBlocks } from './blocks';
import type { ScheduleBlockRow } from './types';

const calculus: ScheduleBlockRow = {
	seid: 'b1',
	title: 'Calculus II',
	type: 'weekly',
	once_start: null,
	once_end: null,
	days_of_week: [1, 3], // Monday, Wednesday
	recur_start_date: '2026-09-01',
	recur_end_date: '2026-12-15',
	start_time: '10:20:00',
	end_time: '11:40:00',
	timezone: 'America/New_York',
	location: null
};

const range = (start: string, end: string) => ({ start: new Date(start), end: new Date(end) });

describe('expandBlocks', () => {
	it('creates one class per matching weekday, in the class timezone', () => {
		// Week of Mon Nov 16 – Sun Nov 22, 2026 (Eastern Standard Time, UTC-5)
		const items = expandBlocks([calculus], range('2026-11-16T05:00:00Z', '2026-11-23T05:00:00Z'));

		expect(items.map((i) => [i.start.toISOString(), i.end.toISOString()])).toEqual([
			['2026-11-16T15:20:00.000Z', '2026-11-16T16:40:00.000Z'],
			['2026-11-18T15:20:00.000Z', '2026-11-18T16:40:00.000Z']
		]);
		expect(items[0]).toMatchObject({ title: 'Calculus II', kind: 'class' });
	});

	it('follows daylight saving time so class keeps its wall-clock time', () => {
		// Mon Sep 14, 2026 is in Eastern Daylight Time (UTC-4)
		const items = expandBlocks([calculus], range('2026-09-14T04:00:00Z', '2026-09-15T04:00:00Z'));

		expect(items.map((i) => i.start.toISOString())).toEqual(['2026-09-14T14:20:00.000Z']);
	});

	it('does not create classes outside the semester dates', () => {
		const items = expandBlocks([calculus], range('2026-12-16T00:00:00Z', '2026-12-31T00:00:00Z'));

		expect(items).toEqual([]);
	});

	it('gives each occurrence a distinct id', () => {
		const items = expandBlocks([calculus], range('2026-11-01T00:00:00Z', '2026-12-01T00:00:00Z'));

		expect(new Set(items.map((i) => i.id)).size).toBe(items.length);
	});

	it('includes a one-time block only when it falls inside the range', () => {
		const exam: ScheduleBlockRow = {
			...calculus,
			seid: 'b2',
			title: 'Midterm',
			type: 'one_time',
			once_start: '2026-11-19T18:00:00+00:00',
			once_end: '2026-11-19T20:00:00+00:00'
		};

		expect(expandBlocks([exam], range('2026-11-19T00:00:00Z', '2026-11-20T00:00:00Z'))).toEqual([
			{
				id: 'class:b2',
				title: 'Midterm',
				kind: 'class',
				start: new Date('2026-11-19T18:00:00Z'),
				end: new Date('2026-11-19T20:00:00Z'),
				location: null
			}
		]);
		expect(expandBlocks([exam], range('2026-11-20T00:00:00Z', '2026-11-21T00:00:00Z'))).toEqual([]);
	});
});
