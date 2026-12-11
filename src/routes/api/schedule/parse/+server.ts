
import { json } from '@sveltejs/kit';
import type { RequestHandler } from './$types';

export const POST: RequestHandler = async ({ request, locals }) => {
    const { user } = await locals.safeGetSession();

    if (!user) {
        return json({ error: 'You must be logged in.' }, { status: 401 });
    }

    const formData = await request.formData();
    const file = formData.get('file');

    if (!(file instanceof File)) {
        return json({ error: 'No file was uploaded.' }, { status: 400 });
    }

    const parserForm = new FormData();
    parserForm.append('file', file, file.name);

    try {
        const response = await fetch('http://127.0.0.1:8000/parse', {
            method: 'POST',
            body: parserForm
        });

        const result = await response.json();

        if (!response.ok) {
            return json(
                { error: result.detail ?? 'Schedule parsing failed.' },
                { status: response.status }
            );
        }

        return json(result);
    } catch (error) {
        console.error('Parser API request failed:', error);

        return json(
            { error: 'Could not connect to the schedule parser.' },
            { status: 502 }
        );
    }
};
