# AI Receptionist MVP

A Next.js-based SaaS dashboard for managing an AI phone receptionist powered by Vapi. This MVP includes business configuration, call logging, and webhook integration.

## Features

- 🔐 **Authentication**: Secure email/password auth with Supabase
- ⚙️ **Business Settings**: Configure business name, transfer number, and custom greetings
- 📞 **Call Logging**: Automatic logging of all incoming calls with AI summaries
- 🔗 **Vapi Integration**: Webhook endpoints for function calls and call completion
- 📊 **Dashboard**: Clean UI built with shadcn/ui components
- 🛡️ **Row-Level Security**: Database policies ensure data isolation per user

## Tech Stack

- **Framework**: Next.js 15 (App Router)
- **Language**: TypeScript (Strict)
- **Database**: Supabase (PostgreSQL)
- **Auth**: Supabase Auth
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui
- **Form Handling**: react-hook-form + Zod
- **AI Platform**: Vapi (for voice AI)

## Prerequisites

- Node.js 18+ and npm
- A Supabase account ([supabase.com](https://supabase.com))
- A Vapi account ([vapi.ai](https://vapi.ai))

## Quick Start

### 1. Clone and Install

```bash
git clone <repository-url>
cd sandbox
npm install
```

### 2. Set Up Supabase

1. Create a new project at [supabase.com](https://supabase.com)
2. In the SQL Editor, run the schema from `supabase-schema.sql`
3. Copy your project URL and anon key from Settings > API

### 3. Configure Environment Variables

```bash
cp .env.local.example .env.local
```

Edit `.env.local` and add your credentials:

```env
NEXT_PUBLIC_SUPABASE_URL=https://your-project-id.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key-here
VAPI_API_KEY=your-vapi-api-key-here
NEXT_PUBLIC_APP_URL=http://localhost:3000
```

### 4. Run the Development Server

```bash
npm run dev
```

Visit [http://localhost:3000](http://localhost:3000)

### 5. Configure Vapi Webhooks

In your Vapi dashboard, configure your assistant with these webhook URLs:

1. **Function Call Webhook**:
   - URL: `http://localhost:3000/api/vapi/function-call`
   - Used for: Handling `book_appointment` function calls

2. **Call End Webhook**:
   - URL: `http://localhost:3000/api/vapi/call-end`
   - Event: `call-ended`
   - Used for: Logging call data to database

**Important**: Add the user's ID to the assistant metadata as `client_id`:

```json
{
  "metadata": {
    "client_id": "user-uuid-from-supabase-auth"
  }
}
```

## Project Structure

```
.
├── app/
│   ├── api/
│   │   └── vapi/
│   │       ├── function-call/   # Handle Vapi function calls
│   │       └── call-end/        # Handle call completion
│   ├── auth/
│   │   └── callback/            # OAuth callback handler
│   ├── dashboard/               # Main authenticated dashboard
│   ├── login/                   # Sign in/up page
│   ├── globals.css              # Global styles
│   ├── layout.tsx               # Root layout
│   └── page.tsx                 # Landing page
├── components/
│   ├── ui/                      # shadcn/ui components
│   ├── client-config-form.tsx   # Business settings form
│   └── call-log-table.tsx       # Call history table
├── lib/
│   ├── supabase/                # Supabase client utilities
│   │   ├── client.ts            # Browser client
│   │   ├── server.ts            # Server client
│   │   └── api.ts               # API route client
│   └── utils.ts                 # Utility functions (cn)
├── supabase-schema.sql          # Database schema
└── package.json
```

## Database Schema

### `client_config` Table

Stores business configuration for each user:

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key (references auth.users.id) |
| business_name | TEXT | Business name (default: 'Your Business') |
| transfer_number | TEXT | Phone number for call transfers |
| greeting | TEXT | Custom greeting message |
| created_at | TIMESTAMP | Record creation time |
| updated_at | TIMESTAMP | Last update time |

### `client_call_logs` Table

Stores call records from Vapi:

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| client_id | UUID | Foreign key to auth.users |
| caller_number | TEXT | Caller's phone number |
| duration_seconds | REAL | Call duration |
| ai_summary | TEXT | AI-generated call summary |
| outcome_status | TEXT | 'Booked', 'Transferred', 'Hangup', etc. |
| created_at | TIMESTAMP | Call timestamp |

## API Endpoints

### POST `/api/vapi/function-call`

Handles function calls from the Vapi AI assistant.

**Request Body**:
```json
{
  "functionCall": {
    "name": "book_appointment",
    "parameters": {
      "date": "2024-01-15",
      "time": "10:00 AM",
      "service": "Consultation",
      "customerName": "John Doe",
      "customerEmail": "john@example.com",
      "customerPhone": "+1234567890"
    }
  }
}
```

**Response**:
```json
{
  "result": "Appointment scheduled successfully for 2024-01-15 at 10:00 AM for Consultation. The booking ID is TEMP-1234567890."
}
```

### POST `/api/vapi/call-end`

Receives call completion data and stores in database.

**Request Body**:
```json
{
  "message": {
    "type": "call-ended"
  },
  "call": {
    "id": "call-id",
    "assistant": {
      "metadata": {
        "client_id": "user-uuid"
      }
    },
    "customer": {
      "number": "+1234567890"
    },
    "duration": 120,
    "summary": "Customer called to book an appointment...",
    "endedReason": "completed"
  }
}
```

**Response**:
```json
{
  "success": true,
  "logId": "log-uuid",
  "message": "Call log saved successfully"
}
```

## Development

### Running Tests

```bash
npm test
```

### Building for Production

```bash
npm run build
npm start
```

### Linting

```bash
npm run lint
```

## Deployment

### Deploy to Vercel

1. Push your code to GitHub
2. Import project in Vercel
3. Add environment variables in project settings
4. Deploy

**Important**: Update webhook URLs in Vapi to use your production domain.

### Environment Variables for Production

```env
NEXT_PUBLIC_SUPABASE_URL=https://your-project-id.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
VAPI_API_KEY=your-vapi-key
NEXT_PUBLIC_APP_URL=https://your-domain.com
```

## Security Considerations

- ✅ Row-Level Security (RLS) enabled on all tables
- ✅ User data isolated by `client_id`
- ✅ Environment variables for sensitive keys
- ✅ TypeScript strict mode enabled
- ⚠️ **Production TODO**: Add webhook signature verification for Vapi
- ⚠️ **Production TODO**: Add rate limiting on API routes
- ⚠️ **Production TODO**: Implement proper error monitoring

## Troubleshooting

### "Missing client_id in assistant metadata"

Ensure your Vapi assistant has the `client_id` in metadata:

```json
{
  "metadata": {
    "client_id": "user-uuid-from-supabase"
  }
}
```

### "Failed to save call log"

1. Check that the Supabase schema was run correctly
2. Verify RLS policies allow inserts
3. Check browser console for detailed error messages

### Authentication Issues

1. Verify environment variables are set correctly
2. Check Supabase Auth settings (email confirmation, etc.)
3. Ensure redirect URLs are configured in Supabase

## Future Enhancements

- [ ] Real appointment booking system integration
- [ ] Email/SMS notifications
- [ ] Analytics and reporting dashboard
- [ ] Multi-language support
- [ ] Call recording playback
- [ ] Calendar integration (Google Calendar, Outlook)
- [ ] Team member management
- [ ] Custom AI assistant training

## License

MIT

## Support

For issues or questions, please open an issue on GitHub.
