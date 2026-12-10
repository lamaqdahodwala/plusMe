import type { SupabaseClient } from '@supabase/supabase-js';

export interface EventTagRow {
	eid: string;
	tid: string;
}

export function uniqueTagNames(tags: readonly string[]): string[] {
	return [...new Set(tags)];
}

export function buildEventTagRows(eid: string, tags: readonly { tid: string }[]): EventTagRow[] {
	return tags.map((tag) => ({ eid, tid: tag.tid }));
}

export async function linkEventTags(
	client: SupabaseClient,
	eid: string,
	tagNames: readonly string[]
): Promise<string | null> {
	const names = uniqueTagNames(tagNames);
	if (names.length === 0) return null;

	const { data: tags, error: lookupError } = await client
		.from('Tag')
		.select('tid, name')
		.in('name', names);

	if (lookupError) return lookupError.message;
	if (!tags || tags.length === 0) return null;

	const { error: insertError } = await client.from('EventTag').insert(buildEventTagRows(eid, tags));

	return insertError?.message ?? null;
}
