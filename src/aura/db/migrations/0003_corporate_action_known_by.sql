-- Migration 3: point-in-time knowledge of corporate actions.
-- known_by = earliest date the exchange publicly listed the action (from NSE's daily
-- book-closure file). NULL when the source does not say (e.g. a website export).
ALTER TABLE corporate_actions ADD COLUMN IF NOT EXISTS known_by date;
