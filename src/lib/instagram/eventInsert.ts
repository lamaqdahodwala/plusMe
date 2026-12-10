import type { InstagramEvent } from '#lib/agent.ts';
import { zonedTimeToUtc } from '#lib/schedule/timezone.ts';
import type { SyntheticInstagramPost } from '#lib/instagram/syntheticPosts.ts';

const EVENT_TIME_ZONE = 'America/New_York';
const DATE_PATTERN = /^\d{4}-\d{2}-\d{2}$/;
const TIME_PATTERN = /^\d{2}:\d{2}$/;
const DEFAULT_DURATION_HOURS = 1;

export interface EventInsert {
	name: string;
	description: string | null;
	link: string;
	address: string | null;
	startTime: string;
	duration: number;
}

export function buildEventInsert(
	parsed: InstagramEvent,
	post: SyntheticInstagramPost
): EventInsert | null {
	if (!parsed.title || !parsed.date || !parsed.time) {
		return null;
	}

	if (!DATE_PATTERN.test(parsed.date) || !TIME_PATTERN.test(parsed.time)) {
		return null;
	}

	if (parsed.duration !== null && parsed.duration <= 0) {
		return null;
	}

	const startTime = zonedTimeToUtc(parsed.date, `${parsed.time}:00`, EVENT_TIME_ZONE);

	return {
		name: parsed.title,
		description: parsed.description,
		link: post.link,
		address: parsed.location,
		startTime: startTime.toISOString(),
		duration: Math.round((parsed.duration ?? DEFAULT_DURATION_HOURS) * 60)
	};
}
