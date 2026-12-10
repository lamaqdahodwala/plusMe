import { describe, expect, it } from 'vitest';
import { POST } from './+server.ts';
import { supabaseAdmin } from '#lib/supabase/client.js';

describe.skipIf(!process.env.RUN_LIVE_API_TEST)('createInstaEvents route (live)', () => {
	it('runs the agent and inserts the generated event', async () => {
		const locals = {
			safeGetSession: async () => ({
				session: null,
				user: { id: '00000000-0000-0000-0000-000000000000' }
			})
		};

		let eid: string | undefined;

		try {
			const probe = await supabaseAdmin.from('Event').select('eid').limit(1);
			console.log('Probe:', JSON.stringify(probe.error ?? { ok: true }, null, 2));

			const response = await POST({ locals } as unknown as Parameters<typeof POST>[0]);
			const body = await response.json();

			console.log('Route status:', response.status);
			console.log('Route body:', JSON.stringify(body, null, 2));

			expect(response.status).toBe(201);
			expect(body.event?.eid).toBeTruthy();
			eid = body.event.eid;

			const { data: saved } = await supabaseAdmin
				.from('Event')
				.select('eid, name, description, link, address, startTime, duration')
				.eq('eid', eid)
				.single();

			console.log('Saved row:', JSON.stringify(saved, null, 2));
			expect(saved?.name).toBe(body.event.name);

			expect(Array.isArray(body.tags)).toBe(true);
			expect(new Set(body.tags).size).toBe(body.tags.length);

			const { data: links, error: linkError } = await supabaseAdmin
				.from('EventTag')
				.select('tid')
				.eq('eid', eid);

			expect(linkError).toBeNull();
			expect(links?.length).toBe(body.tags.length);

			const tids = (links ?? []).map((link: { tid: string }) => link.tid);
			let linkedNames: string[] = [];

			if (tids.length > 0) {
				const { data: linkedTags } = await supabaseAdmin.from('Tag').select('name').in('tid', tids);

				console.log('Linked tags:', JSON.stringify(linkedTags, null, 2));
				linkedNames = (linkedTags ?? []).map((tag: { name: string }) => tag.name).sort();
			}

			expect(linkedNames).toEqual([...body.tags].sort());
		} finally {
			if (eid && !process.env.KEEP_LIVE_API_TEST_ROW) {
				await supabaseAdmin.from('EventTag').delete().eq('eid', eid);
				await supabaseAdmin.from('Event').delete().eq('eid', eid);
			}
		}
	}, 120_000);
});
