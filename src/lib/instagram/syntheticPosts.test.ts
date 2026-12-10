import { describe, expect, it } from 'vitest';
import { getRandomEvent, syntheticInstagramPosts } from './syntheticPosts.ts';

describe('getRandomEvent', () => {
	it('returns a post from the synthetic dataset', () => {
		expect(syntheticInstagramPosts).toContain(getRandomEvent());
	});
});
