/**
 * Supabase Client for Client Components
 *
 * This client is used in Client Components (marked with "use client")
 * It uses the browser's cookie storage for session management
 */

import { createBrowserClient } from "@supabase/ssr";

export function createClient() {
  return createBrowserClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
  );
}
