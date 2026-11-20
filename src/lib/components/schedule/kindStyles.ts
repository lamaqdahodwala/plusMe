import type { ScheduleItemKind } from '#lib/schedule/types.ts';

/** Label and Tailwind classes used to tell events and classes apart. */
export const kindStyles: Record<
	ScheduleItemKind,
	{ label: string; badge: string; accent: string }
> = {
	event: {
		label: 'Event',
		badge: 'bg-violet-100 text-violet-800',
		accent: 'bg-[#8065bd]'
	},
	class: {
		label: 'Class',
		badge: 'bg-sky-100 text-sky-800',
		accent: 'bg-sky-500'
	}
};
