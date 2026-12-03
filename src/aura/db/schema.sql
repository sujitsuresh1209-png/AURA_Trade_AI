-- AURA Trade AI, Phase 1 schema (PostgreSQL 14+). Idempotent: safe to run repeatedly.
-- Principle: raw exchange data is stored exactly as published. Adjusted prices are computed
-- on read from raw prices + corporate_actions, so nothing is ever adjusted twice.

CREATE TABLE IF NOT EXISTS schema_version (
    version     integer PRIMARY KEY,
    applied_at  timestamptz NOT NULL DEFAULT now()
);

-- One row per date we attempted to download. status is the raw download outcome only;
-- whether a not_found date was a holiday is decided separately (day_classification).
CREATE TABLE IF NOT EXISTS source_files (
    trade_date     date        NOT NULL,
    source         text        NOT NULL,            -- e.g. 'nse_bhavcopy'
    status         text        NOT NULL CHECK (status IN ('ok', 'not_found')),
    source_format  text,                            -- 'legacy' | 'udiff'
    url            text,
    sha256         text,
    row_count      integer,
    available_at   timestamptz,                     -- earliest time the data may be used
    ingested_at    timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (source, trade_date)
);

-- Raw end-of-day prices, exactly as in the bhavcopy (series filtered).
CREATE TABLE IF NOT EXISTS eod_prices_raw (
    trade_date     date           NOT NULL,
    symbol         text           NOT NULL,
    series         text           NOT NULL,
    isin           text,
    open           numeric(14,4),
    high           numeric(14,4),
    low            numeric(14,4),
    close          numeric(14,4),
    last           numeric(14,4),
    prev_close     numeric(14,4),
    volume         bigint,
    turnover       numeric(22,4),
    trades         bigint,
    source_format  text           NOT NULL,
    PRIMARY KEY (trade_date, symbol, series)
);
CREATE INDEX IF NOT EXISTS eod_prices_raw_symbol_idx ON eod_prices_raw (symbol, trade_date);
CREATE INDEX IF NOT EXISTS eod_prices_raw_isin_idx ON eod_prices_raw (isin);

-- Derived from source_files: a day is a trading day iff a bhavcopy exists.
CREATE TABLE IF NOT EXISTS trading_calendar (
    exchange    text NOT NULL DEFAULT 'NSE',
    trade_date  date NOT NULL,
    PRIMARY KEY (exchange, trade_date)
);

-- Security master: stable IDs across symbol and ISIN changes (rebuilt from prices).
CREATE TABLE IF NOT EXISTS security_listings (
    security_id  integer NOT NULL,
    symbol       text    NOT NULL,
    isin         text    NOT NULL,
    first_date   date    NOT NULL,
    last_date    date    NOT NULL,
    PRIMARY KEY (symbol, isin)
);
CREATE INDEX IF NOT EXISTS security_listings_id_idx ON security_listings (security_id);

CREATE TABLE IF NOT EXISTS corporate_actions (
    id            bigserial PRIMARY KEY,
    symbol        text    NOT NULL,
    series        text    NOT NULL DEFAULT 'EQ',
    ex_date       date    NOT NULL,
    record_date   date,
    action_type   text    NOT NULL CHECK (action_type IN
                    ('split','consolidation','bonus','rights','dividend','demerger','other')),
    purpose_raw   text    NOT NULL,
    price_ratio   double precision,
    ratio_num     double precision,
    ratio_den     double precision,
    cash_amount   double precision,
    face_value    double precision,
    parse_status  text    NOT NULL CHECK (parse_status IN ('parsed','needs_review')),
    source        text    NOT NULL DEFAULT 'nse_corporate_actions_export',
    ingested_at   timestamptz NOT NULL DEFAULT now(),
    UNIQUE (symbol, series, ex_date, action_type, purpose_raw)
);
CREATE INDEX IF NOT EXISTS corporate_actions_symbol_idx ON corporate_actions (symbol, ex_date);

-- Index membership change events as published (input), and the reconstructed intervals.
CREATE TABLE IF NOT EXISTS index_change_events (
    index_name      text NOT NULL,
    effective_date  date NOT NULL,
    symbol          text NOT NULL,
    change          text NOT NULL CHECK (change IN ('ADD','REMOVE')),
    source          text NOT NULL DEFAULT '',
    PRIMARY KEY (index_name, effective_date, symbol, change)
);

CREATE TABLE IF NOT EXISTS index_snapshots (
    index_name  text NOT NULL,
    as_of       date NOT NULL,
    symbol      text NOT NULL,
    PRIMARY KEY (index_name, as_of, symbol)
);

CREATE TABLE IF NOT EXISTS index_coverage (
    index_name      text PRIMARY KEY,
    coverage_start  date NOT NULL,
    as_of           date NOT NULL,
    rebuilt_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS index_membership (
    index_name   text    NOT NULL,
    security_id  integer NOT NULL,
    symbol       text    NOT NULL,
    start_date   date    NOT NULL,   -- inclusive
    end_date     date,               -- exclusive; NULL = current member
    PRIMARY KEY (index_name, security_id, start_date)
);

CREATE TABLE IF NOT EXISTS data_quality_runs (
    run_id       bigserial PRIMARY KEY,
    started_at   timestamptz NOT NULL DEFAULT now(),
    start_date   date,
    end_date     date,
    errors       integer NOT NULL,
    warnings     integer NOT NULL,
    infos        integer NOT NULL,
    passed       boolean NOT NULL,
    report_path  text
);

CREATE TABLE IF NOT EXISTS data_quality_issues (
    run_id      bigint NOT NULL REFERENCES data_quality_runs(run_id) ON DELETE CASCADE,
    check_name  text   NOT NULL,
    severity    text   NOT NULL,
    trade_date  date,
    symbol      text,
    detail      text   NOT NULL
);
CREATE INDEX IF NOT EXISTS data_quality_issues_run_idx ON data_quality_issues (run_id);

INSERT INTO schema_version (version) VALUES (1) ON CONFLICT DO NOTHING;
