import { error, json } from '@sveltejs/kit';
import { parseInstagramEvent, type InstagramEvent } from '#lib/agent.ts';
import { buildEventInsert } from '#lib/instagram/eventInsert.ts';
import { linkEventTags } from '#lib/instagram/eventTags.ts';
import { getRandomEvent } from '#lib/instagram/syntheticPosts.ts';
import type { RequestHandler } from './$types';
import { supabaseAdmin } from '#lib/supabase/client.js';

const ingestRandomEvent: RequestHandler = async ({ locals }) => {
	const { user } = await locals.safeGetSession();
	if (!user) {
		error(401, 'You must be signed in to ingest events.');
	}

	const post = getRandomEvent();

	let parsed: InstagramEvent;
	try {
		parsed = await parseInstagramEvent(post.caption, post.organization);
	} catch (cause) {
		console.error('Instagram event agent failed:', cause);
		return json({ message: 'The event agent could not process the post.' }, { status: 502 });
	}

	if (!parsed.isEvent) {
		return json(
			{ message: 'The selected post does not advertise an event.', post, parsed },
			{ status: 422 }
		);
	}

	const eventInsert = buildEventInsert(parsed, post);
	if (!eventInsert) {
		return json(
			{ message: 'The agent response was missing required event details.', post, parsed },
			{ status: 422 }
		);
	}

	const { data, error: insertError } = await supabaseAdmin
		.from('Event')
		.insert(eventInsert)
		.select('eid, name, description, link, address, startTime, duration')
		.single();

	if (insertError) {
		console.error('Could not insert event:', insertError.message);
		console.error('Event insert payload:', JSON.stringify(eventInsert));
		error(500, 'The event could not be saved.');
	}

	const tagError = await linkEventTags(supabaseAdmin, data.eid, parsed.tags);
	if (tagError) {
		console.error('Could not associate event tags:', tagError);
		await supabaseAdmin.from('EventTag').delete().eq('eid', data.eid);
		await supabaseAdmin.from('Event').delete().eq('eid', data.eid);
		error(500, 'The event tags could not be saved.');
	}

	return json(
		{
			event: data,
			tags: parsed.tags,
			post: { organization: post.organization, link: post.link }
		},
		{ status: 201 }
	);
};

export const POST = ingestRandomEvent;
