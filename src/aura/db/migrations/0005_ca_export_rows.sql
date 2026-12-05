-- Migration 5: every row of NSE's corporate-actions export, as delivered, with what was done
-- with it. corporate_actions holds only the export rows that add something (new events,
-- confirmations of events held as needs_review, conflicts kept as needs_review); this table
-- keeps the attribution of every event the export confirms, and accounts for every row
-- (meetings, buybacks, non-equity series, exact duplicates), so none is dropped silently.
CREATE TABLE IF NOT EXISTS ca_export_rows (
    file_sha256        text    NOT NULL,
    line               integer NOT NULL,          -- line in the file (header is line 1)
    symbol             text    NOT NULL,          -- as in the export (the current symbol)
    symbol_at_ex_date  text,                      -- symbol the security traded under on the ex-date
    security_id        integer,
    company_name       text,
    series             text,
    purpose            text    NOT NULL,
    face_value_current text,                      -- the export's FACE VALUE: today's, not the ex-date's
    ex_date            date,
    record_date        date,
    disposition        text    NOT NULL CHECK (disposition IN
                         ('actions', 'no_price_effect', 'non_equity_series', 'exact_duplicate', 'unusable')),
    actions            integer NOT NULL DEFAULT 0,
    reconciliation     text,                      -- matched, export_only, value_conflict, ...
    held_source        text,                      -- source of the matching held event, if any
    held_ex_date       date,
    note               text,
    loaded_at          timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (file_sha256, line)
);
CREATE INDEX IF NOT EXISTS ca_export_rows_symbol_idx ON ca_export_rows (symbol_at_ex_date, ex_date);
