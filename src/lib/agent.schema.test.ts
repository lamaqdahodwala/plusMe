import { describe, expect, it } from 'vitest';
import { EVENT_TAGS, instagramEventSchema } from './agent.ts';

const baseEvent = {
	isEvent: true,
	title: 'Demo Event',
	description: null,
	location: null,
	time: null,
	date: null,
	duration: null
};

function parseTags(tags: unknown) {
	return instagramEventSchema.safeParse({ ...baseEvent, tags });
}

describe('instagramEventSchema tags', () => {
	it('accepts an empty tag list', () => {
		expect(parseTags([]).success).toBe(true);
	});

	it('accepts the supported tags', () => {
		expect(parseTags([...EVENT_TAGS]).success).toBe(true);
	});

	it('rejects unsupported tags', () => {
		expect(parseTags(['Food']).success).toBe(false);
	});

	it('rejects duplicate tags', () => {
		expect(parseTags(['Social', 'Social']).success).toBe(false);
	});
});
