/** Something that occupies time on a user's schedule. */
export type ScheduleItemKind = 'event' | 'class';

export interface ScheduleItem {
	id: string;
	title: string;
	kind: ScheduleItemKind;
	start: Date;
	end: Date;
	location: string | null;
}

/** A half-open time range: [start, end). */
export interface DateRange {
	start: Date;
	end: Date;
}

/** Row shape of `Event`, as selected through `EventAttendance`. `duration` is in minutes. */
export interface EventRow {
	eid: string;
	name: string;
	address: string | null;
	startTime: string;
	duration: number;
}

/**
 * Row shape of `ScheduleBlocks` (classes and other personal blocks).
 * `days_of_week` uses ISO numbering: 1 = Monday … 7 = Sunday.
 */
export interface ScheduleBlockRow {
    seid: string;
    title: string;
    type: 'one_time' | 'weekly';
    once_start: string | null;
    once_end: string | null;
    days_of_week: number[] | null;
    recur_start_date: string | null;
    recur_end_date: string | null;
    start_time: string | null;
    end_time: string | null;
    timezone: string;
    location: string | null;
}

export type ScheduleView = 'month' | 'day' | 'list';
