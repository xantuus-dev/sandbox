/**
 * Vapi Call End Webhook Handler
 *
 * This endpoint receives call data after a call ends (call-ended event).
 * It extracts call information and stores it in the client_call_logs table.
 *
 * Webhook URL: /api/vapi/call-end
 * Method: POST
 */

import { NextRequest, NextResponse } from "next/server";
import { getApiClient } from "@/lib/supabase/api";

/**
 * Type definition for the call end payload from Vapi
 */
interface CallEndPayload {
  message?: {
    type: string;
  };
  call?: {
    id: string;
    assistant?: {
      metadata?: {
        client_id?: string;
      };
    };
    customer?: {
      number?: string;
    };
    duration?: number;
    summary?: string;
    transcript?: string;
    endedReason?: string;
  };
}

export async function POST(request: NextRequest) {
  try {
    // Parse the incoming JSON payload
    const body: CallEndPayload = await request.json();

    console.log("📞 Call End Event Received:", {
      timestamp: new Date().toISOString(),
      messageType: body.message?.type,
      callId: body.call?.id,
    });

    // Extract call data
    const call = body.call;

    if (!call) {
      console.error("❌ No call data in payload");
      return NextResponse.json(
        { error: "Missing call data" },
        { status: 400 }
      );
    }

    // Extract required fields
    const clientId = call.assistant?.metadata?.client_id;
    const callerNumber = call.customer?.number || "Unknown";
    const durationSeconds = call.duration || 0;
    const aiSummary = call.summary || call.transcript || "No summary available";
    const endedReason = call.endedReason || "Unknown";

    // Determine outcome status based on ended reason or summary
    let outcomeStatus = "Completed";
    if (endedReason.toLowerCase().includes("transfer")) {
      outcomeStatus = "Transferred";
    } else if (endedReason.toLowerCase().includes("hangup") || endedReason.toLowerCase().includes("hung")) {
      outcomeStatus = "Hangup";
    } else if (aiSummary.toLowerCase().includes("book") || aiSummary.toLowerCase().includes("appointment")) {
      outcomeStatus = "Booked";
    }

    // Validate client_id
    if (!clientId) {
      console.error("❌ Missing client_id in assistant metadata");
      return NextResponse.json(
        { error: "Missing client_id in assistant metadata" },
        { status: 400 }
      );
    }

    console.log("💾 Saving call log:", {
      clientId,
      callerNumber,
      durationSeconds,
      outcomeStatus,
    });

    // Insert call log into database
    const supabase = getApiClient();
    const { data, error } = await supabase
      .from("client_call_logs")
      .insert({
        client_id: clientId,
        caller_number: callerNumber,
        duration_seconds: durationSeconds,
        ai_summary: aiSummary,
        outcome_status: outcomeStatus,
      })
      .select()
      .single();

    if (error) {
      console.error("❌ Database error:", error);
      return NextResponse.json(
        { error: "Failed to save call log", details: error.message },
        { status: 500 }
      );
    }

    console.log("✅ Call log saved successfully:", data.id);

    // Return success response
    return NextResponse.json({
      success: true,
      logId: data.id,
      message: "Call log saved successfully",
    });
  } catch (error) {
    console.error("❌ Error processing call end event:", error);

    // Return error response
    return NextResponse.json(
      { error: "Internal server error", message: String(error) },
      { status: 500 }
    );
  }
}
