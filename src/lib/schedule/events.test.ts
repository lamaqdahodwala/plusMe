import { describe, expect, it } from 'vitest';
import { eventsToItems } from './events';

describe('eventsToItems', () => {
	it('turns a signed-up event into a schedule item that ends after its duration in minutes', () => {
		const [item] = eventsToItems([
			{
				eid: 'e1',
				name: 'Hackathon Kickoff',
				address: 'Busch Student Center',
				startTime: '2026-11-20T23:00:00+00:00',
				duration: 90
			}
		]);

		expect(item).toEqual({
			id: 'event:e1',
			title: 'Hackathon Kickoff',
			kind: 'event',
			start: new Date('2026-11-20T23:00:00Z'),
			end: new Date('2026-11-21T00:30:00Z'),
			location: 'Busch Student Center'
		});
	});

	it('returns an empty list when the user has no events', () => {
		expect(eventsToItems([])).toEqual([]);
	});
});
