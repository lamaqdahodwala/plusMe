import { OPENROUTER_API_KEY } from '$app/env/private';
import { ChatOpenAI } from '@langchain/openai';
import { createDeepAgent } from 'deepagents';
import { toolStrategy } from 'langchain';
import { z } from 'zod';

export const EVENT_TAGS = ['Career', 'Social', 'Academic', 'Sports'] as const;

export const instagramEventSchema = z.object({
	isEvent: z
		.boolean()
		.describe('Whether the post advertises an actual event hosted by the organization.'),
	tags: z
		.array(z.enum(EVENT_TAGS))
		.refine((tags) => new Set(tags).size === tags.length, {
			message: 'Tags must not contain duplicates.'
		})
		.describe(
			'Zero or more categories for the event. Choose only from Career, Social, Academic, and Sports. Do not repeat a tag. Use an empty array when the post does not advertise an event.'
		),
	title: z
		.string()
		.nullable()
		.describe(
			'A descriptive title of the event. Use null when the post does not advertise an actual event.'
		),
	description: z
		.string()
		.nullable()
		.describe('A summary of what will be happening at the event. Use null when unknown.'),
	location: z
		.string()
		.nullable()
		.describe(
			'Where the event will be occurring, including a room or building when provided. Use null when unknown.'
		),
	time: z
		.string()
		.nullable()
		.describe('The start time of the event in HH:MM (24-hour) format. Use null when unknown.'),
	date: z
		.string()
		.nullable()
		.describe('The date of the event in YYYY-MM-DD format. Use null when ambiguous or unknown.'),
	duration: z
		.number()
		.nullable()
		.describe(
			'How long the event will last, in hours. Use null when it cannot be determined from the post.'
		)
});

export type InstagramEvent = z.infer<typeof instagramEventSchema>;

const CLASSIFICATION_RULES = `CLASSIFICATION RULES:
1. An event announcement is still an event even if some details are missing.
2. Phrases like "save the date", "join us", "register now", "we are hosting", and "coming soon" can indicate an event.
3. Do NOT require a specific date, time, or location to classify something as an event.
4. A holiday greeting, general announcement, or unrelated promotional post is NOT an event unless it advertises a specific activity or gathering.
5. A recap, photo dump, or thank-you post about a past event is NOT a new event; set isEvent to false even if it names the event.
6. Set isEvent to false when the post does not advertise an event, return null for every other field, and return an empty tags array.`;

const EXTRACTION_RULES = `EXTRACTION RULES:
- Never invent missing information. Use null instead.
- Choose tags only from Career, Social, Academic, and Sports. Include every category that clearly applies, never repeat a tag, and use an empty array when none apply.
- Weekday reference semantics: "next <weekday>" (e.g. "next Thursday") means that weekday in the FOLLOWING week (the week after the current one), NOT the upcoming instance later this week. "this <weekday>" (e.g. "this Thursday") means that weekday in the current week. A bare weekday usually means the next upcoming instance.
- When resolving relative dates, first identify today's weekday and which week it falls in, then count forward carefully before returning the date. Use null when the result is ambiguous.
- Normalize dates to YYYY-MM-DD and start times to HH:MM (24-hour).
- Express duration in hours. Compute it from the start and end times when both are given; when only a start time is given, use null.
- Use the organization name to resolve references such as "our office" or "our usual room" only when the post itself supports it.`;

function weekdayOf(date: string) {
	const [year, month, day] = date.split('-').map(Number);
	return new Date(Date.UTC(year, month - 1, day)).toLocaleDateString('en-US', {
		weekday: 'long',
		timeZone: 'UTC'
	});
}

function buildSystemPrompt(currentDate: string) {
	return `You extract campus events from Instagram posts published by university organizations.

Today's date is ${currentDate} (${weekdayOf(currentDate)}). Use it to resolve relative dates.

Determine whether the post advertises an actual event hosted by the given organization and extract the available information.

${CLASSIFICATION_RULES}

${EXTRACTION_RULES}`;
}

let cachedAgent: { date: string; agent: ReturnType<typeof createDeepAgent> } | undefined;

function getAgent(currentDate: string) {
	if (cachedAgent?.date === currentDate) return cachedAgent.agent;

	const apiKey = OPENROUTER_API_KEY;
	if (!apiKey) {
		throw new Error('OPENROUTER_API_KEY is not set');
	}

	const agent = createDeepAgent({
		model: new ChatOpenAI({
			model: 'nvidia/nemotron-3-nano-omni-30b-a3b-reasoning-20260428:free',
			apiKey,
			temperature: 0,
			configuration: { baseURL: 'https://openrouter.ai/api/v1' }
		}),
		systemPrompt: buildSystemPrompt(currentDate),
		responseFormat: toolStrategy(instagramEventSchema)
	});

	cachedAgent = { date: currentDate, agent };

	return agent;
}

export async function parseInstagramEvent(
	caption: string,
	organization: string
): Promise<InstagramEvent> {
	const currentDate = new Date().toISOString().slice(0, 10);

	const result = await getAgent(currentDate).invoke({
		messages: [
			{
				role: 'user',
				content: `Organization: ${organization}

Instagram caption:
${caption}`
			}
		]
	});

	const event = result.structuredResponse;
	if (!event) {
		throw new Error('The agent did not return a structured event');
	}

	return event;
}
