import type { RequestEvent } from './$types';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const { insert, remove } = vi.hoisted(() => ({ insert: vi.fn(), remove: vi.fn() }));

vi.mock('#lib/supabase/client.js', () => ({
	supabaseAdmin: {
		from: () => ({
			insert,
			delete: () => ({
				eq: () => ({
					eq: remove
				})
			})
		})
	}
}));

const { actions } = await import('./+page.server');

function formRequest({
	user = { id: 'user-1' } as { id: string } | null,
	eid = 'event-1' as string | null
}: {
	user?: { id: string } | null;
	eid?: string | null;
} = {}) {
	const formData = new FormData();
	if (eid !== null) formData.set('eid', eid);

	return {
		locals: {
			safeGetSession: async () => ({ user }),
			supabase: {}
		},
		request: new Request('http://localhost/schedule', {
			method: 'POST',
			body: formData
		})
	} as unknown as RequestEvent;
}

afterEach(() => {
	vi.restoreAllMocks();
});

describe('rsvp action', () => {
	beforeEach(() => {
		insert.mockReset();
		remove.mockReset();
		insert.mockResolvedValue({ error: null });
		remove.mockResolvedValue({ error: null });
	});

	it('rejects signed-out users', async () => {
		const result = await actions.rsvp(formRequest({ user: null }));

		expect(result).toMatchObject({ status: 401 });
		expect(insert).not.toHaveBeenCalled();
	});

	it('requires an event id', async () => {
		const result = await actions.rsvp(formRequest({ eid: null }));

		expect(result).toMatchObject({ status: 400 });
		expect(insert).not.toHaveBeenCalled();
	});

	it('creates an attendance row for the signed-in user', async () => {
		const result = await actions.rsvp(formRequest());

		expect(result).toEqual({ success: true, attending: true, eid: 'event-1' });
		expect(insert).toHaveBeenCalledWith({ uid: 'user-1', eid: 'event-1' });
	});

	it('treats an existing RSVP as success', async () => {
		insert.mockResolvedValue({ error: { code: '23505', message: 'duplicate' } });

		const result = await actions.rsvp(formRequest());

		expect(result).toEqual({ success: true, attending: true, eid: 'event-1' });
	});

	it('reports other database errors', async () => {
		vi.spyOn(console, 'error').mockImplementation(() => {});
		insert.mockResolvedValue({ error: { code: '42501', message: 'permission denied' } });

		const result = await actions.rsvp(formRequest());

		expect(result).toMatchObject({ status: 500 });
	});
});

describe('unrsvp action', () => {
	beforeEach(() => {
		insert.mockReset();
		remove.mockReset();
		insert.mockResolvedValue({ error: null });
		remove.mockResolvedValue({ error: null });
	});

	it('rejects signed-out users', async () => {
		const result = await actions.unrsvp(formRequest({ user: null }));

		expect(result).toMatchObject({ status: 401 });
		expect(remove).not.toHaveBeenCalled();
	});

	it('requires an event id', async () => {
		const result = await actions.unrsvp(formRequest({ eid: null }));

		expect(result).toMatchObject({ status: 400 });
		expect(remove).not.toHaveBeenCalled();
	});

	it('removes the attendance row for the signed-in user', async () => {
		const result = await actions.unrsvp(formRequest());

		expect(result).toEqual({ success: true, attending: false, eid: 'event-1' });
		expect(remove).toHaveBeenCalledOnce();
	});

	it('reports database errors', async () => {
		vi.spyOn(console, 'error').mockImplementation(() => {});
		remove.mockResolvedValue({ error: { message: 'permission denied' } });

		const result = await actions.unrsvp(formRequest());

		expect(result).toMatchObject({ status: 500 });
	});
});
