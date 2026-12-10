import { describe, expect, it } from 'vitest';
import { buildEventInsert } from './eventInsert.ts';
import type { InstagramEvent } from '#lib/agent.ts';
import type { SyntheticInstagramPost } from './syntheticPosts.ts';

const post: SyntheticInstagramPost = {
	caption: 'caption',
	link: 'https://www.instagram.com/p/CzRutgersCS01/',
	organization: '@rutgerscs'
};

const event: InstagramEvent = {
	isEvent: true,
	tags: ['Career', 'Social'],
	title: 'Spring Networking Night',
	description: 'Meet recruiters from top tech companies.',
	location: 'Busch Student Center, Room 120',
	time: '18:30',
	date: '2026-12-17',
	duration: 2.5
};

describe('buildEventInsert', () => {
	it('maps a parsed event to an Event row', () => {
		expect(buildEventInsert(event, post)).toEqual({
			name: 'Spring Networking Night',
			description: 'Meet recruiters from top tech companies.',
			link: 'https://www.instagram.com/p/CzRutgersCS01/',
			address: 'Busch Student Center, Room 120',
			startTime: '2026-12-17T23:30:00.000Z',
			duration: 150
		});
	});

	it('returns null when required details are missing', () => {
		expect(buildEventInsert({ ...event, title: null }, post)).toBeNull();
		expect(buildEventInsert({ ...event, date: null }, post)).toBeNull();
		expect(buildEventInsert({ ...event, time: null }, post)).toBeNull();
	});

	it('defaults to one hour when the post does not state a duration', () => {
		expect(buildEventInsert({ ...event, duration: null }, post)).toEqual({
			name: 'Spring Networking Night',
			description: 'Meet recruiters from top tech companies.',
			link: 'https://www.instagram.com/p/CzRutgersCS01/',
			address: 'Busch Student Center, Room 120',
			startTime: '2026-12-17T23:30:00.000Z',
			duration: 60
		});
	});

	it('returns null for a non-positive duration', () => {
		expect(buildEventInsert({ ...event, duration: 0 }, post)).toBeNull();
		expect(buildEventInsert({ ...event, duration: -1 }, post)).toBeNull();
	});

	it('returns null for a non-event', () => {
		const nonEvent: InstagramEvent = {
			isEvent: false,
			tags: [],
			title: null,
			description: null,
			location: null,
			time: null,
			date: null,
			duration: null
		};

		expect(buildEventInsert(nonEvent, post)).toBeNull();
	});
});
