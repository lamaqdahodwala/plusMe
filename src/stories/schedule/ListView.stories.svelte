<script module>
	import { defineMeta } from '@storybook/addon-svelte-csf';
	import { expect } from 'storybook/test';
	import ListView from '#lib/components/schedule/ListView.svelte';
	import { calculus, careerFair, hackathon } from './fixtures';

	const { Story } = defineMeta({
		title: 'Schedule/ListView',
		component: ListView,
		tags: ['autodocs']
	});
</script>

<Story
	name="Upcoming"
	args={{ items: [careerFair, hackathon, calculus] }}
	play={async ({ canvas }) => {
		const days = canvas.getAllByRole('heading', { level: 2 }).map((h) => h.textContent);
		await expect(days).toEqual(['Thursday, November 19', 'Tuesday, November 24']);
		await expect(canvas.getByText('Career Fair')).toBeVisible();
	}}
/>

<Story
	name="Empty"
	args={{ items: [] }}
	play={async ({ canvas }) => {
		await expect(canvas.getByText('Nothing scheduled in this period.')).toBeVisible();
	}}
/>
