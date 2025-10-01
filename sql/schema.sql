-- schema.sql
CREATE TABLE IF NOT EXISTS sources (
    source_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_name TEXT NOT NULL UNIQUE,
    source_url TEXT NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS currencies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    currency_code TEXT not null,
    currency_name TEXT
);

CREATE TABLE IF NOT EXISTS exchange_rates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id INTEGER NOT NULL,
    base_currency TEXT NOT NULL,
    target_currency TEXT NOT NULL,
    rate REAL NOT NULL,
    rate_date TEXT NOT NULL CHECK(rate_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    inserted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (source_id) REFERENCES sources (source_id),
    FOREIGN KEY (base_currency) REFERENCES currencies (currency_code),
    FOREIGN KEY (target_currency) REFERENCES currencies (currency_code),
    UNIQUE (source_id, rate_date, base_currency, target_currency)
);

CREATE TABLE IF NOT EXISTS stage_exchange_rates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id INTEGER NOT NULL,
    base_currency TEXT NOT NULL,
    target_currency TEXT,
    rate REAL,
    rate_date TEXT,
    inserted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (source_id) REFERENCES sources (source_id),
    FOREIGN KEY (base_currency) REFERENCES currencies (currency_code),
    FOREIGN KEY (target_currency) REFERENCES currencies (currency_code)
);

CREATE TABLE IF NOT EXISTS etl_metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    status TEXT NOT NULL,
    last_run TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_exchange_rates_date
    ON exchange_rates (rate_date);

CREATE INDEX IF NOT EXISTS idx_exchange_rates_currency
    ON exchange_rates (base_currency, target_currency);
