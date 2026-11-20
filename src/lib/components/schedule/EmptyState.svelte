<script lang="ts">
	import { resolve } from '$app/paths';

	let { message }: { message: string } = $props();
</script>

<div class="rounded-xl border border-dashed border-slate-300 px-6 py-12 text-center">
	<p class="text-slate-600">{message}</p>
	<a
		href={resolve('/discover')}
		class="mt-2 inline-block text-sm font-bold text-[#8065bd] hover:underline"
	>
		Find events to join →
	</a>
</div>
