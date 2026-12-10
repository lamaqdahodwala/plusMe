export interface IngestedEvent {
	eid: string;
	name: string;
}

export type IngestEventResult =
	{ ok: true; event: IngestedEvent | null } | { ok: false; message: string };

type IngestResponseBody = {
	event?: IngestedEvent;
	message?: string;
};

export async function ingestInstagramEvent(
	fetchFn: typeof fetch = fetch
): Promise<IngestEventResult> {
	const response = await fetchFn('/discover/createInstaEvents', { method: 'POST' });
	const body = (await response.json().catch(() => null)) as IngestResponseBody | null;

	if (!response.ok) {
		return {
			ok: false,
			message: body?.message ?? 'Could not create the demo event.'
		};
	}

	return { ok: true, event: body?.event ?? null };
}
