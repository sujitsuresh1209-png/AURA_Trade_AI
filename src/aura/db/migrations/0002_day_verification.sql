-- Migration 2: distinguish verified holidays from missing data, and record publication times.

-- Publication time reported by the server (HTTP Last-Modified), to verify the
-- end-of-day availability assumption against reality.
ALTER TABLE source_files ADD COLUMN IF NOT EXISTS published_at timestamptz;

-- Interpretation of each attempted date, kept apart from the raw download status:
--   trading            file found and loaded
--   holiday_verified   no file, and the next session's prev_close matches the previous
--                      session's close (nothing happened in between)
--   missing_suspected  no file, but prices show a session happened: data is missing
--   unverified         no file, and there is no later session yet to check against
ALTER TABLE source_files ADD COLUMN IF NOT EXISTS day_classification text
    CHECK (day_classification IN ('trading', 'holiday_verified', 'missing_suspected', 'unverified'));

-- Price continuity between consecutive loaded sessions.
CREATE TABLE IF NOT EXISTS session_continuity (
    trade_date  date PRIMARY KEY,
    prev_date   date NOT NULL,
    compared    integer NOT NULL,
    matched     integer NOT NULL,
    match_rate  double precision NOT NULL,
    computed_at timestamptz NOT NULL DEFAULT now()
);
