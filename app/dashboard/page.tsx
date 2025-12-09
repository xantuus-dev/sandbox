/**
 * Dashboard Page
 *
 * Main authenticated dashboard for managing the AI receptionist
 * Displays:
 * - Business configuration form
 * - Recent call logs
 * - Sign out button
 */

import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { ClientConfigForm } from "@/components/client-config-form";
import { CallLogTable } from "@/components/call-log-table";
import { Button } from "@/components/ui/button";
import { LogOut } from "lucide-react";

export default async function DashboardPage() {
  const supabase = await createClient();

  // Check if user is authenticated
  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) {
    redirect("/login");
  }

  // Fetch existing client config if it exists
  const { data: config } = await supabase
    .from("client_config")
    .select("*")
    .eq("id", user.id)
    .single();

  async function signOut() {
    "use server";
    const supabase = await createClient();
    await supabase.auth.signOut();
    redirect("/login");
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">AI Receptionist Dashboard</h1>
            <p className="text-sm text-muted-foreground">{user.email}</p>
          </div>
          <form action={signOut}>
            <Button variant="outline" type="submit">
              <LogOut className="mr-2 h-4 w-4" />
              Sign Out
            </Button>
          </form>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        <div className="space-y-8">
          {/* Configuration Section */}
          <section>
            <ClientConfigForm
              userId={user.id}
              initialData={
                config
                  ? {
                      business_name: config.business_name,
                      transfer_number: config.transfer_number,
                      greeting: config.greeting,
                    }
                  : undefined
              }
            />
          </section>

          {/* Call Logs Section */}
          <section>
            <CallLogTable userId={user.id} />
          </section>
        </div>
      </main>
    </div>
  );
}
