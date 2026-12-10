import type { SupabaseClient } from '@supabase/supabase-js';
import { describe, expect, it } from 'vitest';
import { buildEventTagRows, linkEventTags, uniqueTagNames, type EventTagRow } from './eventTags.ts';

function createFakeClient(
	options: {
		tags?: { tid: string; name: string }[];
		lookupError?: { message: string } | null;
		insertError?: { message: string } | null;
	} = {}
) {
	const inserts: EventTagRow[][] = [];
	const lookups: { column: string; values: string[] }[] = [];

	const client = {
		from(table: string) {
			if (table === 'Tag') {
				return {
					select: () => ({
						in: async (column: string, values: string[]) => {
							lookups.push({ column, values });
							return { data: options.tags ?? [], error: options.lookupError ?? null };
						}
					})
				};
			}

			if (table === 'EventTag') {
				return {
					insert: async (rows: EventTagRow[]) => {
						inserts.push(rows);
						return { error: options.insertError ?? null };
					}
				};
			}

			throw new Error(`Unexpected table: ${table}`);
		}
	} as unknown as SupabaseClient;

	return { client, inserts, lookups };
}

describe('uniqueTagNames', () => {
	it('removes duplicates while preserving order', () => {
		expect(uniqueTagNames(['Social', 'Career', 'Social'])).toEqual(['Social', 'Career']);
	});
});

describe('buildEventTagRows', () => {
	it('builds a join row for each resolved tag', () => {
		expect(buildEventTagRows('event-1', [{ tid: 'tag-1' }, { tid: 'tag-2' }])).toEqual([
			{ eid: 'event-1', tid: 'tag-1' },
			{ eid: 'event-1', tid: 'tag-2' }
		]);
	});
});

describe('linkEventTags', () => {
	it('links resolved tags to the event, ignoring duplicates', async () => {
		const { client, inserts, lookups } = createFakeClient({
			tags: [
				{ tid: 'tag-social', name: 'Social' },
				{ tid: 'tag-career', name: 'Career' }
			]
		});

		await expect(
			linkEventTags(client, 'event-1', ['Social', 'Career', 'Social'])
		).resolves.toBeNull();

		expect(lookups).toEqual([{ column: 'name', values: ['Social', 'Career'] }]);
		expect(inserts).toEqual([
			[
				{ eid: 'event-1', tid: 'tag-social' },
				{ eid: 'event-1', tid: 'tag-career' }
			]
		]);
	});

	it('does nothing when there are no tags', async () => {
		const { client, inserts, lookups } = createFakeClient();

		await expect(linkEventTags(client, 'event-1', [])).resolves.toBeNull();

		expect(lookups).toEqual([]);
		expect(inserts).toEqual([]);
	});

	it('returns the lookup error message', async () => {
		const { client, inserts } = createFakeClient({ lookupError: { message: 'lookup failed' } });

		await expect(linkEventTags(client, 'event-1', ['Social'])).resolves.toBe('lookup failed');

		expect(inserts).toEqual([]);
	});

	it('returns the insert error message', async () => {
		const { client } = createFakeClient({
			tags: [{ tid: 'tag-social', name: 'Social' }],
			insertError: { message: 'insert failed' }
		});

		await expect(linkEventTags(client, 'event-1', ['Social'])).resolves.toBe('insert failed');
	});
});
