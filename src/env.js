import { defineEnvVars } from '@sveltejs/kit/env';

export const variables = defineEnvVars({
	PUBLIC_SUPABASE_URL: {
		public: true
	},
  PRIVATE_SUPABASE_SECRET_KEY: {
    public: false
  },
	PUBLIC_SUPABASE_PUBLISHABLE_KEY: {
		public: true
	},
	OPENROUTER_API_KEY: {
		public: false
	}
});
