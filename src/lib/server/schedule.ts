import type { SupabaseClient } from '@supabase/supabase-js';
import type { EventRow, ScheduleBlockRow } from '#lib/schedule/types.ts';

const EVENT_COLUMNS = 'eid, name, address, startTime, duration';
const BLOCK_COLUMNS =
    'seid, title, type, once_start, once_end, days_of_week, recur_start_date, recur_end_date, start_time, end_time, timezone, location';

/** Events the user has signed up for, via the EventAttendance join table. */
export async function fetchSignedUpEvents(
	supabase: SupabaseClient,
	uid: string
): Promise<EventRow[]> {
	const { data, error } = await supabase
		.from('EventAttendance')
		.select(`Event ( ${EVENT_COLUMNS} )`)
		.eq('uid', uid);

	if (error) {
		console.error('Could not load signed-up events:', error.message);
		return [];
	}
	return (data as unknown as { Event: EventRow | null }[])
		.map((row) => row.Event)
		.filter((event): event is EventRow => event !== null);
}

/** The user's classes and other personal schedule blocks. */
export async function fetchScheduleBlocks(
	supabase: SupabaseClient,
	uid: string
): Promise<ScheduleBlockRow[]> {
	const { data, error } = await supabase
		.from('ScheduleBlocks')
		.select(BLOCK_COLUMNS)
		.eq('uid', uid);

	if (error) {
		console.error('Could not load schedule blocks:', error.message);
		return [];
	}
	return data as ScheduleBlockRow[];
}
