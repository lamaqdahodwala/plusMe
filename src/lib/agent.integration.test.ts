import { describe, expect, it } from 'vitest';
import { parseInstagramEvent } from './agent';

const caption = `🚀 Join us next Thursday at 6:30 PM in the Busch Student Center, Room 120, for our Spring Networking Night!

Meet recruiters from top tech companies, connect with fellow computer science students, and practice your elevator pitch. Refreshments will be provided. The event runs until 9:00 PM — register now at the link in our bio!

#RutgersCS #Networking #ComputerScience`;

const recapCaption = `🎉 What a night! Huge thank you to everyone who came out to our Spring Networking Night last Thursday.

We loved seeing so many of you connect with recruiters, swap resumes, and practice your elevator pitches. Congratulations to our raffle winners, and thank you to all the companies that joined us. Swipe for photos from the event — see you at the next one!

#RutgersCS #Recap #ComputerScience`;

function nextWeekThursdayUtc() {
	const now = new Date();
	const today = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()));
	const daysUntilNextSunday = (7 - today.getUTCDay()) % 7 || 7;
	const target = new Date(today);
	target.setUTCDate(today.getUTCDate() + daysUntilNextSunday + 4);
	return target.toISOString().slice(0, 10);
}

describe.skipIf(!process.env.RUN_LIVE_AGENT_TEST)('Instagram event agent (live)', () => {
	it('extracts an upcoming networking event from a caption', async () => {
		const event = await parseInstagramEvent(caption, 'Rutgers University Computer Science Club');

		console.log('Parsed event:', JSON.stringify(event, null, 2));

		expect(event.isEvent).toBe(true);
		expect(event.title).toBeTruthy();
		expect(event.date).toBe(nextWeekThursdayUtc());
		expect(Array.isArray(event.tags)).toBe(true);
		expect(new Set(event.tags).size).toBe(event.tags.length);
	}, 120_000);

	it('returns no event for a recap of a past event', async () => {
		const event = await parseInstagramEvent(
			recapCaption,
			'Rutgers University Computer Science Club'
		);

		console.log('Parsed recap:', JSON.stringify(event, null, 2));

		expect(event.isEvent).toBe(false);
		expect(event.tags).toEqual([]);
		expect(event.title).toBeNull();
		expect(event.description).toBeNull();
		expect(event.location).toBeNull();
		expect(event.time).toBeNull();
		expect(event.date).toBeNull();
		expect(event.duration).toBeNull();
	}, 120_000);
});
