-- Migration: Add missing columns to biometric_terminals table
-- Fixes the error: "no such column: biometric_terminals.last_sync"

-- Add missing columns if they don't exist
ALTER TABLE biometric_terminals 
ADD COLUMN last_sync DATETIME NULL;

ALTER TABLE biometric_terminals 
ADD COLUMN battery_level INTEGER NULL;

ALTER TABLE biometric_terminals 
ADD COLUMN storage_used INTEGER NULL;

ALTER TABLE biometric_terminals 
ADD COLUMN users_count INTEGER DEFAULT 0;

ALTER TABLE biometric_terminals 
ADD COLUMN config JSON NULL;

-- Add indexes for better performance
CREATE INDEX IF NOT EXISTS idx_biometric_terminals_status ON biometric_terminals(status);
CREATE INDEX IF NOT EXISTS idx_biometric_terminals_enabled ON biometric_terminals(enabled);
CREATE INDEX IF NOT EXISTS idx_biometric_terminals_last_seen ON biometric_terminals(last_seen);
CREATE INDEX IF NOT EXISTS idx_biometric_terminals_model ON biometric_terminals(device_model);

-- Verify the schema
SELECT 
    name, 
    type, 
    sql 
FROM sqlite_master 
WHERE type = 'table' AND name = 'biometric_terminals';

-- Show current columns
PRAGMA table_info(biometric_terminals);
