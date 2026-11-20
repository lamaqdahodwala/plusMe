import type { EventRow, ScheduleItem } from './types';

const MS_PER_MINUTE = 60_000;

export function eventsToItems(rows: EventRow[]): ScheduleItem[] {
	return rows.map((row) => {
		const start = new Date(row.startTime);
		return {
			id: `event:${row.eid}`,
			title: row.name,
			kind: 'event',
			start,
			end: new Date(start.getTime() + row.duration * MS_PER_MINUTE),
			location: row.address
		};
	});
}
