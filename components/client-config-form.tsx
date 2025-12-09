/**
 * Client Configuration Form Component
 *
 * Allows users to update their business settings:
 * - Business Name
 * - Transfer Number
 * - Greeting
 *
 * Uses react-hook-form with Zod validation
 */

"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { createClient } from "@/lib/supabase/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Form,
  FormControl,
  FormDescription,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

// Form validation schema
const configFormSchema = z.object({
  business_name: z.string().min(1, "Business name is required").max(100),
  transfer_number: z.string().optional(),
  greeting: z.string().optional(),
});

type ConfigFormValues = z.infer<typeof configFormSchema>;

interface ClientConfigFormProps {
  userId: string;
  initialData?: {
    business_name?: string;
    transfer_number?: string;
    greeting?: string;
  };
}

export function ClientConfigForm({ userId, initialData }: ClientConfigFormProps) {
  const [isSaving, setIsSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState<{ type: "success" | "error"; text: string } | null>(null);

  const form = useForm<ConfigFormValues>({
    resolver: zodResolver(configFormSchema),
    defaultValues: {
      business_name: initialData?.business_name || "Your Business",
      transfer_number: initialData?.transfer_number || "",
      greeting: initialData?.greeting || "",
    },
  });

  async function onSubmit(data: ConfigFormValues) {
    setIsSaving(true);
    setSaveMessage(null);

    try {
      const supabase = createClient();

      // Upsert the configuration
      const { error } = await supabase
        .from("client_config")
        .upsert({
          id: userId,
          business_name: data.business_name,
          transfer_number: data.transfer_number || null,
          greeting: data.greeting || null,
        });

      if (error) {
        throw error;
      }

      setSaveMessage({
        type: "success",
        text: "Settings saved successfully!",
      });
    } catch (error) {
      console.error("Error saving config:", error);
      setSaveMessage({
        type: "error",
        text: "Failed to save settings. Please try again.",
      });
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Business Settings</CardTitle>
        <CardDescription>Configure your AI receptionist settings</CardDescription>
      </CardHeader>
      <CardContent>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-6">
            <FormField
              control={form.control}
              name="business_name"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Business Name</FormLabel>
                  <FormControl>
                    <Input placeholder="Your Business" {...field} />
                  </FormControl>
                  <FormDescription>
                    The name of your business (used in greetings)
                  </FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="transfer_number"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Transfer Number</FormLabel>
                  <FormControl>
                    <Input placeholder="+1234567890" {...field} />
                  </FormControl>
                  <FormDescription>
                    Phone number to transfer calls to (include country code)
                  </FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />

            <FormField
              control={form.control}
              name="greeting"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Custom Greeting</FormLabel>
                  <FormControl>
                    <Input
                      placeholder="Thank you for calling..."
                      {...field}
                    />
                  </FormControl>
                  <FormDescription>
                    Custom welcome message for callers (optional)
                  </FormDescription>
                  <FormMessage />
                </FormItem>
              )}
            />

            {saveMessage && (
              <div
                className={`rounded-md p-3 text-sm ${
                  saveMessage.type === "success"
                    ? "bg-green-50 text-green-800 border border-green-200"
                    : "bg-red-50 text-red-800 border border-red-200"
                }`}
              >
                {saveMessage.text}
              </div>
            )}

            <Button type="submit" disabled={isSaving}>
              {isSaving ? "Saving..." : "Save Settings"}
            </Button>
          </form>
        </Form>
      </CardContent>
    </Card>
  );
}
