-- ============================================================
-- schema.sql - Database Table Definitions
--
-- This file defines all the tables in the SQLite database.
-- Run it with:  flask init-db
--
-- "IF NOT EXISTS" means running this file multiple times is safe
-- because it will not overwrite tables that already exist.
-- ============================================================


-- -------------------------------------------------------
-- plumbers: The staff who log in and perform services
-- -------------------------------------------------------
CREATE TABLE IF NOT EXISTS plumbers (
    plumber_id    TEXT PRIMARY KEY,    -- 4-digit ID chosen by admin
    first_name    TEXT NOT NULL,
    last_name     TEXT NOT NULL,
    password_hash TEXT NOT NULL,       -- Always store a hash, never plaintext
    phone_number  TEXT NOT NULL,       -- Format: XXX-XXX-XXXX
    email_address TEXT                 -- Optional
);


-- -------------------------------------------------------
-- customers: People who receive plumbing services
--
-- Note: The original project split this into two tables
-- (Customers + CustomerInfo). We merged them into one
-- table here for simplicity — all the information about
-- a customer lives in one place.
-- -------------------------------------------------------
CREATE TABLE IF NOT EXISTS customers (
    customer_id    TEXT PRIMARY KEY,   -- 4-digit ID
    first_name     TEXT NOT NULL,
    last_name      TEXT NOT NULL,
    street_address TEXT NOT NULL,
    city           TEXT NOT NULL,
    state          TEXT NOT NULL,      -- 2-letter code, e.g. "NJ"
    zip_code       TEXT NOT NULL,      -- 5-digit code, e.g. "07030"
    phone_number   TEXT NOT NULL       -- Format: XXX-XXX-XXXX
);


-- -------------------------------------------------------
-- service_records: Each appointment / job completed
-- -------------------------------------------------------
CREATE TABLE IF NOT EXISTS service_records (
    service_id   INTEGER PRIMARY KEY AUTOINCREMENT,  -- Auto-assigned unique number
    customer_id  TEXT NOT NULL,
    plumber_id   TEXT NOT NULL,
    service_date TEXT NOT NULL,        -- Stored as YYYY-MM-DD text
    service_type TEXT NOT NULL,        -- e.g. "Leaky faucet"
    cost         REAL NOT NULL,        -- Estimated cost in dollars

    FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
    FOREIGN KEY (plumber_id)  REFERENCES plumbers  (plumber_id)
);


-- -------------------------------------------------------
-- supplies_records: Parts or materials needed for a job
-- -------------------------------------------------------
CREATE TABLE IF NOT EXISTS supplies_records (
    supply_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    service_id      INTEGER NOT NULL,
    supplies_needed TEXT NOT NULL,     -- Description of what's needed
    supply_status   TEXT NOT NULL,     -- "With Plumber" or "On Order"
    receive_date    TEXT,              -- Optional: when supplies arrive (YYYY-MM-DD)

    FOREIGN KEY (service_id) REFERENCES service_records (service_id)
);
