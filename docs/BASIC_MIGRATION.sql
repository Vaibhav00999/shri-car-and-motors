-- Basic migration for existing PostgreSQL deployments.
-- Run this in Supabase SQL Editor if your transactions table existed before PDF support.

ALTER TABLE transactions
ADD COLUMN IF NOT EXISTS invoice_pdf_path VARCHAR(255);

ALTER TABLE transactions
ADD COLUMN IF NOT EXISTS invoice_pdf_generated_at TIMESTAMP;
