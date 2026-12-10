import {
    PUBLIC_SUPABASE_URL,
    PUBLIC_SUPABASE_PUBLISHABLE_KEY

} from '$app/env/public';

import {
    PRIVATE_SUPABASE_SECRET_KEY
} from '$app/env/private';

import { createBrowserClient } from '@supabase/ssr';
import { createClient } from '@supabase/supabase-js';

export const supabase = createBrowserClient(
    PUBLIC_SUPABASE_URL,
    PUBLIC_SUPABASE_PUBLISHABLE_KEY
);

export const supabaseAdmin = createClient(
    PUBLIC_SUPABASE_URL,
    PRIVATE_SUPABASE_SECRET_KEY
)
