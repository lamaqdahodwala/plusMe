import type { ScheduleItem } from '#lib/schedule/types.ts';

export const thursday = new Date(2026, 10, 19);

const at = (day: number, hour: number, minutes = 0) => new Date(2026, 10, day, hour, minutes);

export const calculus: ScheduleItem = {
	id: 'class:calc:2026-11-19',
	title: 'Calculus II',
	kind: 'class',
	start: at(19, 10, 20),
	end: at(19, 11, 40),
	location: null
};

export const hackathon: ScheduleItem = {
	id: 'event:hack',
	title: 'HackRU Kickoff',
	kind: 'event',
	start: at(19, 18),
	end: at(19, 19, 30),
	location: 'Busch Student Center'
};

export const careerFair: ScheduleItem = {
	id: 'event:fair',
	title: 'Career Fair',
	kind: 'event',
	start: at(24, 12),
	end: at(24, 16),
	location: 'College Ave Gym'
};

/** Five items on the same day, to overflow a month cell. */
export const busyDay: ScheduleItem[] = Array.from({ length: 5 }, (_, i) => ({
	...hackathon,
	id: `event:busy-${i}`,
	title: `Meeting ${i + 1}`,
	start: at(10, 9 + i),
	end: at(10, 10 + i)
}));
