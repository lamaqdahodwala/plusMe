import { fail, redirect } from '@sveltejs/kit';
import { fetchScheduleBlocks, fetchSignedUpEvents } from '#lib/server/schedule.ts';
import { supabaseAdmin } from '#lib/supabase/client.js';
import type { Actions, PageServerLoad } from './$types';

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

export const actions: Actions = {
	rsvp: async ({ locals, request }) => {
		const { user } = await locals.safeGetSession();
		if (!user) {
			return fail(401, { success: false, message: 'Please log in to RSVP.' });
		}

		const formData = await request.formData();
		const eid = formData.get('eid')?.toString().trim();
		if (!eid) {
			return fail(400, { success: false, message: 'Missing event.' });
		}

		const { error } = await supabaseAdmin.from('EventAttendance').insert({ uid: user.id, eid });

		if (error && error.code !== '23505') {
			console.error('Could not save RSVP:', error.message);
			return fail(500, { success: false, message: 'Could not save your RSVP.' });
		}

		return { success: true, attending: true, eid };
	},

	unrsvp: async ({ locals, request }) => {
		const { user } = await locals.safeGetSession();
		if (!user) {
			return fail(401, { success: false, message: 'Please log in to RSVP.' });
		}

		const formData = await request.formData();
		const eid = formData.get('eid')?.toString().trim();
		if (!eid) {
			return fail(400, { success: false, message: 'Missing event.' });
		}

		const { error } = await supabaseAdmin
			.from('EventAttendance')
			.delete()
			.eq('uid', user.id)
			.eq('eid', eid);

		if (error) {
			console.error('Could not remove RSVP:', error.message);
			return fail(500, { success: false, message: 'Could not update your RSVP.' });
		}

		return { success: true, attending: false, eid };
	}
};
