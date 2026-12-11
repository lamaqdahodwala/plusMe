import { redirect } from '@sveltejs/kit';

/** @type {import('./$types').PageServerLoad} */
export async function load({ locals }) {
	const { user } = await locals.safeGetSession();

	if (!user) {
		redirect(303, '/login');
	}

	const { data: events, error } = await locals.supabase
		.from('Event')
		.select(
			`
        eid,
        name,
        description,
        address,
        startTime,
        duration,
        link,
        EventTag (
            Tag (
                name
            )
        )
    `
		)
		.order('startTime', { ascending: true });

	if (error) {
		console.error('Error fetching events:', error.message);
	}

	const { data: attendance, error: attendanceError } = await locals.supabase
		.from('EventAttendance')
		.select('eid')
		.eq('uid', user.id);

	if (attendanceError) {
		console.error('Could not load RSVPs:', attendanceError.message);
	}

	return {
		events: events ?? [],
		attendingEids: (attendance ?? []).map((row) => row.eid)
	};
}
