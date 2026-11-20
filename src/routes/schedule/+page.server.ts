import { redirect } from '@sveltejs/kit';
import { fetchScheduleBlocks, fetchSignedUpEvents } from '#lib/server/schedule.ts';
import type { PageServerLoad } from './$types';

// Render in the browser so times and day boundaries use the viewer's timezone.
export const ssr = false;

export const load: PageServerLoad = async ({ locals }) => {
	const { user } = await locals.safeGetSession();
	if (!user) redirect(303, '/login');

	const [events, blocks] = await Promise.all([
		fetchSignedUpEvents(locals.supabase, user.id),
		fetchScheduleBlocks(locals.supabase, user.id)
	]);

	return { events, blocks };
};
