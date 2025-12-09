/**
 * Supabase Client for API Routes (Unauthenticated)
 *
 * This client is used for unauthenticated API endpoints like webhooks
 * It uses the anon key and doesn't rely on cookie-based auth
 */

import { createClient } from "@supabase/supabase-js";

export function getApiClient() {
  return createClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
  );
}
