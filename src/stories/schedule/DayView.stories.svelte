<script module>
	import { defineMeta } from '@storybook/addon-svelte-csf';
	import { expect } from 'storybook/test';
	import DayView from '#lib/components/schedule/DayView.svelte';
	import { calculus, hackathon } from './fixtures';

	const { Story } = defineMeta({
		title: 'Schedule/DayView',
		component: DayView,
		tags: ['autodocs']
	});
</script>

<Story
	name="Busy day"
	args={{ items: [calculus, hackathon] }}
	play={async ({ canvas }) => {
		const titles = canvas.getAllByRole('heading', { level: 3 }).map((h) => h.textContent);
		await expect(titles).toEqual(['Calculus II', 'HackRU Kickoff']);
	}}
/>

<Story
	name="Free day"
	args={{ items: [] }}
	play={async ({ canvas }) => {
		await expect(canvas.getByText('Nothing scheduled for this day.')).toBeVisible();
	}}
/>
