-- Migration: Create password_reset_codes table
-- File: 002_create_password_reset_codes.sql

-- Create password_reset_codes table
CREATE TABLE IF NOT EXISTS password_reset_codes (
  id SERIAL PRIMARY KEY,
  email VARCHAR(255) NOT NULL,
  code VARCHAR(6) NOT NULL,
  expires_at TIMESTAMP NOT NULL,
  used BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index on email for faster lookups
CREATE INDEX idx_password_reset_email ON password_reset_codes(email);

-- Create index on code for verification
CREATE INDEX idx_password_reset_code ON password_reset_codes(code);

-- Create index on expires_at for cleanup queries
CREATE INDEX idx_password_reset_expires ON password_reset_codes(expires_at);
