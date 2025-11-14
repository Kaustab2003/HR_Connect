-- Migration: Add latitude and longitude columns to attendance table
-- Run this SQL in your Supabase SQL Editor if you already have the attendance table

-- Add latitude and longitude columns to attendance table (if they don't exist)
ALTER TABLE attendance 
ADD COLUMN IF NOT EXISTS latitude NUMERIC(10, 8),
ADD COLUMN IF NOT EXISTS longitude NUMERIC(11, 8);

-- Add index for location-based queries (optional, for performance)
CREATE INDEX IF NOT EXISTS idx_attendance_location ON attendance(latitude, longitude) 
WHERE latitude IS NOT NULL AND longitude IS NOT NULL;

-- Add comment to columns
COMMENT ON COLUMN attendance.latitude IS 'Latitude coordinate for attendance location (decimal degrees)';
COMMENT ON COLUMN attendance.longitude IS 'Longitude coordinate for attendance location (decimal degrees)';

