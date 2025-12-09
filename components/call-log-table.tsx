/**
 * Call Log Table Component
 *
 * Displays recent call logs for the authenticated user
 * Shows: Date, Caller Number, Duration, Outcome Status, AI Summary
 */

"use client";

import { useState, useEffect } from "react";
import { createClient } from "@/lib/supabase/client";
import {
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

interface CallLog {
  id: string;
  caller_number: string;
  duration_seconds: number;
  ai_summary: string;
  outcome_status: string;
  created_at: string;
}

interface CallLogTableProps {
  userId: string;
}

export function CallLogTable({ userId }: CallLogTableProps) {
  const [callLogs, setCallLogs] = useState<CallLog[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchCallLogs() {
      try {
        const supabase = createClient();

        const { data, error } = await supabase
          .from("client_call_logs")
          .select("*")
          .eq("client_id", userId)
          .order("created_at", { ascending: false })
          .limit(10);

        if (error) {
          throw error;
        }

        setCallLogs(data || []);
      } catch (err) {
        console.error("Error fetching call logs:", err);
        setError("Failed to load call logs");
      } finally {
        setIsLoading(false);
      }
    }

    fetchCallLogs();
  }, [userId]);

  function formatDate(dateString: string) {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  function formatDuration(seconds: number) {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = Math.floor(seconds % 60);
    return `${minutes}m ${remainingSeconds}s`;
  }

  function getStatusColor(status: string) {
    switch (status.toLowerCase()) {
      case "booked":
        return "text-green-600 bg-green-50 px-2 py-1 rounded-full text-xs font-medium";
      case "transferred":
        return "text-blue-600 bg-blue-50 px-2 py-1 rounded-full text-xs font-medium";
      case "hangup":
        return "text-gray-600 bg-gray-50 px-2 py-1 rounded-full text-xs font-medium";
      default:
        return "text-slate-600 bg-slate-50 px-2 py-1 rounded-full text-xs font-medium";
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Recent Call Logs</CardTitle>
        <CardDescription>View your most recent AI receptionist calls</CardDescription>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <div className="text-center py-8 text-muted-foreground">Loading call logs...</div>
        ) : error ? (
          <div className="text-center py-8 text-red-600">{error}</div>
        ) : callLogs.length === 0 ? (
          <div className="text-center py-8 text-muted-foreground">
            No call logs yet. Call logs will appear here once your AI receptionist receives calls.
          </div>
        ) : (
          <Table>
            <TableCaption>Showing your 10 most recent calls</TableCaption>
            <TableHeader>
              <TableRow>
                <TableHead>Date</TableHead>
                <TableHead>Caller</TableHead>
                <TableHead>Duration</TableHead>
                <TableHead>Status</TableHead>
                <TableHead className="max-w-md">Summary</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {callLogs.map((log) => (
                <TableRow key={log.id}>
                  <TableCell className="whitespace-nowrap">
                    {formatDate(log.created_at)}
                  </TableCell>
                  <TableCell className="font-mono">{log.caller_number}</TableCell>
                  <TableCell>{formatDuration(log.duration_seconds)}</TableCell>
                  <TableCell>
                    <span className={getStatusColor(log.outcome_status)}>
                      {log.outcome_status}
                    </span>
                  </TableCell>
                  <TableCell className="max-w-md">
                    <div className="truncate" title={log.ai_summary}>
                      {log.ai_summary}
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </CardContent>
    </Card>
  );
}
