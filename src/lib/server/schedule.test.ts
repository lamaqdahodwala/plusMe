import { describe, expect, it, vi } from 'vitest';
import type { SupabaseClient } from '@supabase/supabase-js';
import { fetchSignedUpEvents } from './schedule';

/** A stand-in Supabase client whose query resolves to `result`. */
function clientReturning(result: { data: unknown; error: { message: string } | null }) {
	const query = { select: () => query, eq: () => Promise.resolve(result) };
	return { from: () => query } as unknown as SupabaseClient;
}

const hackathon = {
	eid: 'e1',
	name: 'Hackathon',
	address: 'CoRE',
	startTime: '2026-11-20T23:00:00+00:00',
	duration: 60
};

describe('fetchSignedUpEvents', () => {
	it('returns the events from the user’s attendance rows', async () => {
		const supabase = clientReturning({
			data: [{ Event: hackathon }, { Event: null }],
			error: null
		});

		expect(await fetchSignedUpEvents(supabase, 'u1')).toEqual([hackathon]);
	});

	it('returns no events when the query fails', async () => {
		vi.spyOn(console, 'error').mockImplementation(() => {});
		const supabase = clientReturning({ data: null, error: { message: 'permission denied' } });

		expect(await fetchSignedUpEvents(supabase, 'u1')).toEqual([]);
	});
});
