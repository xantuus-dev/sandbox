/**
 * Vapi Function Call Webhook Handler
 *
 * This endpoint receives function call requests from the Vapi AI assistant.
 * When the Gemini agent calls the book_appointment function, this handler
 * processes the request and returns a confirmation message.
 *
 * Webhook URL: /api/vapi/function-call
 * Method: POST
 */

import { NextRequest, NextResponse } from "next/server";

/**
 * Type definition for the function call payload from Vapi
 */
interface FunctionCallPayload {
  functionCall?: {
    name: string;
    parameters: Record<string, any>;
  };
}

export async function POST(request: NextRequest) {
  try {
    // Parse the incoming JSON payload
    const body: FunctionCallPayload = await request.json();

    // Extract function call details
    const functionName = body.functionCall?.name;
    const parameters = body.functionCall?.parameters || {};

    // Log the function call for monitoring and debugging
    console.log("📞 Function Call Received:", {
      timestamp: new Date().toISOString(),
      functionName,
      parameters,
    });

    // Handle different function calls
    if (functionName === "book_appointment") {
      // Extract appointment details
      const { date, time, service, customerName, customerEmail, customerPhone } = parameters;

      // Log the booking details
      console.log("📅 Appointment Booking Request:", {
        date,
        time,
        service,
        customer: {
          name: customerName,
          email: customerEmail,
          phone: customerPhone,
        },
      });

      // In MVP, we just log and return a success message
      // In production, you would:
      // 1. Validate the parameters
      // 2. Check availability in your calendar system
      // 3. Create the appointment in your database
      // 4. Send confirmation emails/SMS
      // 5. Update your calendar

      // Generate a temporary booking ID (replace with real ID from your system)
      const bookingId = `TEMP-${Date.now()}`;

      // Return success response that Vapi will send back to the LLM
      return NextResponse.json({
        result: `Appointment scheduled successfully for ${date} at ${time}${service ? ` for ${service}` : ""}. The booking ID is ${bookingId}.`,
      });
    }

    // Handle unknown function calls
    return NextResponse.json(
      {
        result: `Unknown function: ${functionName}. Please contact support.`,
      },
      { status: 400 }
    );
  } catch (error) {
    console.error("❌ Error processing function call:", error);

    // Return error response
    return NextResponse.json(
      {
        result: "An error occurred while processing your request. Please try again.",
      },
      { status: 500 }
    );
  }
}
