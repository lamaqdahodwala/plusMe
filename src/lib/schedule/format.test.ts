import { describe, expect, it } from 'vitest';
import { formatDayHeading, formatTimeRange } from './format';

describe('formatTimeRange', () => {
	it('shows start and end as clock times with plain spaces', () => {
		expect(formatTimeRange(new Date(2026, 10, 19, 18), new Date(2026, 10, 19, 19, 30))).toBe(
			'6:00 PM – 7:30 PM'
		);
	});
});

describe('formatDayHeading', () => {
	it('names the weekday and date', () => {
		expect(formatDayHeading(new Date(2026, 10, 19))).toBe('Thursday, November 19');
	});
});
