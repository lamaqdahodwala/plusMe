<script lang="ts">
	let { category }: { category: string } = $props();
</script>

<span
	class={[
		'category',
		{
			academic: category === 'Academic',
			social: category === 'Social',
			career: category === 'Career',
			sports: category === 'Sports'
		}
	]}
>
	{category}
</span>

<style>
	.category {
		align-self: flex-start;
		padding: 5px 10px;
		border-radius: 20px;
		background: #f1eaff;
		color: #6535a8;
		font-size: 0.8rem;
		font-weight: 600;
	}

	.category.academic {
		background: #e8efff;
		color: #315bb0;
	}

	.category.social {
		background: #e4f5eb;
		color: #25834b;
	}

	.category.career {
		background: #f0eafa;
		color: #8050b4;
	}

	.category.sports {
		background: #fff0dd;
		color: #b66a16;
	}
</style>
