<script module>
	import { defineMeta } from '@storybook/addon-svelte-csf';
	import { expect, fn, within } from 'storybook/test';
	import MonthView from '#lib/components/schedule/MonthView.svelte';
	import { busyDay, calculus, careerFair, hackathon, thursday } from './fixtures';

	const { Story } = defineMeta({
		title: 'Schedule/MonthView',
		component: MonthView,
		tags: ['autodocs'],
		args: {
			anchor: thursday,
			items: [calculus, hackathon, careerFair, ...busyDay],
			onselectday: fn()
		}
	});
</script>

<Story
	name="November 2026"
	play={async ({ canvas, userEvent, args }) => {
		const nov19 = canvas.getByRole('button', { name: /November 19/ });
		await expect(within(nov19).getByText('HackRU Kickoff')).toBeVisible();
		await expect(within(nov19).getByText('Calculus II')).toBeVisible();

		const nov10 = canvas.getByRole('button', { name: /November 10/ });
		await expect(within(nov10).getByText('+2 more')).toBeVisible();

		await userEvent.click(canvas.getByRole('button', { name: /November 24/ }));
		await expect(args.onselectday).toHaveBeenCalledWith(new Date(2026, 10, 24));
	}}
/>
