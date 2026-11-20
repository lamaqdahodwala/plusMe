<script module>
	import { defineMeta } from '@storybook/addon-svelte-csf';
	import { expect, fn } from 'storybook/test';
	import ViewSwitcher from '#lib/components/schedule/ViewSwitcher.svelte';

	const { Story } = defineMeta({
		title: 'Schedule/ViewSwitcher',
		component: ViewSwitcher,
		tags: ['autodocs'],
		args: { view: 'month', onchange: fn() }
	});
</script>

<Story
	name="Calendar selected"
	play={async ({ canvas, userEvent, args }) => {
		await expect(canvas.getByRole('button', { name: 'Calendar' })).toHaveAttribute(
			'aria-pressed',
			'true'
		);
		await userEvent.click(canvas.getByRole('button', { name: 'List' }));
		await expect(args.onchange).toHaveBeenCalledWith('list');
	}}
/>
