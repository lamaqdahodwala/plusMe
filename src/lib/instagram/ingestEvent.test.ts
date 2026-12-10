import { describe, expect, it, vi } from 'vitest';
import { ingestInstagramEvent } from './ingestEvent.ts';

function jsonResponse(body: unknown, status = 200) {
	return new Response(JSON.stringify(body), {
		status,
		headers: { 'Content-Type': 'application/json' }
	});
}

describe('ingestInstagramEvent', () => {
	it('posts to the ingestion endpoint and returns the created event', async () => {
		const fetchFn = vi
			.fn()
			.mockResolvedValue(jsonResponse({ event: { eid: 'abc', name: 'Demo Event' } }, 201));

		await expect(ingestInstagramEvent(fetchFn)).resolves.toEqual({
			ok: true,
			event: { eid: 'abc', name: 'Demo Event' }
		});
		expect(fetchFn).toHaveBeenCalledWith('/discover/createInstaEvents', { method: 'POST' });
	});

	it('returns the server message when the request fails', async () => {
		const fetchFn = vi
			.fn()
			.mockResolvedValue(
				jsonResponse({ message: 'The selected post does not advertise an event.' }, 422)
			);

		await expect(ingestInstagramEvent(fetchFn)).resolves.toEqual({
			ok: false,
			message: 'The selected post does not advertise an event.'
		});
	});

	it('falls back to a generic message when the response is not JSON', async () => {
		const fetchFn = vi.fn().mockResolvedValue(new Response('oops', { status: 500 }));

		await expect(ingestInstagramEvent(fetchFn)).resolves.toEqual({
			ok: false,
			message: 'Could not create the demo event.'
		});
	});
});
