<script module>
	import { defineMeta } from '@storybook/addon-svelte-csf';
	import { expect } from 'storybook/test';
	import ScheduleItemRow from '#lib/components/schedule/ScheduleItemRow.svelte';
	import { calculus, hackathon } from './fixtures';

	const { Story } = defineMeta({
		title: 'Schedule/ScheduleItemRow',
		component: ScheduleItemRow,
		tags: ['autodocs']
	});
</script>

<Story
	name="Event"
	args={{ item: hackathon }}
	play={async ({ canvas }) => {
		await expect(canvas.getByText('HackRU Kickoff')).toBeVisible();
		await expect(canvas.getByText('6:00 PM – 7:30 PM')).toBeVisible();
		await expect(canvas.getByText('Busch Student Center')).toBeVisible();
		await expect(canvas.getByText('Event')).toBeVisible();
	}}
/>

<Story
	name="Class"
	args={{ item: calculus }}
	play={async ({ canvas }) => {
		await expect(canvas.getByText('Class')).toBeVisible();
	}}
/>
