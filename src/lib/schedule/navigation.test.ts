import { describe, expect, it } from 'vitest';
import { periodLabel, shiftAnchor, visibleRange } from './navigation';

const thursday = new Date(2026, 10, 19, 15, 30);

describe('visibleRange', () => {
	it('month view covers every day shown in the month grid', () => {
		expect(visibleRange('month', thursday)).toEqual({
			start: new Date(2026, 10, 1),
			end: new Date(2026, 11, 6)
		});
	});

	it('day view covers just that day', () => {
		expect(visibleRange('day', thursday)).toEqual({
			start: new Date(2026, 10, 19),
			end: new Date(2026, 10, 20)
		});
	});

	it('list view covers the next 30 days', () => {
		expect(visibleRange('list', thursday)).toEqual({
			start: new Date(2026, 10, 19),
			end: new Date(2026, 11, 19)
		});
	});
});

describe('shiftAnchor', () => {
	it('moves a month at a time in month view', () => {
		expect(shiftAnchor('month', thursday, 1)).toEqual(new Date(2026, 11, 1));
		expect(shiftAnchor('month', thursday, -1)).toEqual(new Date(2026, 9, 1));
	});

	it('moves a day at a time in day view', () => {
		expect(shiftAnchor('day', thursday, 1)).toEqual(new Date(2026, 10, 20));
	});

	it('moves 30 days at a time in list view', () => {
		expect(shiftAnchor('list', thursday, 1)).toEqual(new Date(2026, 11, 19));
	});
});

describe('periodLabel', () => {
	it('describes the period being shown', () => {
		expect(periodLabel('month', thursday)).toBe('November 2026');
		expect(periodLabel('day', thursday)).toBe('Thursday, November 19, 2026');
		expect(periodLabel('list', thursday)).toBe('Nov 19 – Dec 18, 2026');
	});
});
