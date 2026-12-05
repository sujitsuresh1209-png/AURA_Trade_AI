-- Migration 6: daily index values from NSE's official ind_close_all_DDMMYYYY.csv, as published.
-- Used for the NIFTY 50 benchmark and market-level features; read by the backtester only
-- through aura.backtest_data.load_backtest_data.
CREATE TABLE IF NOT EXISTS index_levels (
    index_name    text    NOT NULL,            -- as written in the file, e.g. 'Nifty 50'
    trade_date    date    NOT NULL,
    open          double precision,            -- NULL where the file has '-'
    high          double precision,
    low           double precision,
    close         double precision NOT NULL,
    points_change double precision,
    pct_change    double precision,
    volume        double precision,
    turnover_cr   double precision,
    pe            double precision,
    pb            double precision,
    div_yield     double precision,
    file_sha256   text    NOT NULL,
    loaded_at     timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (index_name, trade_date)
);
