-- Migration 4: where each corporate action came from, and NSE's daily share capital.
-- Book-closure (Bc) rows were stored with the column default ('nse_corporate_actions_export');
-- they are the rows with known_by set. Relabel them so each source is rebuilt independently.
UPDATE corporate_actions SET source = 'nse_bc'
 WHERE known_by IS NOT NULL AND source = 'nse_corporate_actions_export';
ALTER TABLE corporate_actions ADD CONSTRAINT corporate_actions_source_check
  CHECK (source IN ('nse_bc', 'nse_mcap', 'nse_corporate_actions_export', 'nse_announcement'));

-- Face value and issue size per security per session, from the MCAP file in NSE's PR bundle
-- (available from early 2024). Official evidence of share-count changes.
CREATE TABLE IF NOT EXISTS share_capital (
    trade_date  date    NOT NULL,
    symbol      text    NOT NULL,
    series      text    NOT NULL,
    face_value  double precision,
    issue_size  double precision,
    PRIMARY KEY (trade_date, symbol, series)
);
CREATE INDEX IF NOT EXISTS share_capital_symbol_idx ON share_capital (symbol, trade_date);
