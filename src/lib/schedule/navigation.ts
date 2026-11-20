import { addDays, monthGrid, startOfDay } from './calendar';
import type { DateRange, ScheduleView } from './types';

export const LIST_VIEW_DAYS = 30;

/** The span of time a view shows when centred on `anchor`. */
export function visibleRange(view: ScheduleView, anchor: Date): DateRange {
	if (view === 'month') {
		const weeks = monthGrid(anchor);
		return { start: weeks[0][0], end: addDays(weeks[weeks.length - 1][6], 1) };
	}
	const start = startOfDay(anchor);
	return { start, end: addDays(start, view === 'day' ? 1 : LIST_VIEW_DAYS) };
}

/** Moves the anchor one period forward (1) or back (-1). */
export function shiftAnchor(view: ScheduleView, anchor: Date, direction: 1 | -1): Date {
	if (view === 'month') return new Date(anchor.getFullYear(), anchor.getMonth() + direction, 1);
	return addDays(startOfDay(anchor), direction * (view === 'day' ? 1 : LIST_VIEW_DAYS));
}

export function periodLabel(view: ScheduleView, anchor: Date): string {
	if (view === 'month') {
		return anchor.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
	}
	if (view === 'day') {
		return anchor.toLocaleDateString('en-US', {
			weekday: 'long',
			month: 'long',
			day: 'numeric',
			year: 'numeric'
		});
	}
	const { start, end } = visibleRange(view, anchor);
	const lastDay = addDays(end, -1);
	const sameYear = start.getFullYear() === lastDay.getFullYear();
	const short = (date: Date, withYear: boolean) =>
		date.toLocaleDateString('en-US', {
			month: 'short',
			day: 'numeric',
			...(withYear && { year: 'numeric' })
		});
	return `${short(start, !sameYear)} – ${short(lastDay, true)}`;
}
