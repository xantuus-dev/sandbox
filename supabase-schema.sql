-- =====================================================
-- AI RECEPTIONIST MVP - SUPABASE DATABASE SCHEMA
-- =====================================================
-- This script creates the database schema for the AI Receptionist SaaS application
-- Run this in your Supabase SQL Editor

-- =====================================================
-- TABLE: client_config
-- =====================================================
-- Stores business configuration settings for each authenticated user
-- Each user has one configuration row linked to their auth.users.id

CREATE TABLE IF NOT EXISTS public.client_config (
    -- Primary key linked to auth.users table
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,

    -- Business information
    business_name TEXT DEFAULT 'Your Business' NOT NULL,

    -- Phone number to transfer calls to (human operator)
    transfer_number TEXT,

    -- Custom greeting message for the AI receptionist
    greeting TEXT,

    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

-- Add index for faster lookups
CREATE INDEX IF NOT EXISTS idx_client_config_id ON public.client_config(id);

-- Enable Row Level Security
ALTER TABLE public.client_config ENABLE ROW LEVEL SECURITY;

-- RLS Policy: Users can only view and modify their own configuration
CREATE POLICY "Users can view their own config"
    ON public.client_config
    FOR SELECT
    USING (auth.uid() = id);

CREATE POLICY "Users can insert their own config"
    ON public.client_config
    FOR INSERT
    WITH CHECK (auth.uid() = id);

CREATE POLICY "Users can update their own config"
    ON public.client_config
    FOR UPDATE
    USING (auth.uid() = id)
    WITH CHECK (auth.uid() = id);

-- =====================================================
-- TABLE: client_call_logs
-- =====================================================
-- Stores call data received from Vapi webhooks
-- Each call log is associated with a client (user) and contains call metrics

CREATE TABLE IF NOT EXISTS public.client_call_logs (
    -- Primary key
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    -- Foreign key to the client (auth user) who owns this call log
    client_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,

    -- Caller information
    caller_number TEXT,

    -- Call metrics
    duration_seconds REAL,

    -- AI-generated summary of the call
    ai_summary TEXT,

    -- Outcome of the call (e.g., 'Booked', 'Transferred', 'Hangup')
    outcome_status TEXT,

    -- Timestamp
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

-- Add indexes for faster queries
CREATE INDEX IF NOT EXISTS idx_client_call_logs_client_id ON public.client_call_logs(client_id);
CREATE INDEX IF NOT EXISTS idx_client_call_logs_created_at ON public.client_call_logs(created_at DESC);

-- Enable Row Level Security
ALTER TABLE public.client_call_logs ENABLE ROW LEVEL SECURITY;

-- RLS Policy: Users can only view their own call logs
CREATE POLICY "Users can view their own call logs"
    ON public.client_call_logs
    FOR SELECT
    USING (auth.uid() = client_id);

-- RLS Policy: Allow insertions for any authenticated user
-- (The API will validate the client_id matches the authenticated user)
CREATE POLICY "Authenticated users can insert call logs"
    ON public.client_call_logs
    FOR INSERT
    WITH CHECK (true);

-- =====================================================
-- TRIGGER: Update updated_at timestamp
-- =====================================================
-- Automatically update the updated_at column when a row is modified

CREATE OR REPLACE FUNCTION public.handle_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_client_config_updated_at
    BEFORE UPDATE ON public.client_config
    FOR EACH ROW
    EXECUTE FUNCTION public.handle_updated_at();

-- =====================================================
-- COMPLETE
-- =====================================================
-- Schema creation complete!
--
-- Next steps:
-- 1. Run this SQL in your Supabase SQL Editor
-- 2. Verify tables and policies in the Supabase dashboard
-- 3. Set up your environment variables in .env.local
-- 4. Configure your Vapi assistant to send webhooks to your API endpoints
