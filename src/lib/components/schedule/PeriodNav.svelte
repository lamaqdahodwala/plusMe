<script lang="ts">
	interface Props {
		label: string;
		onprev: () => void;
		onnext: () => void;
		ontoday: () => void;
	}

	let { label, onprev, onnext, ontoday }: Props = $props();

	const arrow =
		'flex size-9 items-center justify-center rounded-full text-lg text-slate-600 hover:bg-violet-50 hover:text-[#8065bd]';
</script>

<div class="flex flex-wrap items-center gap-2">
	<button type="button" class={arrow} onclick={onprev} aria-label="Previous">‹</button>
	<button type="button" class={arrow} onclick={onnext} aria-label="Next">›</button>
	<h2 class="mr-auto text-lg font-bold text-slate-900" aria-live="polite">{label}</h2>
	<button
		type="button"
		onclick={ontoday}
		class="rounded-full border border-slate-200 bg-white px-4 py-1.5 text-sm font-semibold text-slate-700 hover:border-[#8065bd] hover:text-[#8065bd]"
	>
		Today
	</button>
</div>
