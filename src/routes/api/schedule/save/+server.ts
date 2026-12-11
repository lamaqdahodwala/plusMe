
import { json } from '@sveltejs/kit';
import type { RequestHandler } from './$types';

export const POST: RequestHandler = async ({ request, locals }) => {
    const { user } = await locals.safeGetSession();

    if (!user) {
        return json({ error: 'You must be logged in.' }, { status: 401 });
    }

    try {
        const body = await request.json();
        const blocks = body.blocks;

        if (!Array.isArray(blocks) || blocks.length === 0) {
            return json({ error: 'No meetings provided.' }, { status: 400 });
        }

        // Load this user's existing weekly schedule blocks.
        const { data: existing, error: fetchError } = await locals.supabase
            .from('ScheduleBlocks')
            .select('title, days_of_week, start_time, end_time, location, recur_start_date, recur_end_date')
            .eq('uid', user.id)
            .eq('type', 'weekly');

        if (fetchError) throw fetchError;

        const makeKey = (block: any) =>
            JSON.stringify([
                block.title?.trim().toLowerCase(),
                [...(block.days_of_week ?? [])].sort(),
                block.start_time,
                block.end_time,
                block.location?.trim().toLowerCase() ?? null,
                block.recur_start_date,
                block.recur_end_date
            ]);

        const existingKeys = new Set(
            (existing ?? []).map(makeKey)
        );

        const uniqueBlocks = new Map<string, any>();

        for (const block of blocks) {
            const key = makeKey(block);

            if (!existingKeys.has(key)) {
                uniqueBlocks.set(key, block);
            }
        }

        const rows = [...uniqueBlocks.values()].map((block) => ({
            uid: user.id,
            title: block.title,
            type: 'weekly',
            days_of_week: block.days_of_week,
            start_time: block.start_time,
            end_time: block.end_time,
            location: block.location ?? null,
            timezone: block.timezone,
            recur_start_date: block.recur_start_date,
            recur_end_date: block.recur_end_date,
            once_start: null,
            once_end: null
        }));

        if (rows.length === 0) {
            return json({
                success: true,
                inserted: 0,
                skipped: blocks.length,
                message: 'All meetings already exist.'
            });
        }

        const { data, error } = await locals.supabase
            .from('ScheduleBlocks')
            .insert(rows)
            .select();

        if (error) throw error;

        return json({
            success: true,
            inserted: data.length,
            skipped: blocks.length - data.length
        });

    } catch (error) {
        console.error('Schedule insert failed:', error);

        return json({
            error: error instanceof Error
                ? error.message
                : 'Could not save schedule.'
        }, { status: 500 });
    }
};
